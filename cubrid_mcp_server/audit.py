"""Opt-in, redaction-safe audit logging for executed statements.

When ``CUBRID_MCP_AUDIT_LOG`` is enabled (off by default) the server emits one
structured JSON record per audited statement so operators can review what the
LLM ran — connection name, statement *category*, timing, row counts, and conservatively
extracted table identifiers. It is a security/observability aid, not a full
query log.

Redaction is a hard invariant:

- The **raw SQL text is never logged** — only its leading keyword (category),
  its length, and table identifiers that match a strict identifier regex.
- Bound parameters and literal values are never logged.
- Errors are reduced to the exception class name via
  :func:`cubrid_mcp_server.database.sanitize_error`, never the raw message.

Records are written to **stderr only**. stdout is reserved for the MCP
JSON-RPC protocol stream, so the audit logger uses a dedicated logger with a
late-bound stderr handler and ``propagate = False`` — it can never leak onto
stdout even if an embedder points root logging there.
"""

from __future__ import annotations

import json
import logging
import re
import sys
import time
from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Iterator, TextIO

from cubrid_mcp_server.config import DEFAULT_CONNECTION
from cubrid_mcp_server.database import sanitize_error
from cubrid_mcp_server.safety import lex_sql

_AUDIT_LOGGER_NAME = "cubrid_mcp_server.audit"

