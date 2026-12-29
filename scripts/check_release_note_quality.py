#!/usr/bin/env python3
"""Check editorial quality of one release candidate without publishing anything.

Older published versions remain untouched: release history requires its own
version-scoped review and safeguarded body-only synchronization.

With ``--version-changed-since REV`` (CI), the candidate is the version that the
working tree sets in ``__version__`` when it differs from REV; without a version
change there is no candidate and nothing to check.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from extract_release_notes import COMPARE_LINK, full_changelog_link  # noqa: E402
from release_detect import parse_version, read_at, resolve_commit  # noqa: E402

VERSION_FILE = "cubrid_mcp_server/__init__.py"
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
PR_LINK = re.compile(r"\[#(\d+)\]\(https://github\.com/cubrid-lab/cubrid-mcp-server/pull/\1\)")
BYLINE = re.compile(r"\bby (?:@[A-Za-z0-9-]+|Dependabot\b)")
# The PR links right before a byline name the change itself. A link elsewhere in
# the entry, such as "follow-up to #N", is only a reference: a full stop or a
# semicolon ends the credit group.
CREDITED_PRS = re.compile(
    rf"((?:{LINK.pattern}(?:[\s(),&]|\band\b)*)+)(?:[.;]\s*)?{BYLINE.pattern}"
)
# A credit list on its own line, as "Contributors:", "**Contributors:**",
# "**Contributors**" or a heading. Prose that starts with the word is accepted.
CREDIT_LABEL = r"(?:Contributors|First merged contributions|New contributors)"
DETACHED_CREDITS = re.compile(
    rf"^[ \t]*(?:{CREDIT_LABEL}[ \t]*:"
    rf"|\*\*{CREDIT_LABEL}[ \t]*:?\*\*"
    rf"|#{{1,6}}[ \t]+{CREDIT_LABEL}[ \t]*:?[ \t]*$)",
    re.IGNORECASE | re.MULTILINE,
)
# Unindented text after a blank line (a footer or a paragraph) ends an entry;
# indented continuation lines stay part of it.
ENTRY_END = re.compile(r"\n[ \t]*\n(?=\S)")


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


def published_footer(changelog: str, version: str) -> str:
    """The compare link that extract_release_notes.py adds to the published body, if any."""
    section = release_section(changelog, version)
    if COMPARE_LINK.search(section):
        return ""
    history = changelog[changelog.index(section) + len(section) :]
    return full_changelog_link(f"v{version}", history) or ""


def section_entries(chunk: str) -> list[str]:
    """Split one ### section into complete entries, without standalone text after them."""
    starts = [match.start() for match in BULLET.finditer(chunk)]
    spans = zip(starts, [*starts[1:], len(chunk)], strict=True)
    return [ENTRY_END.split(chunk[start:end], maxsplit=1)[0].strip() for start, end in spans]


def credited_prs(entry: str) -> set[str]:
    """Numbers of the PRs that an entry describes and credits, not those it only mentions."""
    return {number for run in CREDITED_PRS.finditer(entry) for number in PR_LINK.findall(run[1])}


def violations(body: str, footer: str = "") -> list[str]:
    """Return objective problems; a maintainer must also verify facts and credits.

    ``footer`` is text added when the notes are published; it counts toward the body limit only.
    """
    errors: list[str] = []
    headings = list(SECTION.finditer(body))
    if not headings:
        return ["missing categorized ### changes"]
    intro = " ".join(body[: headings[0].start()].split())
    if not intro:
        errors.append("missing introductory user-impact summary")
    elif visible_length(intro) > MAX_INTRO_CHARS:
        errors.append(f"introductory summary exceeds {MAX_INTRO_CHARS} visible characters")
    if visible_length(f"{body}\n{footer}") > MAX_BODY_CHARS:
        errors.append(f"release body exceeds {MAX_BODY_CHARS} visible characters")
    if DETACHED_CREDITS.search(body):
        errors.append("use inline contributor bylines instead of detached contributor lists")
    seen: set[str] = set()
    count = 0
    for index, match in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
        title = match.group(1)
        chunk = body[match.end() : end]
        entries = section_entries(chunk)
        credited: set[str] = set()
        if not entries:
            errors.append(f"empty section {title}")
        for line in entries:
            count += 1
            if visible_length(line) > MAX_ENTRY_CHARS:
                errors.append(f"entry in {title} exceeds {MAX_ENTRY_CHARS} visible characters")
            if not PR_LINK.search(line):
                errors.append(f"entry in {title} needs a linked local PR")
            if title != "Upgrade notes" and not BYLINE.search(line):
                errors.append(f"entry in {title} needs an inline contributor byline")
            if RAW.match(line):
                errors.append(
                    f"uncurated generated bullet in {title}; summarize outcome and cite evidence"
                )
            # One PR may need several separate steps under Upgrade notes.
            prs = credited_prs(line) if title != "Upgrade notes" else set()
            for number in sorted(prs & credited, key=int):
                errors.append(f"two entries in {title} describe #{number}; merge them into one")
            credited |= prs
            key = re.sub(r"\s+", " ", line.casefold())
            if key in seen:
                errors.append(f"duplicate bullet in {title}")
            seen.add(key)
    if not count:
        errors.append("no change entries")
    if PLACEHOLDER.search(body):
        errors.append("unresolved placeholder in release notes")
    return errors


def changed_version(rev: str) -> str:
    """Return the working tree's version if it differs from REV's, else ""."""
    if not resolve_commit(rev):
        raise ValueError(f"{rev} is not a commit in this clone")
    current = parse_version(Path(VERSION_FILE).read_text(encoding="utf-8"))
    previous = parse_version(read_at(rev, VERSION_FILE))
    if not current or not previous:
        raise ValueError(f"no __version__ in {VERSION_FILE}, here or at {rev}")
    return "" if current == previous else current


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    candidate = parser.add_mutually_exclusive_group(required=True)
    candidate.add_argument("--version", help="exact X.Y.Z candidate")
    candidate.add_argument(
        "--version-changed-since",
        metavar="REV",
        help="check the version in __version__, only if it differs from the one at REV",
    )
    parser.add_argument("--changelog", default="CHANGELOG.md")
    args = parser.parse_args(argv)
    if args.version is None:
        try:
            args.version = changed_version(args.version_changed_since)
        except (OSError, ValueError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        if not args.version:
            print(f"No release candidate: __version__ is as at {args.version_changed_since}")
            return 0
    if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
        parser.error("--version must be X.Y.Z")
    version = tuple(int(v) for v in args.version.split("."))
    if version <= CUTOFF:
        print(f"Historical v{args.version}: editorial gate not retroactive")
        return 0
    try:
        changelog = Path(args.changelog).read_text(encoding="utf-8")
        section = release_section(changelog, args.version)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    errors = violations(section, published_footer(changelog, args.version))
    for message in errors:
        print(f"ERROR: v{args.version}: {message}", file=sys.stderr)
    if errors:
        return 1
    print(f"OK: reviewed editorial structure for v{args.version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
