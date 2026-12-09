#!/usr/bin/env python3
"""Check editorial quality of one release candidate without publishing anything.

Older published versions remain untouched: release history requires its own
version-scoped review and safeguarded body-only synchronization.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HEAD = re.compile(r"^## \[([^\]]+)\][^\n]*$", re.MULTILINE)
SECTION = re.compile(r"^### (.+)$", re.MULTILINE)
BULLET = re.compile(r"^[-*] ", re.MULTILINE)
RAW = re.compile(r"^\* |^- \*\*(?:feat|fix|docs|ci|test|chore):", re.I)
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD|PLACEHOLDER)\b", re.I)
# 0.8.0 and older were published before this editorial gate. Their read-only
# audit and any body-only corrections are handled separately.
CUTOFF = (0, 8, 0)
MAX_INTRO_CHARS = 300
MAX_ENTRY_CHARS = 350
MAX_BODY_CHARS = 6000
LINK = re.compile(r"\[([^\]\n]+)\]\([^\s)]+\)")
PR_LINK = re.compile(
    r"\[#(\d+)\]\(https://github\.com/cubrid-lab/cubrid-mcp-server/pull/\1\)"
)
BYLINE = re.compile(r"\bby (?:@[A-Za-z0-9-]+|Dependabot\b)")
DETACHED_CREDITS = re.compile(
    r"^[ \t]*(?:\*\*)?(?:Contributors|First merged contributions|New contributors)"
    r"(?:\*\*)?[ \t]*:|^[ \t]*#{1,6}[ \t]+"
    r"(?:Contributors|First merged contributions|New contributors)[ \t]*:?[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)


def visible_length(value: str) -> int:
    """Count text rather than the destinations of Markdown evidence links."""
    return len(" ".join(LINK.sub(r"\1", value).split()))


def release_section(changelog: str, version: str) -> str:
    """Extract only the exact requested version and reject missing versions."""
    matches = list(HEAD.finditer(changelog))
    for i, match in enumerate(matches):
        if match.group(1) == version:
            end = matches[i + 1].start() if i + 1 < len(matches) else len(changelog)
            return changelog[match.end() : end]
    raise ValueError(f"release [{version}] not found in CHANGELOG")


def violations(body: str) -> list[str]:
    """Return objective problems; a maintainer must also verify facts and credits."""
    errors: list[str] = []
    headings = list(SECTION.finditer(body))
    if not headings:
        return ["missing categorized ### changes"]
    intro = " ".join(body[: headings[0].start()].split())
    if not intro:
        errors.append("missing introductory user-impact summary")
    elif visible_length(intro) > MAX_INTRO_CHARS:
        errors.append(f"introductory summary exceeds {MAX_INTRO_CHARS} visible characters")
    if visible_length(body) > MAX_BODY_CHARS:
        errors.append(f"release body exceeds {MAX_BODY_CHARS} visible characters")
    if DETACHED_CREDITS.search(body):
        errors.append("use inline contributor bylines instead of detached contributor lists")
    seen: set[str] = set()
    count = 0
    for index, match in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
        title = match.group(1)
        chunk = body[match.end() : end]
        starts = list(BULLET.finditer(chunk))
        entries = [
            chunk[start.start() : starts[i + 1].start() if i + 1 < len(starts) else len(chunk)].strip()
            for i, start in enumerate(starts)
        ]
        if not entries:
            errors.append(f"empty section {title}")
        for line in entries:
            count += 1
            if visible_length(line) > MAX_ENTRY_CHARS:
                errors.append(f"entry in {title} exceeds {MAX_ENTRY_CHARS} visible characters")
            if title != "Upgrade notes":
                if not PR_LINK.search(line):
                    errors.append(f"entry in {title} needs a linked local PR")
                if not BYLINE.search(line):
                    errors.append(f"entry in {title} needs an inline contributor byline")
            if RAW.match(line):
                errors.append(
                    f"uncurated generated bullet in {title}; summarize outcome and cite evidence"
                )
            key = re.sub(r"\s+", " ", line.casefold())
            if key in seen:
                errors.append(f"duplicate bullet in {title}")
            seen.add(key)
    if not count:
        errors.append("no change entries")
    if PLACEHOLDER.search(body):
        errors.append("unresolved placeholder in release notes")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--version", required=True, help="exact X.Y.Z candidate")
    parser.add_argument("--changelog", default="CHANGELOG.md")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
        parser.error("--version must be X.Y.Z")
    version = tuple(int(v) for v in args.version.split("."))
    if version <= CUTOFF:
        print(f"Historical v{args.version}: editorial gate not retroactive")
        return 0
    try:
        section = release_section(Path(args.changelog).read_text(encoding="utf-8"), args.version)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    errors = violations(section)
    for message in errors:
        print(f"ERROR: v{args.version}: {message}", file=sys.stderr)
    if errors:
        return 1
    print(f"OK: reviewed editorial structure for v{args.version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