# A single, strict SQL identifier: a bare or double-quoted name, optionally
# schema-qualified (``schema.table``). Deliberately conservative — anything that
# does not match this shape is dropped rather than risk echoing a literal.
_IDENTIFIER = r'(?:"[A-Za-z_][A-Za-z0-9_]*"|[A-Za-z_][A-Za-z0-9_]*)'
# A character of a bare name: an ASCII letter, digit, _ or # (orders#archive is one
# CUBRID name), any character outside ASCII, which CUBRID also reads as part of a name,
# or $, which CUBRID rejects in a name.
_NAME_CHAR = r"[A-Za-z0-9_$#\x80-\U0010ffff]"
# What separates two words in CUBRID. \s also matches a no-break space and the other spaces
# outside ASCII, which are part of a name there. Only FROM and JOIN still use \s, as before.
_SPACE = r"[ \t\r\n]"
# Only a whole name is kept, never a cut-short one. A dot after the name, even past
# whitespace or a comment, means a qualified name goes on (app.`orders`, whose quoted
# table part is not kept, or app . orders), and so does another character of a bare
# name. A double-quoted name ends at its closing quote ("orders"o is the table orders
# with the alias o).
_NAME_END = rf'(?!{_SPACE}*\.)(?:(?<=")|(?!{_NAME_CHAR}))'
# One bare or double-quoted part of any name, recorded or not. Only a dot joins two parts, so
# orders#x"o"JOIN is a name, its alias and a keyword.
_NAME_PART = rf'(?:(?![0-9]){_NAME_CHAR}++|"\w*")'
# A table name follows FROM or JOIN, the INTO of INSERT, REPLACE or MERGE, or an
# UPDATE that starts the statement or comes right after its WITH clause (after the
# closing parenthesis). Elsewhere INTO is followed by a variable (SELECT ... INTO
# v, FETCH ... INTO v) and UPDATE by a column (ON DUPLICATE KEY UPDATE n = 1), by
# OF (FOR UPDATE OF t) or by a keyword (ON UPDATE CASCADE). In UPDATE STATISTICS
# ON t, STATISTICS is part of the statement, not a table. A table named statistics
# is still kept (UPDATE app.statistics SET ...), since ON never follows the table
# name there. The first group is set when the name is the table being written, or listed
# with it. A name that is not recorded is still consumed, with each part behind a dot. If the
# search went on inside it, it would take the join of app.join, followed by a no-break
# space, for the keyword and record the next word.
#
# A column can be named insert, replace or merge, or end in one of them, and the
# name after its INTO is a variable (SELECT t.insert INTO v). The first alternative
# takes such a word out and records nothing: after a dot or an arrow, where CUBRID
# reads any word as a name, and right after #, $ or a character outside ASCII, which
# continue a name (see _NAME_END). Everywhere else CUBRID reserves the three words.
_UPDATE = rf"(?:\A|\)){_SPACE}*UPDATE{_NAME_END}"
# CUBRID reserves all of these words. The first four stand before the table being written
# (INSERT INTO ONLY a, UPDATE CLASS ONLY a SET ...). None of the others is a table: an
# UPDATE goes on after a comma with an index hint too (UPDATE a, USE INDEX (i) SET ...),
# UPDATE OBJECT x takes a variable, and the rest follow a table that was left out. FROM and
# JOIN still name their own: the record of a rejected UPDATE FROM orders holds orders.
_BEFORE_NAME = (
    rf"(?:{_SPACE}+(?:ALL|ONLY|CLASS|TABLE){_NAME_END})*+"
    rf"(?!{_SPACE}+(?:USE|FORCE|IGNORE|OBJECT|FROM|JOIN|SELECT|SET|VALUES)(?!{_NAME_CHAR}))"
)
_TABLE_REF = re.compile(
    rf"(?:(?:\.|->){_SPACE}*|[#$]|[^\x00-\x7f])(?:INSERT|REPLACE|MERGE)\b"
    rf"|(?:\b(?:FROM|JOIN)\s++|({_UPDATE}{_BEFORE_NAME}"
    rf"(?!{_SPACE}+(?:STATISTICS{_SPACE}+ON\b|(?:JSON_TABLE|DBLINK){_SPACE}*\())"
    rf"|\b(?:INSERT|REPLACE|MERGE){_SPACE}+INTO{_BEFORE_NAME}){_SPACE}++)"
    rf"(?:({_IDENTIFIER}(?:\.{_IDENTIFIER})?){_NAME_END}"
    rf"|{_NAME_PART}(?:{_SPACE}*\.{_SPACE}*{_NAME_PART})*+)",
    re.IGNORECASE,
)
# FROM and JOIN as they were read before the rules above. With ansi_quotes=no a double-quoted
# name is a string literal, so one after these two words is recorded only if this search finds
# it too: the record then never holds a quoted word that was not recorded before. The rules
# alone would add the "v" of FROM x#from app.join "v" and of FROM [a] JOIN "v". A change to
# this pattern, even a stricter one, can add such a word as well.
_FROM_OR_JOIN = re.compile(
    rf"\b(?:FROM|JOIN)\s+({_IDENTIFIER}(?:\.{_IDENTIFIER})?)",
    re.IGNORECASE,
)
# The tables at the start of an UPDATE, read name by name up to the word SET or ON or an
# opening parenthesis. The word can touch a quoted name ("o"SET"n"), but in quotes, after
# a dot and at the start of a longer word (set#o) it is a name itself. A comma there stands
# before the next table (UPDATE a x, b AS y SET ...) or an index hint. Further on it can
# also split assignments, arguments or hints, so a table listed that late is not found. The
# *+ keeps the scan from stepping back into a word, which would also be slow.
_UPDATE_START = re.compile(
    rf'{_UPDATE}(?:"\w*"|(?:\.{_SPACE}*|(?!(?:SET|ON)(?!{_NAME_CHAR}))){_NAME_CHAR}+'
    rf"|{_SPACE}|[.,@\x00])*+(?=SET|ON|\()",
    re.IGNORECASE,
)
_WITH = re.compile(rf"{_SPACE}*WITH\b", re.IGNORECASE)
_LEADING_WORD = re.compile(r"[A-Za-z]+")

# A double-quoted name that :data:`_IDENTIFIER` can match. Any other quoted text
# (a string literal, or a quoted name that could be a literal when the server
# runs with ``ansi_quotes=no``) is noise.
_STRICT_QUOTED_IDENTIFIER = re.compile(r'"[A-Za-z_][A-Za-z0-9_]*"')

# Fills a literal or a quoted name that is not kept when identifiers are
# extracted. No name matches it, so the word after a dropped name is never
# taken for the table (``UPDATE `orders` SET ...`` must not record ``SET``).
_DROPPED = "\x00"


def _strip_noise(sql: str) -> str:
    """Blank out string literals and comments so neither identifier extraction
    nor category detection inspects quoted or commented text.

    Boundaries come from the CUBRID-aware scanner the SQL checks use
    (:func:`cubrid_mcp_server.safety.lex_sql`): ``--`` and ``//`` line comments,
    non-nesting block comments, quotes, and unterminated quotes or comments that
    run to the end of the input. The input is scanned both with and without
    backslash escapes (the server parameter ``no_backslash_escapes`` decides
    which applies), and text that is a literal or a comment under either reading
    is blanked, so a ``FROM``/``JOIN`` inside a literal or comment such as
    ``'JOIN secret'`` or ``-- JOIN secret`` can never echo an identifier, and a
    leading comment cannot hide or replace the category.
    """
    return _fill_noise(sql, quoted_fill=" ")


