"""SQL rejected for its length must not be scanned by the audit path (#603)."""

from __future__ import annotations

import io
import json
import logging
from dataclasses import replace
from typing import Any

import pytest

from cubrid_mcp_server import audit as audit_module
from cubrid_mcp_server import server
from cubrid_mcp_server.audit import AuditLogger, _AUDIT_LOGGER_NAME
from cubrid_mcp_server.config import Config, ConnectionRegistry
from cubrid_mcp_server.context import AppContext
from tests.helpers import single_context

_SECRET = "oversized-literal-should-never-appear"
_LIMIT = 60
_LIMIT_MESSAGE = f"SQL exceeds maximum length of {_LIMIT} characters"

_CONFIG = Config(
    host="h",
    port=33000,
    user="u",
    password="",
    database="d",
    readonly=True,
    max_chars=4000,
    max_rows=1000,
    max_sql_length=_LIMIT,
    audit_log=True,
    write_enabled=True,
)

TOOLS = ["execute_query", "execute_write", "explain_query"]


class _StubDatabase:
    """Database stand-in whose every database-touching method raises ``error``.

    The methods are listed explicitly (rather than answering any attribute lookup)
    so the stub follows the normal attribute contract and a test that reaches one
    of them fails for the right reason.
    """

    def __init__(self, error: Exception) -> None:
        self._error = error

    def fetch_many(self, *_args: Any, **_kwargs: Any) -> Any:
        raise self._error

    def fetch_all(self, *_args: Any, **_kwargs: Any) -> Any:
        raise self._error

    def execute_write(self, *_args: Any, **_kwargs: Any) -> Any:
        raise self._error

    def trace_enabled(self, *_args: Any, **_kwargs: Any) -> Any:
        raise self._error

    def cursor(self, *_args: Any, **_kwargs: Any) -> Any:
        raise self._error

    def exclusive(self, *_args: Any, **_kwargs: Any) -> Any:
        raise self._error


def ForbiddenDatabase() -> _StubDatabase:
    """Any database work fails the test: a rejected statement never reaches CUBRID."""
    return _StubDatabase(AssertionError("the database must not be used"))


def ReachedDatabase() -> _StubDatabase:
    """Marks that the statement got past validation and into database code."""
    return _StubDatabase(RuntimeError("reached database"))


def _records(buf: io.StringIO) -> list[dict[str, Any]]:
    return [json.loads(line) for line in buf.getvalue().splitlines() if line.strip()]


def _oversized() -> str:
    return f"SELECT '{_SECRET}' FROM accounts WHERE note = '" + "x" * 5000 + "'"


