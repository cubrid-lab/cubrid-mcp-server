"""Shared test helpers that production code does not need."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from cubrid_mcp_server.audit import AuditLogger
from cubrid_mcp_server.config import DEFAULT_CONNECTION, Config, ConnectionRegistry
from cubrid_mcp_server.context import AppContext
from cubrid_mcp_server.database import Database

# Read-only, default limits. Frozen, so sharing it cannot leak state between tests;
# use dataclasses.replace() for a variant.
TEST_CONFIG = Config(
    host="h",
    port=33000,
    user="u",
    password="",
    database="d",
    readonly=True,
    max_chars=4000,
    max_rows=1000,
)


def single_context(
    config: Config,
    database: Database,
    name: str = DEFAULT_CONNECTION,
    audit: AuditLogger | None = None,
) -> AppContext:
    """Build a single-connection :class:`AppContext` around ``config`` and ``database``."""
    registry = ConnectionRegistry(configs={name: config}, default_name=name)
    return AppContext(registry=registry, databases={name: database}, audit=audit)


class TraceCursor:
    """Records each statement and answers ``SHOW TRACE`` with a stub plan."""

    def __init__(self) -> None:
        self.executed: list[str] = []
        self._fetch: list[tuple[Any, ...]] = []

    def execute(self, sql: str, params: tuple[Any, ...] | None = None) -> None:
        self.executed.append(sql)
        if sql == "SHOW TRACE":
            self._fetch = [("\nTrace Statistics:\n  SELECT (time: 1)\n",)]
        else:
            self._fetch = [] if sql.startswith("SET TRACE") else [(1,)]

    def fetchall(self) -> list[tuple[Any, ...]]:
        return self._fetch

    def close(self) -> None:
        pass


class TraceDatabase:
    """Database fake for ``explain_query``: fake cursors, real trace lifecycle."""

    def __init__(self) -> None:
        self.cursors: list[TraceCursor] = []
        self.rolled_back = False

    def cursor(self) -> TraceCursor:
        self.cursors.append(TraceCursor())
        return self.cursors[-1]

    def rollback(self) -> None:
        self.rolled_back = True

    @contextmanager
    def exclusive(self, **_kwargs: Any) -> Iterator[TraceDatabase]:
        # The fake stands in for the connection too: it has cursor() and rollback().
        yield self

    # The production SET TRACE ON/OFF + rollback cleanup, driven by exclusive().
    _safe_close_cursor = staticmethod(Database._safe_close_cursor)
    _reset_trace_state = Database._reset_trace_state
    trace_enabled = Database.trace_enabled