def _fill_noise(sql: str, *, quoted_fill: str) -> str:
    """Blank what :func:`_strip_noise` blanks, choosing the fill for literals.

    A comment becomes spaces, since it separates words the way whitespace does. A
    literal or a quoted name that is not kept becomes ``quoted_fill``: spaces for
    :func:`_strip_noise`, :data:`_DROPPED` for identifier extraction. Text that is
    a literal under either reading gets ``quoted_fill`` even where the other
    reading sees a comment.
    """
    fill: list[str | None] = [None] * len(sql)
    for backslash_escapes in (False, True):
        start = 0
        for kind, text in lex_sql(sql, backslash_escapes=backslash_escapes):
            end = start + len(text)
            if kind == "comment":
                fill[start:end] = [f or " " for f in fill[start:end]]
            elif kind != "code" and not _STRICT_QUOTED_IDENTIFIER.fullmatch(text):
                fill[start:end] = [quoted_fill] * len(text)
            start = end
    return "".join(ch if f is None else f for ch, f in zip(sql, fill))


def _category(sql: str | None) -> str | None:
    """Return the leading SQL keyword (uppercased) or ``None``.

    Comments and string literals are stripped first (:func:`_strip_noise`), so
    ``-- note\nSELECT ...`` is ``SELECT`` and ``/* SELECT */ DELETE ...`` is
    ``DELETE``. Only the first alphabetic run is inspected, so no literal or
    identifier can be echoed through this field.
    """
    if not sql:
        return None
    match = _LEADING_WORD.match(_strip_noise(sql).lstrip())
    return match.group(0).upper() if match else None


def _identifiers(sql: str | None) -> list[str]:
    """Extract table identifiers via a strict regex: the names after ``FROM`` and
    ``JOIN``, after the ``INTO`` of ``INSERT``, ``REPLACE`` and ``MERGE``, and
    after an ``UPDATE`` that starts the statement or follows its ``WITH`` clause,
    with the other tables in ``UPDATE a, b SET ...`` (the ``STATISTICS`` of ``UPDATE
    STATISTICS ON`` is not a table, and neither is the ``v`` of ``SELECT t.insert
    INTO v``, which reads a column into a variable).

    Anything not matching :data:`_IDENTIFIER` is ignored, so values, quoted
    string literals, and expressions are never surfaced. After ``INTO`` and
    ``UPDATE`` a double-quoted name is ignored too: it is a string literal when
    the server runs with ``ansi_quotes=no``, and a rejected statement is recorded
    as well. After ``FROM`` and ``JOIN`` one is kept only if :data:`_FROM_OR_JOIN`
    finds it too. A quoted name that is not kept is dropped together with its place, so
    the word after it is not read as the table, and a name that goes on past what
    the regex accepts (``orders#archive``, ``app.[orders]``) is dropped whole
    rather than cut short. Order-preserving and de-duplicated.
    """
    if not sql:
        return []
    seen: dict[str, None] = {}
    text = _fill_noise(sql, quoted_fill=_DROPPED)
    if not _WITH.match(text):
        # Only a WITH clause can put a parenthesis right before the UPDATE of a statement. In
        # SELECT (n) update FROM orders, which CUBRID rejects, update is meant as an alias.
        text = text.replace(")", _DROPPED)
    # Give each table in UPDATE a, b SET ... an UPDATE of its own. The parenthesis stands
    # for the end of a WITH clause, where _TABLE_REF takes an UPDATE too.
    text = _UPDATE_START.sub(lambda start: start[0].replace(",", ")UPDATE "), text)
    # The second search lexes the SQL again, so it runs only if there is a quoted name.
    plain = set(_FROM_OR_JOIN.findall(_strip_noise(sql))) if '"' in text else set()
    for target, raw in _TABLE_REF.findall(text):
        if not raw:
            # A word that belongs to a column name (t.insert), so no table follows it, or a
            # name that is not recorded.
            continue
        if '"' in raw and (target or raw not in plain):
            # A string literal with ansi_quotes=no, even where a table name belongs.
            continue
        name = raw.replace('"', "")
        if name not in seen:
            seen[name] = None
    return list(seen)


