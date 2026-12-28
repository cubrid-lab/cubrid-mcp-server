"""Unit tests for opt-in audit logging (issue #127).

Covers the redaction invariants (no raw SQL / no literal values leak), the
stderr-only guarantee, off-by-default behaviour, and identifier/category
extraction.
"""

from __future__ import annotations

import io
import json
import logging
import os
from dataclasses import replace
from typing import Any

import pytest

from cubrid_mcp_server import server
from cubrid_mcp_server.audit import AuditLogger, _AUDIT_LOGGER_NAME, _category, _identifiers
from cubrid_mcp_server.config import Config, ConnectionRegistry
from cubrid_mcp_server.context import AppContext
from cubrid_mcp_server.database import DatabaseError
from cubrid_mcp_server.safety import UnsafeSQLError
from tests.helpers import single_context

_SECRET = "p@ssw0rd-should-never-appear"
# A secret with the shape of a name, so only its quotes tell it from a table.
_NAME_SHAPED_SECRET = "hunter2_should_never_appear"

_BASE_CONFIG = Config(
    host="h",
    port=33000,
    user="u",
    password="",
    database="d",
    readonly=True,
    max_chars=4000,
    max_rows=1000,
)


class FakeDatabase:
    """Minimal Database stand-in returning canned rows."""

    def __init__(self, rows: list[tuple[Any, ...]] | None = None) -> None:
        self._rows = rows or []

    def fetch_many(
        self,
        sql: str,
        params: tuple[Any, ...] | None = None,
        max_rows: int | None = None,
    ) -> tuple[list[tuple[Any, ...]], bool]:
        return self._rows, False


class FakeWriteDatabase:
    """Minimal Database stand-in for ``execute_write``: one affected row, or
    ``error`` when the server is to reject the statement.
    """

    def __init__(self, error: DatabaseError | None = None) -> None:
        self.writes: list[str] = []
        self._error = error

    def execute_write(self, sql: str, params: tuple[Any, ...] | None = None) -> int:
        self.writes.append(sql)
        if self._error is not None:
            raise self._error
        return 1


def _records(buf: io.StringIO) -> list[dict[str, Any]]:
    return [json.loads(line) for line in buf.getvalue().splitlines() if line.strip()]


# --------------------------------------------------------------------------- #
# Config parsing
# --------------------------------------------------------------------------- #


def test_audit_log_off_by_default() -> None:
    cfg = Config.from_env(
        {
            "CUBRID_HOST": "h",
            "CUBRID_USER": "u",
            "CUBRID_PASSWORD": "p",
            "CUBRID_DATABASE": "d",
        }
    )
    assert cfg.audit_log is False


def test_audit_log_enabled_via_env() -> None:
    cfg = Config.from_env(
        {
            "CUBRID_HOST": "h",
            "CUBRID_USER": "u",
            "CUBRID_PASSWORD": "p",
            "CUBRID_DATABASE": "d",
            "CUBRID_MCP_AUDIT_LOG": "1",
        }
    )
    assert cfg.audit_log is True


# --------------------------------------------------------------------------- #
# Extraction helpers
# --------------------------------------------------------------------------- #


def test_category_is_leading_keyword_only() -> None:
    assert _category("  select * from users") == "SELECT"
    assert _category("WITH t AS (SELECT 1) SELECT * FROM t") == "WITH"
    assert _category("") is None
    assert _category("123 select") is None
    assert _category(None) is None


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        ("-- c\nSELECT * FROM t", "SELECT"),
        ("/* c */ SELECT * FROM t", "SELECT"),
        ("/*c*/SELECT 1", "SELECT"),
        ("// c\nSELECT 1", "SELECT"),
        ("-- c\r\nSELECT 1", "SELECT"),
        ("-- c\rSELECT 1", "SELECT"),
        ("  \n\t-- c\n  /* d */\n\tSELECT 1", "SELECT"),
        ("/* a */ -- b\n /* c */ // d\n WITH x AS (SELECT 1) SELECT * FROM x", "WITH"),
        ("/*+ RECOMPILE */ SELECT 1", "SELECT"),
        # A write statement hidden behind a read keyword in a comment is a write.
        ("-- SELECT\nDELETE FROM t", "DELETE"),
        ("/* SELECT */ DELETE FROM t", "DELETE"),
        ("// SELECT\nINSERT INTO t VALUES (1)", "INSERT"),
        ("/* SELECT */ -- SELECT\n UPDATE t SET a = 1", "UPDATE"),
        # CUBRID block comments do not nest: the text after the first */ is SQL.
        ("/* /* SELECT */ DROP TABLE t */", "DROP"),
        # Comment-only input has no category.
        ("-- only a comment", None),
        ("/* only a block comment */", None),
        ("/* unterminated SELECT", None),
    ],
)
def test_category_ignores_leading_comments(sql: str, expected: str | None) -> None:
    assert _category(sql) == expected


def test_identifiers_strict_and_deduplicated() -> None:
    sql = "SELECT * FROM orders o JOIN customers c ON o.cid = c.id JOIN orders x"
    assert _identifiers(sql) == ["orders", "customers"]
    assert _identifiers("") == []
    assert _identifiers(None) == []


def test_identifiers_ignore_literals_and_subqueries() -> None:
    sql = f"SELECT * FROM users WHERE note = '{_SECRET}'"
    ids = _identifiers(sql)
    assert ids == ["users"]
    assert _SECRET not in "".join(ids)