@pytest.fixture
def spies(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Record every call into the audit module's lexical helpers."""
    calls: list[str] = []
    for name in ("_category", "_identifiers", "_strip_noise"):
        real = getattr(audit_module, name)

        def spy(sql, _real=real, _name=name):
            calls.append(_name)
            return _real(sql)

        monkeypatch.setattr(audit_module, name, spy)
    return calls


def _install(monkeypatch: pytest.MonkeyPatch, database: Any, buf: io.StringIO) -> None:
    monkeypatch.setattr(
        server,
        "_context",
        single_context(config=_CONFIG, database=database, audit=AuditLogger(True, stream=buf)),
    )


@pytest.mark.parametrize("tool", TOOLS)
def test_oversized_sql_is_rejected_without_scanning_it(
    monkeypatch: pytest.MonkeyPatch, spies: list[str], tool: str
) -> None:
    buf = io.StringIO()
    _install(monkeypatch, ForbiddenDatabase(), buf)
    sql = _oversized()

    with pytest.raises(ValueError, match=_LIMIT_MESSAGE) as error:
        getattr(server, tool)(sql)

    assert "(CUBRID_MCP_MAX_SQL_LENGTH)" in str(error.value)
    assert spies == [], "the oversized SQL was lexed for audit fields"
    records = _records(buf)
    assert len(records) == 1
    record = records[0]
    assert record["tool"] == tool
    assert record["status"] == "error"
    assert record["error_type"] == "ValueError"
    assert record["sql_length"] == len(sql)
    assert record["category"] is None
    assert record["identifiers"] == []
    assert _SECRET not in buf.getvalue()
    assert sql not in buf.getvalue()


def test_explain_length_still_applies_to_the_cleaned_statement(
    monkeypatch: pytest.MonkeyPatch, spies: list[str]
) -> None:
    buf = io.StringIO()
    _install(monkeypatch, ReachedDatabase(), buf)
    # Raw text is far over the limit, but the cleaned statement is short, so it is accepted
    # and audited with the usual fields.
    sql = "  SELECT 1 FROM accounts" + " " * 500 + ";"

    with pytest.raises(RuntimeError, match="reached database"):
        server.explain_query(sql)

    record = _records(buf)[0]
    assert record["category"] == "SELECT"
    assert record["identifiers"] == ["accounts"]
    assert record["sql_length"] == len(sql)
    assert "_category" in spies


@pytest.mark.parametrize("tool", ["execute_query", "execute_write"])
def test_sql_at_the_limit_is_not_a_length_rejection(
    monkeypatch: pytest.MonkeyPatch, spies: list[str], tool: str
) -> None:
    buf = io.StringIO()
    _install(monkeypatch, ReachedDatabase(), buf)
    keyword = "SELECT" if tool == "execute_query" else "INSERT"
    sql = (keyword + " 1 FROM accounts -- ").ljust(_LIMIT, "x")
    assert len(sql) == _LIMIT

    with pytest.raises(RuntimeError, match="reached database"):
        getattr(server, tool)(sql)

    record = _records(buf)[0]
    assert record["category"] == keyword
    assert record["identifiers"] == ["accounts"]
    assert record["sql_length"] == _LIMIT
    assert "_category" in spies


def test_other_rejections_of_normal_length_sql_are_still_classified(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    buf = io.StringIO()
    _install(monkeypatch, ForbiddenDatabase(), buf)

    with pytest.raises(ValueError):
        server.execute_query("DELETE FROM accounts")

    record = _records(buf)[0]
    assert record["status"] == "error"
    assert record["category"] == "DELETE"
    assert record["identifiers"] == ["accounts"]


def test_length_limit_and_audit_follow_the_selected_connection(
    monkeypatch: pytest.MonkeyPatch,
    request: pytest.FixtureRequest,
    capsys: pytest.CaptureFixture[str],
    spies: list[str],
) -> None:
    logger = logging.getLogger(_AUDIT_LOGGER_NAME)
    previous_level = logger.level
    request.addfinalizer(lambda: logger.setLevel(previous_level))
    monkeypatch.setattr(logger, "handlers", [])
    monkeypatch.setattr(logger, "propagate", logger.propagate)

    registry = ConnectionRegistry(
        configs={
            "default": replace(_CONFIG, max_sql_length=100_000),
            "reporting": replace(_CONFIG, max_sql_length=_LIMIT),
        }
    )
    monkeypatch.setattr(
        server,
        "_context",
        AppContext(
            registry=registry,
            databases={"default": ReachedDatabase(), "reporting": ForbiddenDatabase()},  # type: ignore[dict-item]
        ),
    )
    sql = _oversized()

    with pytest.raises(ValueError, match=_LIMIT_MESSAGE):
        server.execute_query(sql, connection="reporting")
    captured = capsys.readouterr()
    assert captured.out == ""
    assert spies == []
    records = [json.loads(line) for line in captured.err.splitlines()]
    assert len(records) == 1
    assert records[0]["sql_length"] == len(sql)
    assert records[0]["category"] is None
    assert _SECRET not in captured.err

    # The default connection allows this length, so it is audited normally.
    with pytest.raises(RuntimeError, match="reached database"):
        server.execute_query(sql)
    records = [json.loads(line) for line in capsys.readouterr().err.splitlines()]
    assert records[0]["category"] == "SELECT"
    assert records[0]["identifiers"] == ["accounts"]
