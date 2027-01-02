# Issue guide

> Moved from the root [AGENTS.md](../../AGENTS.md) to keep that file short. Scope: writing, filing, triaging and labeling an issue.
> The root file still applies. Where a rule below says "this file", it means AGENTS.md and its guides.

## Issue, PR, and commit writing (cubrid-mcp-server)

Issue titles use **type only** (such as `feat: ...`, `bug: ...`), with no required module scope. Explain a clear human-readable problem or goal and verifiable acceptance criteria; separate verified observations from assumptions and omit personal comments/internal IDs. Triage evaluates validity, duplication, scope, priority and size; PRs/commits follow local Conventional Commits and existing PR validation gates. Follow [CONTRIBUTING.md](../../CONTRIBUTING.md) and the local issue forms.

## Issue specification and ownership

Issues and implementation acceptance are repository-local: file work in the
repository whose code, workflow, or documentation must change. Each repository
owns its scope, priority, assignee, validation, release decision and closure.
Every issue must be understandable without opening another repository's issue.
When several repositories need changes, create a separate, self-contained issue
and PR in each repository. Never use an issue here as an organization-wide
tracker, a shared implementation contract or an approval gate for other projects.
Link another repository's issue only when its concrete technical behavior is
essential evidence for local reproduction or verification; do not cross-link
implementation issues by default or inherit another repository's acceptance
criteria, ownership or closure requirements.

Before publishing or editing an issue, inspect its title and full body:
- Describe this repository's problem, evidence, affected files and actual Make
  targets, expected behavior and checkable completion criteria.
- Exclude contest/judging, assessment, submission, presentation rehearsal,
  evaluation-tag/SHA freezes and event-timed implementation gates. Commit or
  release identifiers belong only where needed to reproduce technical behavior.
- Do not invent `make spec-*` targets, assume a sibling project's commands apply
  here or prescribe a universal command/report format without checking this
  repository's Makefile and CI.
- Search for duplicate issues and conflicting target semantics before posting;
  reread the saved title/body and correct misplaced scope or references.
Never use issue auto-closing keywords with another repository's issue; its
maintainer controls closure. The existing required PR title check rejects
direct foreign-repository closing references in the PR body, the PR title and
commit messages while allowing Refs links. `main` is squash-merged with the PR
title and the commit messages; an edit to the squash message at merge time is
not checked, so do not add foreign closing keywords there.

An issue body is the current work specification, not a session transcript. Before
implementing a non-trivial issue, ensure it states the problem and impact, evidence
with a revision/environment, reproduction steps or the investigation question,
expected behavior, scope/non-goals, relevant files, verifiable completion criteria,
validation method and real dependencies. Say "not verified" when evidence is missing;
never invent a reproduction, result, release availability or test command. Small
docs tasks need only the applicable fields.

- Put dated progress, pause/resume notes and review outcomes in comments. Keep
  historical evidence in the body with its original revision/date and evidence limits.
- For maintainer-operated autonomous agents and internally assigned work, set the actual implementer in GitHub Assignees before implementation. A comment is not a substitute for agent assignment; newcomer-reserved issues are excluded from autonomous work without exception.
- Human-led outside contributors (including AI-assisted human work) may start an unclaimed issue or submit a PR without maintainer preapproval or self-assignment rights. Check Assignees, comments and open PRs, and coordinate before overlapping someone else's claimed work; comments are encouraged but optional.
- Maintainers manage assignments, labels and handoffs while preserving existing contributor evidence and open PRs.
- Reconcile stale dependencies and checklists before closing. A merged child or
  upstream PR is not proof of integrated acceptance or of a released dependency.
- This server has SQL-safety, write-mode, audit and MCP protocol invariants: stdout
  is reserved for the MCP protocol (logs go to stderr), read-only is the default with
  opt-in write safety, audit output stays redacted, timeout/cancellation and
  connection cleanup are preserved, and releases follow the guarded flow. Changes
  must not weaken them.

## Issue difficulty (separate from size)

Alongside the existing priority and size review, maintainers and authorized
triagers apply **one difficulty label only when the evidence supports it**:

- `difficulty: beginner`: basic repository skills and clear, bounded checks.
- `difficulty: intermediate`: project-specific implementation or focused
  integration and failure-case validation.
- `difficulty: advanced`: specialist protocol, concurrency, data integrity,
  security, compatibility or architecture knowledge and correctness risk.

Consult the affected current default-branch source, issue evidence, acceptance
criteria, dependencies and overlapping PRs; do not infer difficulty from size,
priority, the title or keywords. If evidence is insufficient, leave difficulty
unset and record why. Re-fetch the saved labels and verify the difficulty or
the recorded reason it remains unset; remove the intake label only after
overall triage is complete. Do not change unrelated labels, priority, size,
ownership or triage status solely to classify difficulty.