def test_identifiers_ignore_join_inside_literals_and_comments() -> None:
    # A FROM/JOIN appearing inside a string literal or comment must never be
    # surfaced as an identifier (blocker: literal/comment leakage).
    assert _identifiers(f"SELECT * FROM real WHERE x = 'JOIN {_SECRET}'") == ["real"]
    assert _identifiers("SELECT * FROM real -- JOIN commented_out\n") == ["real"]
    assert _identifiers("SELECT * FROM real /* JOIN blocked */ WHERE 1=1") == ["real"]
    assert _SECRET not in "".join(_identifiers(f"SELECT 1 FROM t WHERE note = 'FROM {_SECRET}'"))


def test_identifiers_ignore_cubrid_and_unterminated_comments_and_literals() -> None:
    # CUBRID's // line comment, a \r line end, and an unterminated block comment
    # or literal (which CUBRID reads to the end of the input) never echo text.
    assert _identifiers("SELECT * FROM real // JOIN commented_out\n") == ["real"]
    assert _identifiers("SELECT * FROM real -- c\rJOIN other") == ["real", "other"]
    assert _identifiers(f"SELECT * FROM real /* JOIN {_SECRET}") == ["real"]
    assert _identifiers(f"SELECT * FROM real WHERE x = 'JOIN {_SECRET}") == ["real"]


def test_identifiers_ignore_literals_under_either_backslash_mode() -> None:
    # With no_backslash_escapes=no, \' does not end the literal, so the JOIN is
    # still literal text; it must not be logged under either server setting.
    sql = f"SELECT * FROM real WHERE note = 'x\\' JOIN {_SECRET} -- still literal'"
    assert _identifiers(sql) == ["real"]


