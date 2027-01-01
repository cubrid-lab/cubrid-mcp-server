# Release guide

> Moved from the root [AGENTS.md](../../AGENTS.md) to keep that file short. Scope: release pull requests, versions, tags, GitHub Releases and release notes.
> The root file still applies. Where a rule below says "this file", it means AGENTS.md and its guides.

## Release Process

Version is single-sourced from `cubrid_mcp_server/__init__.py` → `__version__ = "x.y.z"`
(`pyproject.toml` reads it dynamically; `.mcpb/server.json` mirrors it for the MCP Registry).
Merging a reviewed release PR is the only normal way to release: `release-please.yml`
opens it (curated + Conventional Commit dated CHANGELOG section + `__version__` and
`.mcpb/server.json` bump, checked by `make release-draft-check VERSION=x.y.z`), and after the
squash-merge `publish.yml` detects the version change and runs consistency → full matrix →
build → candidate verification (the cookbook smoke test in candidate mode on the built
wheel; `publish-production` needs it) → tag/Release/PyPI → cookbook verification (the cookbook smoke
test called as a pinned reusable workflow, no token) → summary on its own.
Freeze a release candidate with `autorelease: review` before branch-only note edits; wait for in-flight preparation to finish. Freeze only when the maintainer starts reviewing that candidate for release, not days ahead: a frozen candidate is not regenerated, so every later merge to `main` leaves it out of date (the `main` ruleset requires a PR to be up to date before it merges), and removing the label lets regeneration discard the branch-only edits. Between releases, leave the candidate unfrozen and merge ordinary PRs normally; once the review starts, hold ordinary merges until the release PR merges or the review is dropped. Agents may regenerate, freeze, curate and validate a candidate, but never merge a release PR: merging publishes to PyPI, which is the maintainer's decision. Unfrozen notes come from main Unreleased. GITHUB_TOKEN updates require maintainer-triggered CI at the final head; before merging a release PR, complete the release review checklist in `RELEASING.md` (candidate head, per-check CI state, impact, release purpose). Pending labels are reconciled only after successful publication and cookbook verification.
Ordinary PRs never change `__version__` or date a
CHANGELOG section. Never push tags or publish by hand; the only manual entry point is the
narrow recovery dispatch of `publish.yml`. Procedure, failure matrix and recovery:
[`RELEASING.md`](../../RELEASING.md).

## GitHub Release Policy

These rules add to the release procedure above; the procedures and gates in
`RELEASING.md` stay authoritative.

### Titles

- A Release title equals its tag exactly. Stable tags and titles are `vMAJOR.MINOR.PATCH`.
- No package name, feature, date or suffix in a title (not `cubrid-mcp-server 1.2.3`,
  `v1.2.3 — Foo`, `v1.2.3 (corrected)` or `Release v1.2.3`). Drafts follow the same rule.
- Never move, delete or recreate a tag to fix a title. Never delete and recreate a
  published Release.
- Metadata edits keep the notes, assets, published state and prerelease state. When
  editing a draft through the API, always resend `tag_name`: a PATCH without it resets
  the draft's tag to `untagged-…`. `gh release edit` resends `tag_name` automatically;
  raw `gh api` PATCHes must include it.
- Automation enforces these rules: `publish.yml` creates Releases with
  `--title "$TAG"` and, on resume or recovery, fails closed through
  `scripts/check_release_title.py` when an existing Release has another title. It never
  renames one. Agents verify these rules whenever they touch release automation.

### Stale drafts

- Inspect drafts before preparing a release. Never assume a draft is pending.
- Classify each draft against its tag and the PyPI history:
  - Already shipped (tag and PyPI version both exist): publish it with
    `make_latest=false`, or remove it, only after maintainer approval.
  - Never shipped: never publish it. Delete it only after maintainer approval.
- Never delete drafts automatically. Preserve their notes and assets.

### Release notes

- `CHANGELOG.md` is the single source of truth. The Release body is the extracted
  CHANGELOG section plus one `**Full Changelog**` compare link
  (`scripts/extract_release_notes.py`).
- Allowed `###` sections, in this order, only when they have content: Upgrade notes,
  Added, Changed, Deprecated, Removed, Fixed, Security, Performance, Documentation, CI,
  Tests. `scripts/lint_changelog.py` enforces this for `[Unreleased]` and for releases
  after 0.4.0.
- Use `Documentation`, not `Docs`. Put release automation and tooling entries under
  `CI` or `Changed`.
- Keep release notes user-facing: a one- or two-sentence introduction, concise
  outcome-first bullets, and grouped internal maintenance where appropriate. Keep
  implementation detail and test matrices in linked PRs. Preserve relevant security,
  upgrade and compatibility caveats, PR references, verified contributor bylines and
  first-contribution markers. Never drop a credit to meet a length budget.
- Every change entry links its local merged PR(s) and credits verified authors inline
  using `by @handle` or `by Dependabot` for bot-only changes. Mark the verified first
  merged contribution on its own entry with `(first contribution 🎉)`. Do not use
  detached contributor lists or bare PR numbers in place of clickable evidence links.
  Upgrade notes may be explanatory without a separate byline; verify actual first
  contributions and complete coverage of relevant changes against the tag range.
- The candidate editorial gate limits the introduction to 300, each complete entry
  (including continuation lines) to 350, and the body to 6,000 visible characters,
  excluding Markdown link destinations. Curate the candidate before merging; do not
  truncate automatically or bypass the release check.
- Never bulk-rewrite historical notes or regenerate them from current `main`. A
  selective fix needs a dry-run diff and maintainer approval. Never invent PR or commit
  references. Note formatting never changes tags, dates, artifacts or publish state.