Autonomous agents must never relabel existing newcomer-reserved issues; only
human maintainers may classify them without changing the reservation. Difficulty
does not authorize implementation, workflow execution, merging or release.
See the [shared difficulty rubric](https://github.com/cubrid-lab/.github/blob/main/docs/ISSUE_DIFFICULTY.md)
for examples. Existing repository-specific review and validation rules remain
unchanged.

## Issue triage lifecycle

Every newly opened issue in this repository starts with `needs triage`.
The issue forms include it, and `issues: opened` automation adds it for
external submissions. Tools using `GITHUB_TOKEN` must supply it at creation,
as these issue events may not trigger an additional workflow.

1. **Validate:** verify evidence, read-only/write/security impact, duplicates,
   overlap with open PRs, issue type, owning repository, scope, acceptance
   criteria and real dependencies. Close invalid or duplicated work with a
   reason rather than assigning speculative severity.
2. **Compare:** inspect **all open issues here**, including paginated results,
   and compare impact, existing priorities, blocked prerequisites and work in
   progress. Record why any older issue needs reprioritization.
3. **Classify:** confirm one `priority: critical/high/medium/low` and one
   existing `size: XS/S/M/L/XL`. Split oversized work when it cannot be
   independently verified; keep contributor ownership and unrelated labels.
4. **Complete:** re-read the saved issue and its actual labels, scope and
   duplication decision. Remove `needs triage` only after checking
   type, priority, size and relative queue position. If still uncertain, leave
   the label. Do not auto-score severity or auto-remove it from a workflow.

Existing MCP safety, required CI, independent protected-path review and
release controls are unchanged. Issue triage is not a new PR gate.

## Issue Labeling (cubrid-lab org standard)

Maintainers and triagers own the canonical priority/size policy. When creating or
triaging an issue in **any cubrid-lab repository** (including authorized agents acting
for maintainers), assign exactly one `priority: <value>` label and exactly one
`size: <value>` label, alongside a type label (`bug`/`enhancement`/`documentation`/`chore`/`ci`/…) and an
`area:` label when applicable. These must be GitHub labels, not just text in the
issue title or body. Outside reporters only describe urgency and effort and do not
need label-write permission; all new issues first get `needs triage`
and receive final priority/size labels during maintainer review.

Issue titles use `type: description` without a module scope; see [CONTRIBUTING.md](../../CONTRIBUTING.md) and the local issue forms.

Use the following exact names, with **one space after the colon**:

- Priority: `priority: critical`, `priority: high`, `priority: medium`, `priority: low`.
- Size: `size: XS`, `size: S`, `size: M`, `size: L`, `size: XL`.

Do not introduce variants such as `priority:high`, `priority-high`, `P1`, or
`size:S`. Reuse the repository's canonical labels; if a required label is missing,
create it with the exact name above before filing the issue. This policy governs
new issue creation, not bulk renaming or relabeling existing issues unless
explicitly requested.

Priority reflects urgency and impact; size estimates implementation effort and
helps contributors pick appropriately scoped work.

| Label | Meaning | Rough guide |
|-------|---------|-------------|
| `size: XS` | Trivial change | < ~10 lines; single-file typo/config/one-liner |
| `size: S` | Small change | One file or one focused function; a single test or doc page |
| `size: M` | Medium change | A few files; a new test module, a bug fix with tests, a CI job |
| `size: L` | Large change | Cross-cutting change across many files; multi-artifact (e.g. demo GIF + video + docs) |
| `size: XL` | Very large | Consider splitting into smaller issues before starting |

Rules:

1. **Size reflects effort, not importance** — a one-line fix for a critical bug is still `size: XS`.
2. **Finalize exactly one `priority:` and one `size:` after triage.**
   Keep `needs triage` while the evidence, scope or classification
   remains undecided, even if a provisional label already exists.
3. **`good first issue` should be `size: XS` or `size: S`.** If a good-first-issue grows
   past `size: S`, re-scope it or drop the `good first issue` label.
4. **`size: XL` is a signal to split**, not a green light to start a sprawling change.

### Good first issue lifecycle

- **Human-led community contributors (including people directing and reviewing AI-assisted work)** may start an unassigned `good first issue` and submit a PR without prior maintainer authorization, GitHub Assignee permission, or internal agent tooling.
- First check current Assignees, comments, and open PRs. An interest comment is welcome but optional: it is not an approval requirement or exclusive ownership. Coordinate before overlapping or taking over claimed work.
- **Autonomous coding agents:** `good first issue` and any newcomer-reserved task are exclusively for human-led contributors, including people who direct AI assistance. Autonomous agents (external or maintainer-operated) must never claim, comment on, edit, assign, relabel, close, implement, submit PRs for, or otherwise take over or bypass existing newcomer-reserved issues. There are no exceptions, even with specific maintainer authorization. Human maintainers manage any newcomer issue lifecycle; agents may discover and report new opportunities without taking ownership or touching existing newcomer-reserved issues.
- Maintainers manage Assignees and labels; ordinary CI/review/merge requirements continue for every contribution.
- Unclaimed: retain `good first issue`.
- A PR is opened: maintainers remove `good first issue` and add `status: in progress`, coordinating ownership.
- A PR is merged: close the issue.
- A PR closes unmerged: check that no other open PR still owns the task before restoring `good first issue` and removing `status: in progress`.
- Keep at least three genuinely unclaimed XS/S newcomer issues with a small blast radius and a reference pattern.
- A non-newcomer release-blocker handoff to an autonomous agent requires a recorded maintainer decision after checking Assignees, comments and open PRs.