if TYPE_CHECKING:
    _BaseStreamHandler = logging.StreamHandler[TextIO]
else:
    _BaseStreamHandler = logging.StreamHandler


class _AuditHandler(_BaseStreamHandler):
    """Marker ``StreamHandler`` subclass so we can find and replace our own
    audit handler on the shared named logger (deduplication across repeated
    ``AuditLogger`` construction in tests / re-init) without touching handlers
    installed by anyone else.
    """


@dataclass
class _Outcome:
    """Mutable sink for values a caller learns *during* an audited call."""

    row_count: int | None = None
    truncated: bool | None = None
    #: Set by a caller that rejects the statement before running it for being too
    #: long, so a failure record keeps only its length instead of lexing the SQL.
    skip_sql_analysis: bool = False


class AuditLogger:
    """Emit opt-in, redaction-safe audit records to stderr.

    When ``enabled`` is ``False`` every method is a cheap no-op, so the tools
    can call it unconditionally. Every record carries ``connection``, the name
    of the connection this logger belongs to.
    """

    def __init__(
        self,
        enabled: bool,
        *,
        connection: str = DEFAULT_CONNECTION,
        stream: TextIO | None = None,
    ) -> None:
        self.enabled = enabled
        self.connection = connection
        self._logger = logging.getLogger(_AUDIT_LOGGER_NAME)
        if not enabled:
            return
        self._logger.setLevel(logging.INFO)
        # Never propagate to the root logger, which an embedder may have
        # pointed at stdout — audit output must stay on stderr.
        self._logger.propagate = False
        # This is a dedicated, non-propagating logger, so any pre-existing
        # handler (e.g. one an embedder pointed at stdout) must be removed —
        # not just our own marker handler — before installing the stderr one.
        # This also dedups repeated construction (tests, re-init).
        for handler in list(self._logger.handlers):
            self._logger.removeHandler(handler)
        emit = _AuditHandler(stream if stream is not None else sys.stderr)
        emit.setFormatter(logging.Formatter("%(message)s"))
        self._logger.addHandler(emit)

    def record(
        self,
        *,
        tool: str,
        status: str,
        sql: str | None = None,
        row_count: int | None = None,
        truncated: bool | None = None,
        duration_ms: int | None = None,
        error_type: str | None = None,
        analyze_sql: bool = True,
    ) -> None:
        """Emit a single JSON audit record (no-op when disabled).

        ``analyze_sql=False`` leaves ``category`` empty and ``identifiers`` empty and
        records only the numeric ``sql_length``, so a statement rejected for being
        oversized is never scanned.
        """
        if not self.enabled:
            return
        payload: dict[str, Any] = {
            "event": "statement",
            "connection": self.connection,
            "tool": tool,
            "status": status,
            "category": _category(sql) if analyze_sql else None,
            "identifiers": _identifiers(sql) if analyze_sql else [],
            "sql_length": len(sql) if sql is not None else None,
            "row_count": row_count,
            "truncated": truncated,
            "duration_ms": duration_ms,
            "error_type": error_type,
        }
        self._logger.info(json.dumps(payload, separators=(",", ":"), sort_keys=True))

    @contextmanager
    def track(self, tool: str, sql: str | None = None) -> Iterator[_Outcome]:
        """Time an audited call, emitting a record on success and on failure.

        Yields a mutable :class:`_Outcome` the caller may populate with
        ``row_count``/``truncated``. Exceptions are audited (with a sanitized
        error type) and then re-raised unchanged.
        """
        outcome = _Outcome()
        start = time.perf_counter()
        try:
            yield outcome
        except BaseException as exc:
            self.record(
                tool=tool,
                status="error",
                sql=sql,
                duration_ms=int((time.perf_counter() - start) * 1000),
                error_type=sanitize_error(exc),
                analyze_sql=not outcome.skip_sql_analysis,
            )
            raise
        else:
            self.record(
                tool=tool,
                status="ok",
                sql=sql,
                row_count=outcome.row_count,
                truncated=outcome.truncated,
                duration_ms=int((time.perf_counter() - start) * 1000),
            )
