"""Practical edge-case coverage for rendering, coercion, and identifier quoting.

These tests do not exercise new behavior; they pin down current contracts so
that future refactors don't silently regress them. Organized into sections by
the module/helper under test.
"""

from __future__ import annotations

import datetime
from decimal import Decimal
from typing import Any

import pytest

from cubrid_mcp_server import server

# ---------------------------------------------------------------------------
# A. _render_rows truncation behavior
# ---------------------------------------------------------------------------


def test_render_rows_empty_input() -> None:
    assert server._render_rows([], max_chars=100) == {"rows": [], "truncated": False}


def test_render_rows_all_fit_under_limit() -> None:
    rows = [("a",), ("bb",), ("ccc",)]
    out = server._render_rows(rows, max_chars=100)
    assert out == {"rows": [["a"], ["bb"], ["ccc"]], "truncated": False}


def test_render_rows_truncates_after_limit() -> None:
    rows = [("aaaa",), ("bbbb",), ("cccc",)]
    out = server._render_rows(rows, max_chars=5)
    assert out["truncated"] is True
    assert out["rows"] == [["aaaa"]]


def test_render_rows_unicode_length() -> None:
    rows = [("한글두글자",)]
    assert server._render_rows(rows, max_chars=10) == {"rows": [["한글두글자"]], "truncated": False}


# ---------------------------------------------------------------------------
# B. _coerce type handling for real CUBRID column types
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "value,expected",
    [
        (None, None),
        (True, True),
        (False, False),
        (0, 0),
        (1, 1),
        (-42, -42),
        (3.14, 3.14),
        ("hello", "hello"),
        ("", ""),
    ],
)
def test_coerce_passes_primitives_through(value: Any, expected: Any) -> None:
    assert server._coerce(value) == expected


def test_coerce_datetime_to_string() -> None:
    assert server._coerce(datetime.datetime(2026, 5, 14, 12, 30, 45)) == "2026-05-14 12:30:45"


def test_coerce_date_to_string() -> None:
    assert server._coerce(datetime.date(2026, 5, 14)) == "2026-05-14"


def test_coerce_decimal_to_string() -> None:
    assert server._coerce(Decimal("1.50")) == "1.50"


def test_coerce_bytes_returns_string() -> None:
    assert isinstance(server._coerce(b"\x00\x01\x02"), str)


# ---------------------------------------------------------------------------
# C. _quote_ident escaping for table_row_counts identifier interpolation
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "name,expected",
    [
        ("users", '"users"'),
        ("CamelCase", '"CamelCase"'),
        ('weird"name', '"weird""name"'),
        ('"', '""""'),
        ("a b c", '"a b c"'),
        ("", '""'),
    ],
)
def test_quote_ident_escapes_double_quotes(name: str, expected: str) -> None:
    assert server._quote_ident(name) == expected


@pytest.mark.parametrize("alias", ["c", "catalog"])
@pytest.mark.parametrize("owner", [None, "reporting"])
def test_owner_filter_conditions_and_parameter_order(alias: str, owner: str | None) -> None:
    table = server._Table(owner, "users")
    expected = (
        (f"{alias}.class_name = ?", ("users",))
        if owner is None
        else (f"{alias}.class_name = ? AND {alias}.owner_name = ?", ("users", owner))
    )
    assert server._owner_filter(table, alias) == expected


@pytest.mark.parametrize("left,right", [("c", "a"), ("parent", "child")])
@pytest.mark.parametrize("owner", [None, "reporting"])
def test_same_owner_join_condition(left: str, right: str, owner: str | None) -> None:
    table = server._Table(owner, "users")
    expected = "" if owner is None else f" AND {left}.owner_name = {right}.owner_name"
    assert server._same_owner(table, left, right) == expected


def test_quote_ident_blocks_injection_in_count_query() -> None:
    """A malicious table name should remain a single quoted identifier with doubled quotes."""
    quoted = server._quote_ident('users"; DROP TABLE users; --')
    assert quoted.startswith('"') and quoted.endswith('"')
    assert quoted.count('"') >= 4
