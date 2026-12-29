"""Live proof that named connections keep their database identities apart (#607).

One run-owned CUBRID database gets two tables and two users. Each user may read one
table. The server is configured from the environment, exactly as at process start, with
the first user as the default connection and the second as ``other``, both read-only.
Tools are called through ``mcp.call_tool``. An independent session of each user shows
that the server's grants, and not a filter of this server, refuse the other table.

Run with: pytest -m integration
"""

from __future__ import annotations

import asyncio
import os
import secrets
import uuid
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

import pytest

from cubrid_mcp_server import server
from cubrid_mcp_server.context import AppContext

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not all(k in os.environ for k in ("CUBRID_HOST", "CUBRID_USER", "CUBRID_DATABASE")),
        reason="CUBRID env vars not set",
    ),
]

_ROWS = 3


@dataclass(frozen=True)
class _Identity:
    """A user and the only table it may read."""

    user: str
    password: str
    table: str
    sentinel: str


def _session(user: str, password: str) -> Any:
    import pycubrid

    return pycubrid.connect(
        host=os.environ["CUBRID_HOST"],
        port=int(os.environ.get("CUBRID_PORT", "33000")),
        user=user,
        password=password,
        database=os.environ["CUBRID_DATABASE"],
        connect_timeout=10,
        read_timeout=30,
    )


def _admin() -> Any:
    return _session(os.environ["CUBRID_USER"], os.environ.get("CUBRID_PASSWORD", ""))


def _run(connection: Any, sql: str) -> list[tuple[Any, ...]]:
    cursor = connection.cursor()
    try:
        cursor.execute(sql)
        return [tuple(row) for row in cursor.fetchall()] if cursor.description else []
    finally:
        cursor.close()


def _remove(admin: Any, identities: list[_Identity]) -> list[str]:
    """Drop every table and user on its own, so that one failure leaves the others removed."""
    failed: list[str] = []
    for identity in identities:
        for sql in (f"DROP TABLE {identity.table}", f"DROP USER {identity.user}"):
            try:
                admin.rollback()
                _run(admin, sql)
                admin.commit()
            except Exception as exc:
                failed.append(f"{sql}: {exc}")
    return failed


@pytest.fixture
def identities() -> Iterator[tuple[_Identity, _Identity]]:
    """Two users, each with ``SELECT`` on its own table. Removes only what it created."""
    run = uuid.uuid4().hex[:12]
    first, second = (
        _Identity(
            user=f"mcp_it_u{side}_{run}",
            password=secrets.token_hex(8),
            table=f"mcp_it_conn_{side}_{run}",
            sentinel=f"sentinel-{side}-{run}",
        )
        for side in "ab"
    )
    admin = _admin()
    created: list[_Identity] = []
    setup_error: Exception | None = None
    try:
        for identity in (first, second):
            _run(admin, f"CREATE TABLE {identity.table} (id INT PRIMARY KEY, note VARCHAR(60))")
            values = ", ".join(f"({n}, '{identity.sentinel}')" for n in range(_ROWS))
            _run(admin, f"INSERT INTO {identity.table} VALUES {values}")
            _run(admin, f"CREATE USER {identity.user} PASSWORD '{identity.password}'")
            _run(admin, f"GRANT SELECT ON {identity.table} TO {identity.user}")
            admin.commit()  # DDL is transactional: before this, a failure leaves nothing.
            created.append(identity)
        yield first, second
    except Exception as exc:
        setup_error = exc
        raise
    finally:
        left_behind = "; ".join(_remove(admin, created))
        admin.close()
        if left_behind and setup_error is not None:
            setup_error.add_note(f"cleanup failed too: {left_behind}")
        elif left_behind:
            pytest.fail(f"cleanup failed: {left_behind}", pytrace=False)


