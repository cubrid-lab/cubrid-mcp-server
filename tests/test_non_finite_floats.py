"""NaN and +/-Infinity are not JSON numbers, so query results must carry them as strings (#597)."""

from __future__ import annotations

import asyncio
import json
import math
from dataclasses import replace
from typing import Any

import pytest

import cubrid_mcp_server.server as server
from cubrid_mcp_server.config import Config
from tests.helpers import single_context

_CONFIG = Config(
    host="localhost",
    port=33000,
    database="demodb",
    user="dba",
    password="",
    readonly=True,
    max_chars=4000,
    max_rows=1000,
)

NON_FINITE = [
    (float("nan"), "NaN"),
    (float("inf"), "Infinity"),
    (float("-inf"), "-Infinity"),
]


class _FloatDB:
    def __init__(self, rows: list[tuple[Any, ...]]) -> None:
        self.rows = rows

    def fetch_many(
        self, sql: str, params: Any = None, max_rows: int | None = None
    ) -> tuple[list[tuple[Any, ...]], bool]:
        return self.rows, False


@pytest.mark.parametrize(("value", "expected"), NON_FINITE)
def test_coerce_returns_non_finite_floats_as_strings(value: float, expected: str) -> None:
    assert server._coerce(value) == expected


@pytest.mark.parametrize("value", [0.0, -0.0, 1.5, -2.25, 1e308, 5e-324, 1e-7])
def test_coerce_keeps_finite_floats_unchanged(value: float) -> None:
    coerced = server._coerce(value)

    assert isinstance(coerced, float)
    assert coerced == value
    assert math.copysign(1.0, coerced) == math.copysign(1.0, value)


def test_rendered_rows_are_strict_json() -> None:
    rendered = server._render_rows(
        [(float("nan"), float("inf"), float("-inf"), 1.5, 7, None, "x")], max_chars=1000
    )

    assert rendered == {
        "rows": [["NaN", "Infinity", "-Infinity", 1.5, 7, None, "x"]],
        "truncated": False,
    }
    # allow_nan=False raises on any NaN/Infinity token, so this is the strict-JSON check.
    assert json.loads(json.dumps(rendered, allow_nan=False)) == rendered


def test_non_finite_values_count_toward_the_character_budget() -> None:
    rows = [(float("inf"),), (float("inf"),)]

    # "Infinity" is 8 characters: one row fits a budget of 8, the second does not.
    assert server._render_rows(rows, max_chars=8) == {"rows": [["Infinity"]], "truncated": True}
    assert server._render_rows(rows, max_chars=16) == {
        "rows": [["Infinity"], ["Infinity"]],
        "truncated": False,
    }


def test_execute_query_returns_strict_json_with_non_finite_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    db = _FloatDB([(1, float("nan")), (2, float("inf")), (3, float("-inf")), (4, 2.5)])
    monkeypatch.setattr(server, "_context", single_context(config=_CONFIG, database=db))

    result = server.execute_query("SELECT id, ratio FROM t")

    assert result["rows"] == [[1, "NaN"], [2, "Infinity"], [3, "-Infinity"], [4, 2.5]]
    assert result["truncated"] is False
    json.dumps(result, allow_nan=False)


def test_execute_query_result_survives_the_fastmcp_tool_call(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """FastMCP rejects a tool result holding a non-finite float, so serialize through it."""
    db = _FloatDB([(float("nan"), float("inf"), float("-inf"), 1.5)])
    config = replace(_CONFIG, max_chars=4000)
    monkeypatch.setattr(server, "_context", single_context(config=config, database=db))

    result = asyncio.run(server.mcp.call_tool("execute_query", {"sql": "SELECT a, b, c, d FROM t"}))

    payload = result.structured_content
    assert payload["rows"] == [["NaN", "Infinity", "-Infinity", 1.5]]
    assert payload["truncated"] is False
    json.dumps(payload, allow_nan=False)
