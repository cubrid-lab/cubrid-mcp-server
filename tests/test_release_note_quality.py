"""Candidate release-note editorial gate regression tests (no DB or GitHub calls)."""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_release_note_quality",
    ROOT / "scripts" / "check_release_note_quality.py",
)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

GOOD = """
This patch fixes authentication diagnostics without changing the existing database read-only default.

### Fixed

- **Authentication** — Invalid credentials now produce a clear diagnostic ([#10](https://github.com/cubrid-lab/cubrid-mcp-server/pull/10)) by @maintainer.

### Documentation

- **Setup** — Clarified broker configuration ([#11](https://github.com/cubrid-lab/cubrid-mcp-server/pull/11)) by @maintainer.
"""


EVIDENCE = "[#10](https://github.com/cubrid-lab/cubrid-mcp-server/pull/10) by @maintainer."
FOOTER = (
    "**Full Changelog**: https://github.com/cubrid-lab/cubrid-mcp-server/compare/v0.8.1...v0.8.2"
)


def test_accepts_small_curated_patch() -> None:
    assert MODULE.violations(GOOD) == []


def test_rejects_missing_intro() -> None:
    assert any("summary" in e for e in MODULE.violations(GOOD[GOOD.index("### Fixed") :]))


def test_rejects_generated_raw_bullet() -> None:
    bad = GOOD.replace("- **Authentication** —", "* fix: authentication")
    assert any("uncurated" in e for e in MODULE.violations(bad))


def test_rejects_exact_duplicate() -> None:
    entry = "- **Authentication** — Invalid credentials now produce a clear diagnostic ([#10](https://github.com/cubrid-lab/cubrid-mcp-server/pull/10)) by @maintainer."
    assert any(
        "duplicate" in e for e in MODULE.violations(GOOD.replace(entry, entry + "\n" + entry))
    )


def test_rejects_missing_candidate_version() -> None:
    sample = "## [0.8.1] - 2026-11-17\n" + GOOD + "\n## [0.8.0] - 2026-11-05\nOld"
    assert "release [0.8.2]" in str(_missing(sample))


def _missing(sample: str) -> Exception:
    try:
        MODULE.release_section(sample, "0.8.2")
    except ValueError as exc:
        return exc
    raise AssertionError("missing release section was accepted")


def test_version_scoped_extraction() -> None:
    sample = "## [0.8.1] - 2026-11-17\n" + GOOD + "\n## [0.8.0] - 2026-11-05\nOld"
    assert MODULE.release_section(sample, "0.8.1").strip() == GOOD.strip()


def test_rejects_long_intro() -> None:
    bad = "A" * 301 + "\n" + GOOD[GOOD.index("### Fixed") :]
    assert any("summary exceeds" in e for e in MODULE.violations(bad))


def test_rejects_long_entry_including_continuation() -> None:
    bad = GOOD.replace("### Documentation", "  " + "x" * 351 + "\n\n### Documentation")
    assert any("entry in Fixed exceeds" in e for e in MODULE.violations(bad))


def test_rejects_long_total_even_with_short_entries() -> None:
    entries = "\n".join(f"- Change {i}: " + "x" * 200 + " " + EVIDENCE for i in range(35))
    bad = "Short summary.\n\n### Fixed\n\n" + entries
    errors = MODULE.violations(bad)
    assert any("release body exceeds" in e for e in errors)
    assert not any("entry in" in e for e in errors)


def test_long_link_destinations_do_not_consume_prose_budget() -> None:
    body = GOOD.replace("([#10]", "([#10](https://example.com/" + "x" * 500 + ") [#10]", 1)
    assert MODULE.violations(body) == []


def test_rejects_detached_contributor_list() -> None:
    bad = GOOD + "\n**First merged contributions:** @someone (#10).\n"
    assert any("detached contributor" in e for e in MODULE.violations(bad))


def test_rejects_unlinked_pr_and_missing_byline() -> None:
    bad = GOOD.replace(
        "[#10](https://github.com/cubrid-lab/cubrid-mcp-server/pull/10)", "#10"
    ).replace(" by @maintainer", "")
    errors = MODULE.violations(bad)
    assert any("linked local PR" in e for e in errors)
    assert any("inline contributor byline" in e for e in errors)