def test_identifiers_ignore_double_quoted_text_that_is_not_a_name() -> None:
    # With ansi_quotes=no, "..." is a string literal; only a strict quoted name
    # is kept for extraction.
    assert _identifiers(f'SELECT * FROM real WHERE x = "JOIN {_SECRET}"') == ["real"]
    assert _identifiers('SELECT * FROM "Real" JOIN "s"."t" ON 1=1') == ["Real", "s.t"]
    assert _identifiers("SELECT * FROM real WHERE x = `JOIN hidden`") == ["real"]


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        ("INSERT INTO orders (id) VALUES (1)", ["orders"]),
        ("insert into app.orders values (1)", ["app.orders"]),
        ("UPDATE orders SET status = 1 WHERE id = 1", ["orders"]),
        ("update app.orders set status = 1", ["app.orders"]),
        ("-- note\n/* hint */ UPDATE orders SET a = 1", ["orders"]),
        ("UPDATE /*+ USE_IDX(orders i) */ orders SET a = 1", ["orders"]),
        ("INSERT /*+ hint */ INTO orders VALUES (1)", ["orders"]),
        ("REPLACE INTO orders VALUES (1)", ["orders"]),
        (
            "MERGE INTO orders o USING (SELECT 1 AS id) s ON (o.id = s.id) "
            "WHEN MATCHED THEN UPDATE SET o.n = 1",
            ["orders"],
        ),
        # ONLY can stand before the table, and a table can have the name of a function.
        ("INSERT INTO ONLY orders (id) VALUES (1)", ["orders"]),
        ("merge into only app.orders o using items i on (o.id = i.id) when", ["app.orders"]),
        (f'INSERT INTO ONLY "{_NAME_SHAPED_SECRET}" VALUES (1)', []),
        ("INSERT INTO dblink (id) VALUES (1)", ["dblink"]),
        # The target table comes first, then the tables the statement reads.
        (
            "INSERT INTO archive SELECT * FROM orders o JOIN customers c ON o.cid = c.id",
            ["archive", "orders", "customers"],
        ),
        (
            "UPDATE orders o INNER JOIN customers c ON o.cid = c.id SET o.x = 1",
            ["orders", "customers"],
        ),
        # An UPDATE right after its WITH clause, as in the CUBRID manual's CTE example.
        (
            "WITH th AS (SELECT SUM(sales_n) AS threshold FROM green_products) "
            "UPDATE green_products gp JOIN th ON 1 = 1 SET price = price + 1",
            ["green_products", "th"],
        ),
        ("WITH x AS (SELECT 1 AS n) UPDATE orders SET n = 1", ["orders"]),
        ("-- note\nWITH x AS (SELECT 1 AS n)\nUPDATE orders SET n = 1", ["orders"]),
        # An alias in the clause can start with the word (a no-break space is part of a name).
        (
            "with x as (select (n) update\u00a0m from orders) update items set n = 1",
            ["orders", "items"],
        ),
        (
            "with x as (select (n) update#m, b from t1 join t2 on 1 = 1) update t3 set n = 1",
            ["t1", "t2", "t3"],
        ),
        (
            "with x as (select (n)\u00a0update, b from t1 join t2 on 1 = 1) update t3 set n = 1",
            ["t1", "t2", "t3"],
        ),
    ],
)
def test_identifiers_record_insert_and_update_targets(sql: str, expected: list[str]) -> None:
    # INSERT INTO <table> and UPDATE <table> SET ... name the table they write, so
    # the audit record of a write says which table it changed (#676). REPLACE and
    # MERGE name theirs after INTO too.
    assert _identifiers(sql) == expected


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        ("UPDATE orders, items SET items.n = 1 WHERE orders.id = items.id", ["orders", "items"]),
        ("update orders o,app.items as i set i.n = 1, i.m = 2", ["orders", "app.items"]),
        (
            "UPDATE orders o\n  , /* c */ items i\n  , customers\nSET o.n = 1, i.n = 2",
            ["orders", "items", "customers"],
        ),
        ("WITH c AS (SELECT 1, 2 FROM x) UPDATE orders, items SET n = 1", ["x", "orders", "items"]),
        ("UPDATE orders CROSS JOIN items, customers SET n = 1", ["orders", "items", "customers"]),
        ("UPDATE classes set#o, settings SET settings.n = 1", ["classes", "settings"]),
        ("UPDATE from_orders SET n = 1", ["from_orders"]),
        ("UPDATE from#old o, t2#x, items SET items.n = 1", ["items"]),
        ("UPDATE asset, person USE INDEX (a, b) SET person.n = 1", ["asset", "person"]),
        # A comma can also stand before an index hint.
        ("UPDATE orders, USE INDEX (a) SET n = 1", ["orders"]),
        ("UPDATE items, orders o, FORCE KEY (a), IGNORE INDEX (b) SET n = 1", ["items", "orders"]),
        ("UPDATE orders o JOIN items i, IGNORE KEY (a) ON i.n = 1 SET n = 1", ["orders", "items"]),
        ("UPDATE orders, SET n = 1", ["orders"]),
        # SET and ON are names in quotes, after a dot and at the start of a longer word.
        ("UPDATE orders set\u00a0o, items SET items.n = 1", ["orders", "items"]),
        ("UPDATE orders \u00a0set, items, app.\u2003 SET items.n = 1", ["orders", "items"]),
        ("UPDATE orders o, items i SET[i].n = 1", ["orders", "items"]),
        ('UPDATE orders "set", items"on", customers SET n = 1', ["orders", "items", "customers"]),
        ("UPDATE app .\n  on o, items SET items.n = 1", ["items"]),
        ('UPDATE app . "orders" o, items@srv, customers SET n = 1', ["items", "customers"]),
        # ALL, ONLY and CLASS come before the name (a no-break space is part of one), and a
        # table function is not a table.
        ("UPDATE ALL orders SET n = 1", ["orders"]),
        ("UPDATE CLASS ONLY orders, ONLY items SET items.n = 1", ["orders", "items"]),
        ("UPDATE ALL [orders], items SET items.n = 1", ["items"]),
        ("UPDATE all\u00a0x SET n = 1", []),
        ("UPDATE orders, TABLE({1, 2}) t (x) SET orders.n = t.x", ["orders"]),
        ("UPDATE orders, JSON_TABLE('[1]', '$' COLUMNS (x INT PATH '$')) j SET n = x", ["orders"]),
        ("UPDATE orders, dblink (srv, 'SELECT 1, 2') AS d (x INT, y INT) SET n = x", ["orders"]),
        ("UPDATE dblink, json_table j SET j.n = 1", ["dblink", "json_table"]),
        # Every table goes through the same checks as the first one.
        (f'UPDATE orders "a, b", "{_NAME_SHAPED_SECRET}" SET n = 1', ["orders"]),
        (f'UPDATE "{_NAME_SHAPED_SECRET}" o, items SET items.n = 1', ["items"]),
        ("UPDATE [orders] o, items#old i, `customers`, app.items SET n = 1", ["app.items"]),
        # Further on, a comma does not have to stand between two tables.
        ("UPDATE orders SET a = 1, b = 2, (c, d) = (SELECT 3, 4)", ["orders"]),
        ("UPDATE orders SET a, b = 1, 2", ["orders"]),
        ("UPDATE orders [o]SET a = 1, b = 2", ["orders"]),
        ("UPDATE orders[o]SET a, b = 1, 2", ["orders"]),
        ('UPDATE orders"o"SET a, b = 1, 2', ["orders"]),
        ('UPDATE orders SET"a",b=1,2', ["orders"]),
        ("UPDATE orders STE a, online = 1", ["orders"]),
        ("UPDATE orders; SELECT a, COUNT(b) FROM items", ["orders", "items"]),
        ("UPDATE orders o, items i JOIN x ON .5 < x.n SET i.n = 1", ["orders", "items", "x"]),
        ("UPDATE orders o JOIN items i ON[i].id = 1SET o.a = 1, o.b = 2", ["orders", "items"]),
        ("UPDATE orders o JOIN items i ON[i].id IN {1, i.n} SET o.n = 1", ["orders", "items"]),
        ("UPDATE orders o JOIN items [i]ON o.id IN {i.id, i.n} SET o.n = 1", ["orders", "items"]),
        ("UPDATE orders USE INDEX (a, b), FORCE INDEX (c) SET n = 1", ["orders"]),
        (
            f"UPDATE orders o JOIN items i ON i.s LIKE 'it's, {_NAME_SHAPED_SECRET}' SET n = 1",
            ["orders", "items"],
        ),
        ("INSERT INTO orders (a) VALUES (1) ON DUPLICATE KEY UPDATE a = 2, b = 3", ["orders"]),
        # An alias that starts with UPDATE is not the keyword (# and a no-break space are
        # part of the name).
        ("SELECT (n) update#n, items FROM orders", ["orders"]),
        ("SELECT (n) update\u00a0n, items FROM orders", ["orders"]),
    ],
)
def test_identifiers_record_every_table_an_update_lists(sql: str, expected: list[str]) -> None:
    # UPDATE a, b SET b.n = 1 writes b, so recording only a would name the wrong table.
    assert _identifiers(sql) == expected


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        # CUBRID reads any word after a dot or an arrow as a name, so insert, replace
        # and merge are columns here, and v is the variable their value goes into.
        ("SELECT t.insert INTO v FROM orders t", ["orders"]),
        ("SELECT t.replace INTO v FROM orders t", ["orders"]),
        ("SELECT t.merge INTO v FROM orders t", ["orders"]),
        ("SELECT T.INSERT INTO V FROM orders T", ["orders"]),
        ("SELECT t . insert INTO v FROM orders t", ["orders"]),
        ("SELECT t.\n  insert INTO v FROM orders t", ["orders"]),
        ("SELECT t->insert INTO v FROM orders t", ["orders"]),
        ("SELECT [t].insert INTO v FROM orders [t]", ["orders"]),
        # A longer name that ends in the word is a column too: # and any character
        # outside ASCII are part of a CUBRID name (CUBRID rejects $).
        ("SELECT last_insert INTO v FROM orders", ["orders"]),
        ("SELECT #insert INTO v FROM orders", ["orders"]),
        ("SELECT €merge INTO v FROM orders", ["orders"]),
        ("SELECT x$insert INTO v FROM orders", ["orders"]),
        ("SELECT insert\u00a0INTO v FROM orders", ["orders"]),
        # The keyword still names its table when the statement reads such a column, and
        # when it starts an INSERT inside another one.
        ("INSERT INTO archive SELECT t.insert FROM orders t", ["archive", "orders"]),
        ("INSERT INTO orders (item) VALUES (INSERT INTO items VALUES (1))", ["orders", "items"]),
    ],
)
def test_identifiers_tell_a_column_named_insert_from_the_keyword(
    sql: str, expected: list[str]
) -> None:
    # Recording the variable v would name a table the statement never touched.
    assert _identifiers(sql) == expected


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        # Only an UPDATE that starts the statement (or its WITH clause's final
        # query) names a table. A later UPDATE is followed by a column, OF or a
        # keyword, none of which is a table.
        ("INSERT INTO orders (id, n) VALUES (1, 1) ON DUPLICATE KEY UPDATE n = n + 1", ["orders"]),
        # A line break before that UPDATE does not make it the start of a statement.
        (
            "INSERT INTO orders (id, n) VALUES (1, 1) ON DUPLICATE KEY\n    UPDATE n = n + 1",
            ["orders"],
        ),
        ("SELECT * FROM orders WHERE id = 1 FOR UPDATE OF orders", ["orders"]),
        ("GRANT SELECT, UPDATE ON orders TO reporter", []),
        ("UPDATE OBJECT x SET n = 1", []),
        (
            "ALTER TABLE orders ADD FOREIGN KEY (cid) REFERENCES customers (id) ON UPDATE CASCADE",
            [],
        ),
        # CUBRID rejects these: an alias named update, a FROM where the table belongs, a dot
        # after a parenthesis. The error record still names only the tables.
        ("SELECT (n) update FROM orders", ["orders"]),
        ("SELECT (a), COUNT(*) update FROM orders GROUP BY a, b", ["orders"]),
        ("SELECT (n) FROM (SELECT 1 AS n) update WHERE n = 1", []),
        ("SELECT (SELECT 1) UPDATE orders SET n = 1", []),
        ("WITH c AS (SELECT 1 AS n) SELECT (n) update FROM c ORDER BY a, b", ["c"]),
        ("UPDATE\nFROM orders SET n = 1", ["orders"]),
        ("INSERT INTO TABLE orders VALUES (1)", ["orders"]),
        ("INSERT INTO FROM orders", ["orders"]),
        ("UPDATE JOIN orders SET n = 1", ["orders"]),
        ("INSERT INTO VALUES (1)", []),
        ("INSERT INTO SELECT * FROM orders", ["orders"]),
        ("SELECT (SELECT n FROM orders).n", ["orders"]),
        # Outside INSERT, REPLACE and MERGE, INTO is followed by a variable.
        ("SELECT name INTO v FROM orders WHERE id = 1", ["orders"]),
        ("FETCH order_cursor INTO v", []),
    ],
)
def test_identifiers_skip_into_and_update_that_name_no_table(sql: str, expected: list[str]) -> None:
    assert _identifiers(sql) == expected


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        # UPDATE STATISTICS ON refreshes optimizer statistics: STATISTICS is part of
        # the statement there, not a table, so it is never recorded.
        ("UPDATE STATISTICS ON orders", []),
        ("update statistics on app.orders, customers with fullscan", []),
        ("UPDATE STATISTICS ON ALL CLASSES", []),
        ("UPDATE STATISTICS ON CATALOG CLASSES WITH FULLSCAN", []),
        ("UPDATE /* refresh */ STATISTICS\n  ON orders", []),
        ("WITH c AS (SELECT 1) UPDATE STATISTICS ON orders", []),
        # A table or schema named statistics is still recorded. CUBRID reserves the
        # word, so an unquoted table of that name is written after its schema.
        ("UPDATE app.statistics SET n = 1", ["app.statistics"]),
        ("UPDATE statistics SET n = 1", ["statistics"]),
        ("UPDATE statistics s SET s.n = 1 WHERE s.id = 1", ["statistics"]),
        ("UPDATE statistics.orders SET n = 1", ["statistics.orders"]),
    ],
)
def test_identifiers_skip_update_statistics_but_keep_a_table_named_statistics(
    sql: str, expected: list[str]
) -> None:
    assert _identifiers(sql) == expected


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        # The whole name, the schema or the table part, for each keyword.
        (f'UPDATE "{_NAME_SHAPED_SECRET}" SET n = 1', []),
        (f'UPDATE "{_NAME_SHAPED_SECRET}".orders SET n = 1', []),
        (f'UPDATE app."{_NAME_SHAPED_SECRET}" SET n = 1', []),
        (f'UPDATE "{_NAME_SHAPED_SECRET}"o SET o.n = 1', []),
        (f'WITH c AS (SELECT 1 AS n) UPDATE "{_NAME_SHAPED_SECRET}" SET n = 1', []),
        (f'INSERT INTO "{_NAME_SHAPED_SECRET}" VALUES (1)', []),
        (f'INSERT INTO "{_NAME_SHAPED_SECRET}".orders VALUES (1)', []),
        (f'INSERT INTO app."{_NAME_SHAPED_SECRET}"(id) VALUES (1)', []),
        (f'REPLACE INTO "{_NAME_SHAPED_SECRET}" VALUES (1)', []),
        (
            f'MERGE INTO "{_NAME_SHAPED_SECRET}" o USING (SELECT 1 AS id) s ON (o.id = s.id) '
            "WHEN MATCHED THEN UPDATE SET o.n = 1",
            [],
        ),
        # The name is dropped whole: its last part is not read as a JOIN.
        (f'UPDATE "app".join "{_NAME_SHAPED_SECRET}" SET n = 1', []),
        (f'UPDATE only.join "{_NAME_SHAPED_SECRET}" SET n = 1', ["only.join"]),
        # The rest of the statement is read as before, and a bare name is kept when
        # only its alias is quoted.
        (f'INSERT INTO "{_NAME_SHAPED_SECRET}" SELECT * FROM orders', ["orders"]),
        (f'UPDATE "{_NAME_SHAPED_SECRET}" o JOIN items i ON o.id = i.id SET o.n = 1', ["items"]),
        (f'UPDATE orders "{_NAME_SHAPED_SECRET}" SET n = 1', ["orders"]),
    ],
)
def test_identifiers_skip_a_double_quoted_insert_or_update_target(
    sql: str, expected: list[str]
) -> None:
    # With ansi_quotes=no a double-quoted token is a string literal, even where the
    # statement needs a table name, so it is never recorded as the written table.
    assert _identifiers(sql) == expected


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        # The plain search takes the from of x#from for the keyword and app.join for its table,
        # so it never reaches the quoted word. The rules for whole names pass over x#from, and
        # then the join of app.join looks like the keyword.
        (f'SELECT * FROM x#from app.join "{_NAME_SHAPED_SECRET}"', []),
        (f'UPDATE x#from app.join "{_NAME_SHAPED_SECRET}" SET n = 1', []),
        (
            f'SELECT * FROM x#from app.join "{_NAME_SHAPED_SECRET}" -- JOIN "{_NAME_SHAPED_SECRET}"',
            [],
        ),
        # Behind a name that is not kept, the plain search takes the JOIN or FROM for the table.
        (f'SELECT * FROM [orders] JOIN "{_NAME_SHAPED_SECRET}" ON 1 = 1', []),
        (f'SELECT t.join [x] FROM app."{_NAME_SHAPED_SECRET}" t', []),
        # A no-break space separates two words for the plain search, as before.
        (f'SELECT * FROM [orders]\u00a0JOIN "{_NAME_SHAPED_SECRET}" ON 1 = 1', []),
        (f'SELECT * FROM [orders] JOIN\u00a0"{_NAME_SHAPED_SECRET}" ON 1 = 1', []),
        (f'INSERT INTO xfrom\u00a0from join "{_NAME_SHAPED_SECRET}" VALUES (1)', []),
        # A quoted table that both searches find is recorded. A bare one needs only _TABLE_REF.
        ('select * from "orders" o join app."items" i on o.id = i.id', ["orders", "app.items"]),
        (
            'INSERT INTO "orders" SELECT i.id FROM items i JOIN "orders" o ON 1 = 1',
            ["items", "orders"],
        ),
        (
            'UPDATE "orders" SET n = (SELECT 1 FROM items i JOIN "orders" o ON 1 = 1)',
            ["items", "orders"],
        ),
        ('SELECT * FROM [orders] JOIN items ON 1 = 1 JOIN "parts" ON 1 = 1', ["items", "parts"]),
    ],
)
def test_identifiers_record_no_quoted_word_that_a_plain_from_or_join_search_misses(
    sql: str, expected: list[str]
) -> None:
    # The rules for whole names must not lead to a quoted word, which can be a string literal
    # (ansi_quotes=no), that a plain search for FROM and JOIN never recorded.
    assert _identifiers(sql) == expected


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        # A bracket, backtick or non-strict double-quoted name is not kept, and the
        # word after it must not be taken for the table in its place.
        ("UPDATE `orders` SET a = 1", []),
        ("UPDATE [orders] SET a = 1", []),
        ("INSERT INTO `orders` VALUES (1)", []),
        ('INSERT INTO "low cost" VALUES (1)', []),
        ("SELECT * FROM [orders] WHERE a = 1", []),
        ("SELECT * FROM `orders` o JOIN customers c ON o.cid = c.id", ["customers"]),
    ],
)
def test_identifiers_drop_a_quoted_name_without_taking_the_next_word(
    sql: str, expected: list[str]
) -> None:
    assert _identifiers(sql) == expected


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        # A name that goes on past the strict regex is dropped, not cut short:
        # orders#archive, orders_주문 and orders€x are whole CUBRID names, and so is
        # a name with a no-break space in it (CUBRID rejects $).
        ("UPDATE orders#archive SET n = 1", []),
        ("INSERT INTO orders#archive VALUES (1)", []),
        ("SELECT * FROM orders#archive", []),
        ("SELECT * FROM a JOIN orders#archive b ON a.id = b.id", ["a"]),
        ("UPDATE orders_주문 SET n = 1", []),
        ("UPDATE orders€x SET n = 1", []),
        ("SELECT * FROM orders\u00a0x", []),
        ("UPDATE orders$x SET n = 1", []),
        ('SELECT * FROM "app".orders#archive', []),
        # It is passed over with all its parts, so none of them is read as a keyword (a space
        # outside ASCII, such as a no-break space, is part of a CUBRID name).
        (f'SELECT * FROM app.join\u00a0"{_NAME_SHAPED_SECRET}"', []),
        (f'SELECT * FROM "app".join\u2003 "{_NAME_SHAPED_SECRET}"', []),
        ('SELECT * FROM "app".join\u2003 o', []),
        (f'SELECT * FROM app . join "{_NAME_SHAPED_SECRET}"', []),
        (f'INSERT INTO join\u00a0x.join "{_NAME_SHAPED_SECRET}" VALUES (1)', []),
        ("UPDATE from\u00a0from JOIN orders ON 1 = 1 SET orders.n = 1", ["orders"]),
        ("UPDATE \u00a0from JOIN orders ON 1 = 1 SET orders.n = 1", ["orders"]),
        # It ends where CUBRID ends it, and what follows is read as before.
        ('SELECT * FROM orders#x"o"JOIN items ON 1 = 1', ["items"]),
        ('UPDATE app . "orders"JOIN items ON 1 = 1 SET items.n = 1', ["items"]),
        ("SELECT * FROM app.\u2003 JOIN orders ON 1 = 1", ["orders"]),
        ("SELECT * FROM 1. JOIN orders", ["orders"]),
        ("SELECT * FROM app.1. JOIN orders", ["orders"]),
        # Such a space does not separate a keyword from the table being written.
        ("UPDATE \u00a0orders, items SET items.n = 1", ["items"]),
        ("UPDATE \u00a0only x SET n = 1", []),
        ("INSERT INTO\u3000orders SELECT * FROM a", ["a"]),
        ("INSERT INTO join\u00a0orders SELECT * FROM a", ["a"]),
        # A schema whose table part is not kept is not recorded as the table, and
        # neither is one that whitespace or a comment parts from its dot.
        ("UPDATE app.`orders` SET n = 1", []),
        ("INSERT INTO app.[orders] VALUES (1)", []),
        ('SELECT * FROM "app".`orders` WHERE n = 1', []),
        ("SELECT * FROM app.`orders` WHERE n = 1", []),
        ('UPDATE dba . "orders" SET n = 1', []),
        ("UPDATE dba\n.orders SET n = 1", []),
        ('SELECT * FROM "dba"/* c */."orders"', []),
        # A whole name is kept whatever comes right after it: a parenthesis, a
        # comment, the @server of a dblink table or an alias with no space before it.
        ("UPDATE app.orders SET n = 1", ["app.orders"]),
        ("INSERT INTO orders(id) VALUES (1)", ["orders"]),
        ("UPDATE orders/* note */SET n = 1", ["orders"]),
        ("SELECT * FROM orders@srv", ["orders"]),
        ('SELECT * FROM orders"o"', ["orders"]),
        ("SELECT * FROM orders[o]", ["orders"]),
        # A double-quoted name ends at its closing quote.
        ('SELECT * FROM "orders"o', ["orders"]),
        ('SELECT * FROM "orders"#x', ["orders"]),
        ('SELECT * FROM "orders"€x', ["orders"]),
        ('SELECT * FROM app."orders"o', ["app.orders"]),
    ],
)
def test_identifiers_keep_only_a_whole_name(sql: str, expected: list[str]) -> None:
    # Recording orders for orders#archive, or the schema app for app.`orders`, would
    # name a table the statement never touched.
    assert _identifiers(sql) == expected