@pytest.fixture
def two_connections(
    identities: tuple[_Identity, _Identity], monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[_Identity, _Identity]]:
    """The server with the first user as default connection and the second as ``other``."""
    first, second = identities
    monkeypatch.delenv("CUBRID_MCP_MAX_ROWS", raising=False)
    environment = {
        "CUBRID_MCP_READONLY": "1",
        "CUBRID_MCP_WRITE": "0",
        "CUBRID_MCP_MAX_CHARS": "4000",
        "CUBRID_OTHER_MCP_READONLY": "1",
        "CUBRID_OTHER_MCP_WRITE": "0",
        "CUBRID_OTHER_MCP_MAX_CHARS": "4000",
        "CUBRID_USER": first.user,
        "CUBRID_PASSWORD": first.password,
        "CUBRID_CONNECTIONS": "other",
        "CUBRID_OTHER_HOST": os.environ["CUBRID_HOST"],
        "CUBRID_OTHER_PORT": os.environ.get("CUBRID_PORT", "33000"),
        "CUBRID_OTHER_DATABASE": os.environ["CUBRID_DATABASE"],
        "CUBRID_OTHER_USER": second.user,
        "CUBRID_OTHER_PASSWORD": second.password,
        "CUBRID_OTHER_MCP_MAX_ROWS": str(_ROWS - 1),
    }
    with monkeypatch.context() as patch:
        for name, value in environment.items():
            patch.setenv(name, value)
        context = AppContext.from_env()
    monkeypatch.setattr(server, "_context", context)
    try:
        yield first, second
    finally:
        context.close()


def _query(sql: str, connection: str | None = None) -> dict[str, Any]:
    arguments = {"sql": sql} if connection is None else {"sql": sql, "connection": connection}
    result = asyncio.run(server.mcp.call_tool("execute_query", arguments))
    structured: dict[str, Any] = result.structured_content
    return structured


def test_each_connection_reads_only_what_its_user_may_read(
    two_connections: tuple[_Identity, _Identity],
) -> None:
    first, second = two_connections
    owner = os.environ["CUBRID_USER"].lower()
    for connection, own, foreign in ((None, first, second), ("other", second, first)):
        (row,) = _query("SELECT CURRENT_USER", connection)["rows"]
        assert row[0].lower().split("@")[0] == own.user
        rows = _query(f"SELECT note FROM {owner}.{own.table} ORDER BY id", connection)["rows"]
        assert {note for (note,) in rows} == {own.sentinel}

        refused = f"SELECT note FROM {owner}.{foreign.table}"
        with pytest.raises(Exception, match="query failed: ProgrammingError") as failure:
            _query(refused, connection)
        assert foreign.sentinel not in str(failure.value)

        # The same user gets the same refusal from the database without this server.
        direct = _session(own.user, own.password)
        try:
            assert len(_run(direct, f"SELECT note FROM {owner}.{own.table}")) == _ROWS
            with pytest.raises(Exception, match="SELECT.*not authorized|not authorized.*SELECT"):
                _run(direct, refused)
        finally:
            direct.close()

        # The connection still works, and still as the same user.
        (row,) = _query("SELECT CURRENT_USER", connection)["rows"]
        assert row[0].lower().split("@")[0] == own.user


def test_an_unknown_connection_never_falls_back_to_the_default(
    two_connections: tuple[_Identity, _Identity],
) -> None:
    first, _ = two_connections
    owner = os.environ["CUBRID_USER"].lower()
    with pytest.raises(Exception, match="unknown connection") as failure:
        _query(f"SELECT note FROM {owner}.{first.table}", "othr")
    assert first.sentinel not in str(failure.value)


def test_a_row_limit_applies_only_to_its_own_connection(
    two_connections: tuple[_Identity, _Identity],
) -> None:
    first, second = two_connections
    owner = os.environ["CUBRID_USER"].lower()
    default = _query(f"SELECT id FROM {owner}.{first.table}")
    other = _query(f"SELECT id FROM {owner}.{second.table}", "other")
    assert (default["row_count"], default["truncated"]) == (_ROWS, False)
    assert (other["row_count"], other["truncated"]) == (_ROWS - 1, True)