def test_accepts_inline_first_contribution_marker() -> None:
    assert (
        MODULE.violations(
            GOOD.replace("by @maintainer.", "by @maintainer (first contribution 🎉).", 1)
        )
        == []
    )


def test_accepts_contributors_in_intro() -> None:
    body = GOOD.replace("This patch fixes", "Contributors can now diagnose")
    assert MODULE.violations(body) == []


def test_rejects_detached_contributor_heading() -> None:
    bad = GOOD + "\n### Contributors\n\n- @someone\n"
    assert any("detached contributor" in e for e in MODULE.violations(bad))


def test_rejects_bold_credit_label_without_colon() -> None:
    bad = GOOD + "\n**Contributors**\n@alice, @bob\n"
    assert any("detached contributor" in e for e in MODULE.violations(bad))


def test_footer_counts_toward_the_body_limit() -> None:
    evidence = [EVIDENCE.replace("10", str(number)) for number in range(10, 100)]
    entries = "\n".join(f"- Change {i}: " + "x" * 200 + " " + evidence[i] for i in range(25))
    body = "Short summary.\n\n### Fixed\n\n" + entries
    pad = MODULE.MAX_BODY_CHARS - MODULE.visible_length(body)
    body = body.replace("Short summary.", "Short summary." + "x" * (pad % 200))
    body += "".join(
        f"\n- {chr(97 + i)}{'y' * (199 - 3 - len('#10 by @maintainer.'))} {evidence[25 + i]}"
        for i in range(pad // 200)
    )
    assert MODULE.visible_length(body) == MODULE.MAX_BODY_CHARS
    assert MODULE.violations(body) == []
    assert any("release body exceeds" in e for e in MODULE.violations(body, FOOTER))


def test_standalone_footer_is_not_part_of_the_last_entry() -> None:
    entry = "- " + "x" * 300 + " " + EVIDENCE
    body = f"Short summary.\n\n### Fixed\n\n{entry}\n\n{FOOTER}\n"
    assert MODULE.violations(body) == []
    duplicated = body.replace(entry, f"{entry}\n{entry}")
    assert any("duplicate bullet" in e for e in MODULE.violations(duplicated))


def test_indented_paragraph_after_a_blank_line_stays_in_the_entry() -> None:
    entry = "- Change " + EVIDENCE + "\n\n  " + "x" * 351
    body = f"Short summary.\n\n### Fixed\n\n{entry}\n"
    assert any("entry in Fixed exceeds" in e for e in MODULE.violations(body))


def test_upgrade_notes_need_a_pr_link_but_no_byline() -> None:
    link = EVIDENCE.replace(" by @maintainer.", "")
    body = (
        f"Short summary.\n\n### Upgrade notes\n\n- Do this {link}\n\n"
        + GOOD[GOOD.index("### Fixed") :]
    )
    assert MODULE.violations(body) == []
    errors = MODULE.violations(body.replace(f" {link}", "", 1))
    assert errors == ["entry in Upgrade notes needs a linked local PR"]


def test_published_footer_matches_the_extracted_notes() -> None:
    changelog = f"## [0.8.2] - 2026-12-25\n{GOOD}\n## [0.8.1] - 2026-12-07\n\nOld\n"
    assert MODULE.published_footer(changelog, "0.8.2") == FOOTER
    linked = changelog.replace("\n## [0.8.1]", f"\n{FOOTER}\n\n## [0.8.1]")
    assert MODULE.published_footer(linked, "0.8.2") == ""


# v0.8.0 announced the CLI flags twice under Added: once curated, once generated.
CLI_CURATED = f"- **CLI** — `--help` and `--version` print without a database {EVIDENCE}"
CLI_GENERATED = (
    "* **cli:** support --help and --version "
    "([#10](https://github.com/cubrid-lab/cubrid-mcp-server/issues/10))"
)
CLI_REWRITTEN = f"- Support the `--help` and `--version` options {EVIDENCE}"
TWICE = "two entries in Added describe #10; merge them into one"


def _added(*entries: str) -> str:
    return "Short summary.\n\n### Added\n\n" + "\n".join(entries) + "\n"


def test_rejects_a_generated_entry_left_beside_the_curated_one() -> None:
    assert MODULE.violations(_added(CLI_CURATED)) == []
    errors = MODULE.violations(_added(CLI_CURATED, CLI_GENERATED))
    assert any("uncurated generated bullet" in e for e in errors)


def test_rejects_one_change_described_twice_in_different_words() -> None:
    assert MODULE.violations(_added(CLI_CURATED, CLI_REWRITTEN)) == [TWICE]


def test_rejects_a_repeated_pr_in_an_entry_that_credits_several() -> None:
    link = "[#{0}](https://github.com/cubrid-lab/cubrid-mcp-server/pull/{0})"
    several = f"- Print usage ({link.format(9)}, {link.format(10)}) by @someone."
    assert MODULE.violations(_added(CLI_CURATED, several)) == [TWICE]


def test_a_mentioned_pr_is_not_a_second_description() -> None:
    link = EVIDENCE.split(" by ")[0]
    follow_up = f"- Follow-up to {link}: say so in the README {EVIDENCE.replace('10', '12')}"
    assert MODULE.violations(_added(CLI_CURATED, follow_up)) == []
    twelve = link.replace("10", "12")
    beside = f"- Fix eviction (follow-up to {link}). ({twelve}) by @someone."
    assert MODULE.violations(_added(CLI_CURATED, beside)) == []


def test_one_pr_may_appear_in_two_sections_and_in_several_upgrade_steps() -> None:
    steps = f"- Do this {EVIDENCE}\n- Then do that {EVIDENCE}"
    body = _added(CLI_CURATED).replace(
        "### Added",
        f"### Upgrade notes\n\n{steps}\n\n### Security\n\n- Redact it {EVIDENCE}\n\n### Added",
    )
    assert MODULE.violations(body) == []


def _commit(repo: Path, version: str, changelog: str) -> None:
    (repo / "cubrid_mcp_server").mkdir(exist_ok=True)
    (repo / MODULE.VERSION_FILE).write_text(f'__version__ = "{version}"\n', encoding="utf-8")
    (repo / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run([*git, "add", "-A"], cwd=repo, check=True)
    subprocess.run([*git, "commit", "-qm", version, "--no-gpg-sign"], cwd=repo, check=True)


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    monkeypatch.chdir(tmp_path)
    _commit(tmp_path, "0.8.1", "## [Unreleased]\n\n## [0.8.1] - 2026-12-07\n\nOld\n")
    return tmp_path


def _candidate(body: str) -> str:
    return f"## [Unreleased]\n\n## [0.8.2] - 2026-12-30\n{body}\n## [0.8.1] - 2026-12-07\n\nOld\n"


CHANGED = ["--version-changed-since", "HEAD^1"]


def test_an_ordinary_change_is_not_a_candidate(repo: Path) -> None:
    # Uncurated Unreleased text is fine as long as the version stays the same.
    _commit(repo, "0.8.1", "## [Unreleased]\n\n### Fixed\n\n* raw\n")
    assert MODULE.main(CHANGED) == 0


def test_a_version_change_needs_curated_notes(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _commit(repo, "0.8.2", _candidate(GOOD.replace("- **Setup** —", "* **setup:**")))
    assert MODULE.main(CHANGED) == 1
    assert "v0.8.2: uncurated generated bullet in Documentation" in capsys.readouterr().err


def test_a_version_change_without_a_changelog_section_fails(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _commit(repo, "0.8.2", "## [Unreleased]\n")
    assert MODULE.main(CHANGED) == 1
    assert "release [0.8.2] not found" in capsys.readouterr().err


def test_a_version_change_with_curated_notes_passes(repo: Path) -> None:
    _commit(repo, "0.8.2", _candidate(GOOD))
    assert MODULE.main(CHANGED) == 0


def test_an_unreadable_base_fails_instead_of_skipping_the_check(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # The only commit of a clone without history has no first parent.
    assert MODULE.main(CHANGED) == 1
    assert "HEAD^1 is not a commit" in capsys.readouterr().err
    (repo / MODULE.VERSION_FILE).write_text("", encoding="utf-8")
    assert MODULE.main(["--version-changed-since", "HEAD"]) == 1
    assert "no __version__" in capsys.readouterr().err