def test_identifiers_ignore_into_and_update_inside_literals_and_comments() -> None:
    # An INTO or UPDATE inside a literal or comment never echoes the text after it.
    assert _identifiers(f"UPDATE orders SET note = 'INTO {_SECRET}'") == ["orders"]
    assert _identifiers(f"SELECT * FROM real WHERE x = 'INTO {_SECRET}'") == ["real"]
    assert _identifiers(f"SELECT * FROM real /* INTO {_SECRET} */") == ["real"]
    assert _identifiers(f"INSERT INTO t VALUES ('INTO {_SECRET}") == ["t"]
    assert _identifiers("/* UPDATE hidden SET a = 1 */ SELECT 1") == []
    assert _identifiers("-- UPDATE hidden SET a = 1\nSELECT 1") == []


# --------------------------------------------------------------------------- #
# AuditLogger behaviour
# --------------------------------------------------------------------------- #


def test_disabled_logger_emits_nothing() -> None:
    buf = io.StringIO()
    audit = AuditLogger(False, stream=buf)
    with audit.track("execute_query", f"SELECT '{_SECRET}'") as outcome:
        outcome.row_count = 1
    audit.record(tool="execute_query", status="ok", sql="SELECT 1")
    assert buf.getvalue() == ""


def test_success_record_shape_and_redaction() -> None:
    buf = io.StringIO()
    audit = AuditLogger(True, stream=buf)
    sql = f"SELECT id FROM users WHERE pw = '{_SECRET}'"
    with audit.track("execute_query", sql) as outcome:
        outcome.row_count = 3
        outcome.truncated = False

    records = _records(buf)
    assert len(records) == 1
    rec = records[0]
    assert rec["tool"] == "execute_query"
    assert rec["status"] == "ok"
    assert rec["category"] == "SELECT"
    assert rec["identifiers"] == ["users"]
    assert rec["row_count"] == 3
    assert rec["truncated"] is False
    assert rec["sql_length"] == len(sql)
    assert isinstance(rec["duration_ms"], int)
    # Redaction: neither the secret literal nor the raw SQL text appears.
    assert _SECRET not in buf.getvalue()
    assert sql not in buf.getvalue()


def test_error_path_is_audited_and_redacted() -> None:
    buf = io.StringIO()
    audit = AuditLogger(True, stream=buf)
    sql = f"DELETE FROM users WHERE pw = '{_SECRET}'"

    with pytest.raises(ValueError):
        with audit.track("execute_query", sql):
            raise ValueError(f"boom {_SECRET}")

    records = _records(buf)
    assert len(records) == 1
    rec = records[0]
    assert rec["status"] == "error"
    assert rec["category"] == "DELETE"
    assert rec["error_type"] == "ValueError"  # sanitized: class name only
    # The exception message embedded the secret; it must not be logged.
    assert _SECRET not in buf.getvalue()


def test_repeated_construction_does_not_double_log() -> None:
    buf1 = io.StringIO()
    AuditLogger(True, stream=buf1)
    buf2 = io.StringIO()
    audit = AuditLogger(True, stream=buf2)
    audit.record(tool="execute_query", status="ok", sql="SELECT 1")
    # The first logger's handler was replaced, so only buf2 receives the record.
    assert buf1.getvalue() == ""
    assert len(_records(buf2)) == 1


def test_preexisting_handler_is_removed_for_stderr_only() -> None:
    # A handler an embedder may have installed (e.g. pointed at stdout) on the
    # dedicated audit logger must be removed so audit output stays stderr-only.
    import logging

    from cubrid_mcp_server.audit import _AUDIT_LOGGER_NAME

    stray = io.StringIO()
    logger = logging.getLogger(_AUDIT_LOGGER_NAME)
    rogue = logging.StreamHandler(stray)
    logger.addHandler(rogue)
    try:
        buf = io.StringIO()
        audit = AuditLogger(True, stream=buf)
        audit.record(tool="execute_query", status="ok", sql="SELECT 1")
        assert stray.getvalue() == ""  # rogue handler was removed
        assert len(_records(buf)) == 1
    finally:
        logger.removeHandler(rogue)


# --------------------------------------------------------------------------- #
# Server integration: stderr-only guarantee
# --------------------------------------------------------------------------- #


def test_execute_query_audits_without_stdout(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    buf = io.StringIO()
    config = replace(_BASE_CONFIG, audit_log=True)
    fake = FakeDatabase(rows=[(1,), (2,)])
    monkeypatch.setattr(
        server,
        "_context",
        single_context(config=config, database=fake, audit=AuditLogger(True, stream=buf)),
    )

    sql = f"SELECT id FROM accounts WHERE token = '{_SECRET}'"
    result = server.execute_query(sql)
    assert result["row_count"] == 2

    captured = capsys.readouterr()
    assert captured.out == ""  # stdout is the MCP protocol stream — must stay clean

    records = _records(buf)
    assert len(records) == 1
    assert records[0]["tool"] == "execute_query"
    assert records[0]["identifiers"] == ["accounts"]
    assert _SECRET not in buf.getvalue()


def test_records_name_the_connection_that_ran_the_statement(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    class _FailingDatabase(FakeDatabase):
        def fetch_many(self, *args: Any, **kwargs: Any) -> Any:
            raise RuntimeError("boom")

    config = replace(_BASE_CONFIG, audit_log=True)
    context = AppContext(
        registry=ConnectionRegistry(configs={"default": config, "reporting": config}),
        databases={  # type: ignore[arg-type]
            "default": FakeDatabase(rows=[(1,)]),
            "reporting": _FailingDatabase(),
        },
    )
    monkeypatch.setattr(server, "_context", context)

    server.execute_query("SELECT 1")
    with pytest.raises(RuntimeError, match="boom"):
        server.execute_query("SELECT 1", connection=" Reporting ")

    records = [json.loads(line) for line in capsys.readouterr().err.splitlines() if line[0] == "{"]
    assert [(r["connection"], r["status"]) for r in records] == [
        ("default", "ok"),
        ("reporting", "error"),
    ]


def test_context_from_env_names_each_connection_in_its_records(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # The server builds its loggers in from_env(), not in the constructor.
    env = {
        "CUBRID_HOST": "h",
        "CUBRID_DATABASE": "d",
        "CUBRID_USER": "u",
        "CUBRID_PASSWORD": "",
        "CUBRID_MCP_AUDIT_LOG": "1",
        "CUBRID_CONNECTIONS": "reporting",
        "CUBRID_REPORTING_HOST": "h2",
        "CUBRID_REPORTING_DATABASE": "d2",
        "CUBRID_REPORTING_USER": "u2",
        "CUBRID_REPORTING_PASSWORD": "",
        "CUBRID_REPORTING_MCP_AUDIT_LOG": "1",
    }
    for key in [name for name in os.environ if name.startswith("CUBRID_")]:
        monkeypatch.delenv(key)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr(
        "cubrid_mcp_server.context.Database", lambda config: FakeDatabase(rows=[(1,)])
    )
    monkeypatch.setattr(server, "_context", AppContext.from_env())

    server.execute_query("SELECT 1")
    server.execute_query("SELECT 1", connection="reporting")

    records = [json.loads(line) for line in capsys.readouterr().err.splitlines() if line[0] == "{"]
    assert [r["connection"] for r in records] == ["default", "reporting"]


@pytest.mark.parametrize(
    ("sql", "category"),
    [
        (f"INSERT INTO accounts (token) VALUES ('{_SECRET}')", "INSERT"),
        (f"UPDATE accounts SET token = '{_SECRET}' WHERE id = 1", "UPDATE"),
    ],
)
def test_execute_write_audit_record_names_the_target_table(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    sql: str,
    category: str,
) -> None:
    buf = io.StringIO()
    config = replace(_BASE_CONFIG, audit_log=True, write_enabled=True)
    fake = FakeWriteDatabase()
    monkeypatch.setattr(
        server,
        "_context",
        single_context(config=config, database=fake, audit=AuditLogger(True, stream=buf)),
    )

    assert server.execute_write(sql) == {"affected_rows": 1}
    assert fake.writes == [sql]
    assert capsys.readouterr().out == ""

    records = _records(buf)
    assert len(records) == 1
    assert records[0]["tool"] == "execute_write"
    assert records[0]["category"] == category
    assert records[0]["identifiers"] == ["accounts"]
    assert _SECRET not in buf.getvalue()


@pytest.mark.parametrize(
    ("tool", "sql", "error_type"),
    [
        # Allowed by the write guard, which reads only the leading keyword, and then
        # rejected by the server.
        ("execute_write", f'UPDATE "{_NAME_SHAPED_SECRET}" SET n = 1', "DatabaseError"),
        ("execute_write", f'INSERT INTO "{_NAME_SHAPED_SECRET}" VALUES (1)', "DatabaseError"),
        ("execute_write", f'DELETE FROM x#from app.join "{_NAME_SHAPED_SECRET}"', "DatabaseError"),
        # Rejected before it reaches the server.
        ("execute_write", f'UPDATE "{_NAME_SHAPED_SECRET}" SET n = 1; COMMIT', "UnsafeSQLError"),
        ("execute_query", f'UPDATE "{_NAME_SHAPED_SECRET}" SET n = 1', "UnsafeSQLError"),
        (
            "execute_query",
            f'SELECT * FROM [orders] JOIN "{_NAME_SHAPED_SECRET}"; COMMIT',
            "UnsafeSQLError",
        ),
    ],
)
def test_error_record_never_names_a_dropped_double_quoted_name(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tool: str,
    sql: str,
    error_type: str,
) -> None:
    # Tracking starts before the statement is checked or run, so a rejected one is
    # recorded too. With ansi_quotes=no a double-quoted word is a string literal, and
    # the record must not repeat one that is the target, or one after FROM or JOIN that
    # the plain search misses.
    buf = io.StringIO()
    config = replace(_BASE_CONFIG, audit_log=True, write_enabled=True)
    fake = FakeWriteDatabase(error=DatabaseError("write failed: ProgrammingError"))
    monkeypatch.setattr(
        server,
        "_context",
        single_context(config=config, database=fake, audit=AuditLogger(True, stream=buf)),
    )

    with pytest.raises((DatabaseError, UnsafeSQLError)):
        getattr(server, tool)(sql)
    assert capsys.readouterr().out == ""

    records = _records(buf)
    assert len(records) == 1
    assert records[0]["tool"] == tool
    assert records[0]["status"] == "error"
    assert records[0]["error_type"] == error_type
    assert records[0]["identifiers"] == []
    assert _NAME_SHAPED_SECRET not in buf.getvalue()


def test_execute_query_no_audit_when_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    buf = io.StringIO()
    fake = FakeDatabase(rows=[(1,)])
    # audit_log defaults False; injected logger is disabled and must emit nothing.
    monkeypatch.setattr(
        server,
        "_context",
        single_context(config=_BASE_CONFIG, database=fake, audit=AuditLogger(False, stream=buf)),
    )
    server.execute_query("SELECT 1")
    assert buf.getvalue() == ""


@pytest.mark.parametrize("default_audit", [False, True])
@pytest.mark.parametrize("default_connection", [None, "default"])
@pytest.mark.parametrize("reporting_connection", ["reporting", "  REPORTING "])
def test_execute_query_audit_emission_follows_selected_connection(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    request: pytest.FixtureRequest,
    default_audit: bool,
    default_connection: str | None,
    reporting_connection: str,
) -> None:
    logger = logging.getLogger(_AUDIT_LOGGER_NAME)
    previous_level = logger.level
    request.addfinalizer(lambda: logger.setLevel(previous_level))
    monkeypatch.setattr(logger, "handlers", [])
    monkeypatch.setattr(logger, "propagate", logger.propagate)

    registry = ConnectionRegistry(
        configs={
            "default": replace(_BASE_CONFIG, audit_log=default_audit, password=_SECRET),
            "reporting": replace(_BASE_CONFIG, audit_log=not default_audit, password=_SECRET),
        }
    )
    ctx = AppContext(
        registry=registry,
        databases={
            "default": FakeDatabase(rows=[(1,)]),
            "reporting": FakeDatabase(rows=[(2,), (3,)]),
        },  # type: ignore[dict-item]
    )
    monkeypatch.setattr(server, "_context", ctx)

    literal = "query-literal-should-never-appear"
    sql = f"SELECT id FROM accounts WHERE token = '{literal}'"
    for connection, enabled, expected_rows in [
        (default_connection, default_audit, 1),
        (reporting_connection, not default_audit, 2),
    ]:
        result = server.execute_query(sql, connection=connection)
        assert result["row_count"] == expected_rows

        captured = capsys.readouterr()
        assert captured.out == ""
        assert sql not in captured.err
        assert literal not in captured.err
        assert _SECRET not in captured.err
        records = [json.loads(line) for line in captured.err.splitlines()]
        if enabled:
            assert len(records) == 1
            assert records[0]["tool"] == "execute_query"
            assert records[0]["status"] == "ok"
            assert records[0]["category"] == "SELECT"
            assert records[0]["identifiers"] == ["accounts"]
            assert records[0]["row_count"] == expected_rows
        else:
            assert records == []
