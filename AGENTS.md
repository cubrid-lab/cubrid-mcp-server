# AGENTS.md

## Pull request preparation and writing

- Before starting, verify the repository's current default branch (`main`), the owning issue/assignee, and existing open or recently merged PRs. Keep one coherent, independently reviewable change; coordinate overlap instead of duplicating work or rewriting a contributor's branch.
- Open ready PRs against the current default branch. A maintainer-approved release/backport or other integration branch is an explicit, documented exception. If work depends on an unmerged PR, keep it local or draft, name the prerequisite, and rebuild/rebase on the updated target after it merges (including squash merges); check the actual diff and rerun applicable final-head checks before requesting review.
- Follow this repository's existing PR title convention. Describe the concrete behavior or outcome in plain English, not a vague update, internal task ID, unexplained acronym, or agent narration.
- Write a concise, self-contained body: problem and before/after behavior, why the approach is needed, focused changes and non-goals, related issue/acceptance criteria and dependencies, and user-facing compatibility/risk when relevant. Use a closing keyword only when the change actually completes its linked issue.
- Report commands actually run, observed results (including failures/skips), applicable versions and final-head CI links; identify unrun checks and remaining limitations. Distinguish offline/mock checks from real system evidence. Never invent test, review, or approval results, or mark pending work complete. Disclose material agent involvement and actual human verification without generated boilerplate.
- For feature proposals, claimed gaps or significant design changes, separate observed behavior from inference. Test the strongest plausible existing alternative or counterexample, using the actual supported environment for environment-dependent claims where feasible. Prefer the least new contract; stop implementation and correct the issue if its premise is disproved.
- For maintainer-directed changes that add a stable public contract, runtime dependency, or material compatibility/support commitment, record the user need, alternatives, continuing maintenance cost and an explicit local product decision before implementation. Triage or green CI is not product approval; research is not implementation authorization. This does not restrict human-led outside contributors from proposing changes under local contribution rules or add a blanket approval gate for ordinary fixes.
- For a bug fix, include the minimal reproduction and a durable regression check when feasible, or explain why not. Report the environment and classify product, upstream/server or environment limitations; do not hide failures through broad skips or suppressions. For claims about another project, link its evidence as context; keep acceptance, validation and ownership local.
- If adding temporary tooling, identify its purpose, owner, local issue, evidence location and removal/review trigger. Prefer one-off manual execution over permanent CI for one-off work; justify new ongoing CI/test cost. Preserve stable supported tools and existing required checks.
- Before readiness and merge, recheck the base, head, focused diff, dependencies, actual CI/review results and unresolved findings. A skipped/stale/rate-limited bot review is not evidence of review. Preserve the repository's existing CI, security, contributor, independent review and release requirements; this guidance adds no new required check or merge authority.

**Verify the PR on GitHub.** Compare the base selector with the repository's
current default branch and inspect Files changed. With GitHub CLI, use
`gh repo view OWNER/REPO --json defaultBranchRef` and
`gh pr view NUMBER --repo OWNER/REPO --json baseRefName,headRefOid,isDraft`.
If the base differs, stop and confirm the documented exception. If the PR is
a draft or a prerequisite is open, wait. Repeat after retargeting or a new
commit and verify the diff, checks and review on the displayed commit.

## Issue, PR, and commit writing (cubrid-mcp-server)

Issue titles use **type only** (such as `feat: ...`, `bug: ...`), with no required module scope. Explain a clear human-readable problem or goal and verifiable acceptance criteria; separate verified observations from assumptions and omit personal comments/internal IDs. Triage evaluates validity, duplication, scope, priority and size; PRs/commits follow local Conventional Commits and existing PR validation gates. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the local issue forms.


Guidance for AI agents and contributors working in this repository.

## Project Overview

`cubrid-mcp-server` is a [Model Context Protocol](https://modelcontextprotocol.io) server for the [CUBRID](https://www.cubrid.org/) database. It lets LLM clients safely inspect schemas and run **read-only** queries via the pure-Python [pycubrid](https://pypi.org/project/pycubrid/) driver, with an opt-in, separately registered write tool.

- Package: `cubrid_mcp_server/`
- Entry points: `cubrid-mcp-server` console script or `python -m cubrid_mcp_server`
- Tool, resource and prompt surface: [`docs/TOOLS.md`](docs/TOOLS.md) is authoritative
  (schema inspection, index/serial/class-hierarchy listing, `explain_query`,
  `table_row_counts`, read-only `execute_query`, `health_check`, and `execute_write`
  only when write mode is enabled). Security boundaries: [`docs/SECURITY_MODEL.md`](docs/SECURITY_MODEL.md).

## Architecture

```
cubrid_mcp_server/
├── server.py     # MCP server: tools, resources, prompts
├── database.py   # pycubrid connection + query execution
├── safety.py     # read-only SQL enforcement / whitelist, write-mode checks
├── audit.py      # opt-in, redacted stderr audit log (CUBRID_MCP_AUDIT_LOG)
├── config.py     # environment-variable configuration
├── context.py    # request/connection context
├── __main__.py   # module / console-script entry point
└── py.typed      # PEP 561 marker
```

`.mcpb/server.json` holds the MCP Registry metadata (its versions mirror `__version__`).

## Code Conventions

- Python 3.11+, fully typed (`py.typed`); keep `mypy` and `ruff` clean.
- **All logging MUST be routed to stderr.** stdout is reserved for the MCP protocol stream — never print to stdout.
- Read-only safety is a core invariant: any change touching `safety.py` / query execution must preserve read-only enforcement (and the opt-in write-mode checks) and ship tests.
- Audit output stays redacted: never log raw SQL, bound values or raw error messages from `audit.py`.

## Development

The Makefile is the canonical local and CI interface (CI's lint, type, unit and live
jobs call these targets); `make help` lists them by group.

- `make install` — install in development mode; `make doctor` — check the required tools (fails closed)
- `make check` — `lint` (`ruff check .`) + `format-check` (`ruff format --check .`) + `typecheck` (mypy)
- `make format` — the only target that rewrites files
- `make test` — offline unit tests with coverage, enforcing `fail_under` (95); no database
- `make verify` — `check`, `test`, then the live `integration` lane (needs Docker; fails closed); always writes
  `test-results/verify/summary.json`, `junit/<lane>.xml` and `environment.json` (masked), with `NOT_RUN` phases
- `make integration` — integration tests on a run-owned Compose project of the `docker-compose.yml`
  service, always removed with `down --volumes` (`CUBRID_VERSION`, default 11.4; `CUBRID_TEST_PORT`,
  default 33000; the older `INTEGRATION_PORT` still works and wins when set)
- `make integration-local` — integration tests against an already-running CUBRID (`CUBRID_*` variables)
- `make docker-up` / `docker-down` / `docker-clean` — the persistent local CUBRID of `docker-compose.yml`
  (service `cubrid`, `demodb` on `127.0.0.1:$CUBRID_TEST_PORT`) for manual work; `docker-down` keeps
  the data volume, `docker-clean` deletes it. `make integration` never touches that project.
- `make agent-eval-check` — re-grade the opt-in agent evaluation fixtures in [`agent-evals/`](agent-evals/README.md) (offline; no model, no database)
- `make release-check VERSION=x.y.z` — read-only release consistency gate (run by `publish.yml`);
  `make release-draft-check` is the same without the editorial note gate (run by `release-please.yml`)

## Try it on a real CUBRID

Before you change queries, schema tools, connections or safety checks, reproduce the current behavior on a real server. Run the same thing again after the change.

```bash
make try                             # start CUBRID in Docker and wait for it
make csql SQL="SELECT VERSION()"     # run one statement; without SQL it opens the shell
```

Reproduce by calling the MCP tool on this database, and use `make csql` to look at the data.

- If a command fails, for example because port 33000 is taken, stop and report it. Do not test another server instead.
- Start both runs from the same data: use tables of your own, and recreate them in between. Check first which tables your run drops or rewrites, because the database may already hold the person's tables.
- Show the person you work with the command, the CUBRID version and both results, and suggest that they run it themselves.
- While the server is running, also try the cases next to your change: NULL, empty and Korean values, the smallest and largest values, and a second run on the same connection. For a problem outside your task, follow "Report problems you find along the way" below.
- If Docker is not available, say that this was not run. Offline tests do not replace it.
- Changes to documentation only do not need it.
- When both runs are done, `make docker-down` stops CUBRID and keeps the data. If CUBRID was already running before you started, leave it running. Do not delete the Docker volumes unless the person asks: the data may be theirs.

## Report problems you find along the way

When you find a problem outside your current task, do not fix it in the same pull request, and do not leave it only in the chat. Reproduce it on a real CUBRID, then file an issue in the repository whose code or documentation must change.

1. **Ask once, before the first issue.** Ask the person you work with whether you may file the problems you find in this task as issues from their account. A yes covers the whole task. If they already asked you to file issues, do not ask again.
2. **Reproduce it on a real server.** Use the commands in "Try it on a real CUBRID", and run the reproduction twice, each time from fresh tables of your own.
3. **Search for duplicates.** Look at open and closed issues and pull requests, including merged ones. If it is already open, show the person that link instead. If a fixed problem is back, file a new issue that links the old one.
4. **File it and show the link.** Use the fields of the bug report form: a minimal reproduction, the expected and actual results, and the CUBRID, Python and cubrid-mcp-server versions you used. Say that an AI agent found it and that it was reproduced on a real server.

Show a draft instead of filing when the person has not said yes, when you could not run CUBRID, or when the two runs differ. Mark what you did not run as "not verified". If nobody can answer, put the draft in your final report.

- Worth an issue: a bug, documentation that does not match the real behavior, or something that works differently on a supported CUBRID version. Style preferences, guesses and general refactoring ideas are not.
- File at most three issues per task, the ones that affect users most. List the others in your final report.
- Never put a vulnerability in a public issue, including a server crash or a way around a safety check; follow [SECURITY.md](SECURITY.md).
- Leave out passwords, connection details, and private code or data.

## Verify before you claim

"Reproduced", "fixed" and "works" need output from a real CUBRID in the current task. Reading the code or passing offline tests is not enough for a claim about database behavior.

### Check an issue

Someone other than the finder should do this: another person, or an agent in a new session.

1. **Use only what the issue says.** Run its reproduction on fresh tables. If you need a step that is not written there, note it.
2. **Find where it goes wrong.** Call the MCP tool and note the SQL that it runs. If the SQL does not match the intended request, the cause is this server. If it does, run it with pycubrid alone and with `make csql`. If those results are right, look at how the tool checks or formats them. First check that the script and `make csql` use the same server and database: `make csql` ignores settings such as `CUBRID_HOST`.
3. **Check what is expected.** Compare with this repository's documentation and with a supported CUBRID version. A documented limit is not a bug.
4. **Give one result:** reproduced, not reproduced, or not enough information, with the evidence below. Comment on the issue only if the person agreed. For an existing `good first issue`, give the result to the person instead.

A maintainer decides what happens next. Do not close, relabel or prioritize the issue because of your result.

### Check a fix

- Show that the new test fails without the fix and passes with it. Run both.
- Write the value, commit, and read it back on a new connection.
- Cause the error once, then show that the same connection still works after a rollback.
- Run the cases next to the change again, not only the one from the issue.

### Evidence

Give the commit, the exact commands, the output of `SELECT VERSION()`, the package versions, and the output of both runs. Copy the output as it is. You may cut it with `...`, and you must remove passwords and private data. For anything that you did not run, write "not verified" and why.

### A separate server for checking

Use this for another CUBRID version or a clean database, so that the person's database is not touched. Never open existing data with another CUBRID version.

Choose a random number for this check and write it instead of `NNNN` in every command below, so that two checks at the same time never share a server. Docker Compose rejects the name if you leave `NNNN` in it. If port 33114 is taken, use another free port everywhere.

Then check that the name is free. Both commands must print nothing; otherwise choose another number.

```bash
docker ps -aq --filter label=com.docker.compose.project=cubrid-mcp-server-verify-NNNN
docker volume ls -q --filter label=com.docker.compose.project=cubrid-mcp-server-verify-NNNN
```

Start it, and repeat the settings on every command:

```bash
make try COMPOSE_PROJECT_NAME=cubrid-mcp-server-verify-NNNN CUBRID_TEST_PORT=33114 CUBRID_VERSION=11.2
make csql COMPOSE_PROJECT_NAME=cubrid-mcp-server-verify-NNNN CUBRID_TEST_PORT=33114 CUBRID_VERSION=11.2 SQL="SELECT VERSION()"
```

For scripts and tests, set the whole connection, because a value left in the shell can point to another server: `CUBRID_HOST=127.0.0.1 CUBRID_PORT=33114 CUBRID_USER=dba CUBRID_PASSWORD= CUBRID_DATABASE=demodb`.

When all checks are done, remove the server that you started, and only that one. This deletes its data:

```bash
docker compose -p cubrid-mcp-server-verify-NNNN down -v
```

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
[`RELEASING.md`](RELEASING.md).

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

## Development Workflow (cubrid-lab org standard)

Use the same PR review and merge criteria for human-authored changes and
OpenCode, Codex, Claude Code, ChatGPT, Copilot or other agents. No special
Oracle design/post review or Copilot sign-off is required solely because
a particular coding tool was used.

1. **Implement:** scope a focused PR, provide tests and affected docs.
2. **Validate:** required GitHub Actions CI is the authoritative evidence
   at the final PR head, including offline, integration/live CUBRID, docs,
   security and applicable release checks. Local checks are recommended
   but never replace CI or create an extra merge gate.
3. **Review:** assess correctness, safety, behavior, maintainability and
   residual risk. Oracle, Copilot and `agent-review` may add useful
   **advisory** observations, never automatic approval or rejection.
4. **Merge:** disposition findings and confirm required checks on the final
   code. A responsible maintainer makes the decision. Preserve separate
   scrutiny and independent review for security-sensitive and high-impact
   workflow/release paths.

For this MCP server specifically, preserve the read-only/write-mode controls,
SQL execution restrictions, audit records, timeout/connection safety and MCP
stdout protocol. Changes to `safety.py`, `database.py`, `audit.py`,
`server.py`, workflow permissions and publishing require explicit
security/invariant assessment irrespective of implementation tool.

## PR overlap and execution precedence

- Before creating a PR, check its linked issue's current decision and
  dependencies, open PRs that affect the same behavior and relevant changes
  merged to `main`. Record `Supersedes #N`, `Depends on #N` or
  `Parallel to #N` with a brief reason, or `None`.
- Select the canonical implementation by accepted behavior, safety, test
  evidence and maintainer direction, not PR number or creation time. Check
  again against current `main` before merge. A passing CI job or optional
  AI review does not waive unresolved prerequisites, read-only/write-mode
  security reviews, protected-path approval or a release decision.
- After merging, reconcile displaced open PRs and linked issues: comment
  and close truly superseded work with its replacement link, or explain why
  valid parallel work remains. Preserve external contributor discussion and
  ownership.
- A policy decision also requires checking open issue/PR instructions and
  contributor templates for conflicting older text; fix it in the same review
  cycle or record a focused follow-up.
- Issue `priority: ...` is urgency, `size: ...` is effort, and PR readiness
  depends on satisfied prerequisites, required final-head CI, safety and
  maintainer judgment. Prioritize the next executable item and explain an
  exception in its local issue. Do not create a new check, bot or merge gate.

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

## Agent PR scope and review guardrails

- Define scope, acceptance criteria, tests and explicit non-goals before
  implementation; avoid widening scope to satisfy speculative AI findings.
- AI review is optional for every author; avoid repeated bot review requests
  and apply the same evidence-based defect triage to all PRs.
- Preserve contributor history; do not re-review outside PRs without a
  changed head, and do not merge with unresolved critical/security defects
  or failing required GitHub CI.

## PR review outcomes (common decision rules)

Apply the same outcome rules to human-authored and AI-assisted PRs. Review the actual diff, linked issue, compatibility, tests, documentation, safety and risks on the **current head commit**.

- **`APPROVE`** when the reviewed code has no substantive blocking finding. An optional improvement may be suggested in the approval; do not leave a clean external PR at `COMMENT` solely because of non-blocking polish. Re-evaluate if the head changes.
- **`REQUEST_CHANGES`** for a concrete must-fix correctness, regression, test, compatibility, security, safety or policy finding. Point to the affected code and an observable failure/acceptance condition; re-review after a fix.
- **`COMMENT`** for a question, preliminary/undecided review, or a non-decisional note. For a PR authored by the same GitHub account, GitHub self-approval is unavailable: record review findings honestly instead of manufacturing an independent approval.
- **Approval is not CI or workflow authorization.** A code review may be approved before CI finishes, but `action_required`, pending, failed, stale, skipped required checks or a workflow awaiting an external-contributor run authorization are **not** passing CI. The workflow-run authorization is separate from a PR `APPROVE`.
- **Merge only after all applicable gates.** Check required statuses on the final head, unresolved threads, repository-specific integration/security/independent-review requirements, protected paths and the maintainer's explicit merge decision. AI/bot output is advisory, never human approval or executed-test evidence. An approval never waives a release/publishing gate, permits admin bypass of failing checks, or authorizes automatic merging of security/workflow changes.

This section standardizes review **outcomes**, not branch protection, required reviewer counts, contributor reservations, release cadence or project-specific safety gates.

## Organization PR review standard

This repository follows the CUBRID Lab [PR review standard](https://github.com/cubrid-lab/.github/blob/main/docs/PR_REVIEW_STANDARD.md): check the automated review results (CodeRabbit, Greptile and, where enabled, CodeQL) and reply to every review comment, including late ones, before merging; get an independent (agent or human) review for library code, public API, CI/publish workflows and release notes; the author does not approve their own PR. AI and bot findings stay advisory, but each one still gets a reply. The other review rules in this file apply in addition; where one of them asks for less, the standard applies.

## Review disposition and merge evidence

- Record the tested PR head, GitHub CI results, unrun checks and relevant
  issues, with a responsible maintainer's final decision.
- Classify each finding as fixed with verification, rejected with evidence,
  or deferred to an explicit issue. Keep sensitive security reports private.
- Reply once with final disposition to each relevant inline thread; only
  resolve after reviewing updated code, not merely a bot reply or stale diff.
- Oracle, Copilot and `agent-review` findings can inform this process but
  are not mandatory evidence or separate approval routes.
- For safety, workflow permissions and release changes, document the
  invariant/security assessment and obtain independent maintainer review.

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

Issue titles use `type: description` without a module scope; see [CONTRIBUTING.md](CONTRIBUTING.md) and the local issue forms.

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

## Documentation definition of done

Any change that affects public behavior, MCP tools, configuration/environment variables, read-only safety semantics, installation, or release semantics MUST update the matching documentation in the **same PR**. At minimum keep in sync: `README.md` (tool table + configuration) and `CHANGELOG.md`.

If no documentation change is needed, state the reason explicitly in the PR body as `Docs: not needed - <reason>` or apply the `docs-not-needed` label. This is enforced by the `docs-sync` CI check.

Do not mark work complete until code, tests, and documentation are consistent.

## Commit Convention

Pull request titles and commit subjects follow
[CONTRIBUTING.md](CONTRIBUTING.md#pull-request-and-commit-titles):
`type(scope)!: description` with types `feat`, `fix`, `docs`, `test`, `perf`,
`refactor`, `ci`, `build`, `chore`, `style`, `revert`; English, lowercase start
unless the first word is an API name, acronym, or proper noun; no trailing
period, no issue numbers in pull request titles (use `Closes #N` /
`Refs #N` in the body). Pull requests are squash-merged and the pull request
title becomes the commit title. The `PR title` check enforces it.

There is no `security` type: security fixes use `fix:` plus the `security` label.

## Related Projects

- [pycubrid](https://github.com/cubrid-lab/pycubrid) — Pure Python DB-API 2.0 driver for CUBRID
- [sqlalchemy-cubrid](https://github.com/cubrid-lab/sqlalchemy-cubrid) — SQLAlchemy 2.0 dialect for CUBRID
- [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python) — Production-ready Python examples for CUBRID

## Human-readable communication (all agents)

Use this rule for text authored or edited by Codex, Claude Code, OpenCode,
ChatGPT, Copilot, or any other agent. It applies to issues, PRs, reviews,
comments, checklists, status updates, commit summaries, release notes,
documentation, presentations, and other maintainer-facing writing.

- Write for a reader unfamiliar with the underlying script, storyboard,
  automation run, or agent plan. Name the actual project, component,
  action, evidence, and location in ordinary, clear language.
- Never use unexplained internal identifiers as reader-facing labels or
  checklist instructions (for example, `H1, P1, C1, K1, F2` or `A1/B1/R1/R2`).
  Do not substitute `P1`/`P2` for repository priority labels.
- When an internal identifier is necessary for accurate cross-reference,
  **describe the subject first**, then add the identifier in context:
  `MCP tool introduction (0:20; section 1)`. Use descriptive
  names and timestamps, section titles, or paths wherever practical.
- Use natural, actionable wording. Prefer `Listen to the full narration and
  verify the pronunciation of each project name` to `Maintainer full listen`.
  Avoid compressed task fragments, unexplained acronyms, and generated
  process/status jargon.
- Keep legitimate technical identifiers unchanged in code, tests, structured
  data, logs, specifications, and exact evidence references. Issue numbers,
  filenames, command names, APIs, error codes, and hashes are not prohibited.
  Do not break machine-readable references to improve prose.
- Before publishing, reread the text as a first-time maintainer. It should
  state what happened or needs to happen, why, and where without requiring a
  separate lookup table. Edit an existing editable comment to correct unclear
  wording rather than adding redundant follow-up comments.

These are local writing expectations, not a new CI check, reviewer approval,
or merge gate. Existing MCP tool safety, tests and release requirements remain authoritative.

### Self-explanatory code comments, tests and review text

Source comments, test names and test comments, examples, PR descriptions
and review replies follow the local explanation guidance below:
say what happens, why it matters and which constraint applies, then add an
issue number only for traceability. For SQL safety code this means naming
the invariant, for example: "`execute_query` must never write, even with
`CUBRID_MCP_READONLY=0`, so `CALL login(...)` is rejected because it would
switch the user of the shared session for every later tool call (#297)",
rather than a bare "session control (#297)".

Repository-specific rules in this file keep precedence, including the
read-only safety invariant, redacted audit output, stderr-only logging, the
Makefile checks and the review and merge rules above. The rule is a writing
convention checked during normal review, not a CI gate or required
reviewer. Do not rename test names, fixtures, agent-eval task IDs or other
machine-readable identifiers only to improve prose.

## Local design and evidence authority

This repository owns **the Python MCP server and CUBRID tool schemas**. Even when an issue, PR or release note mentions another CUBRID Lab project, its title, opening rationale, test evidence, ADR decision and implementation acceptance must be independently understandable using MCP protocol/tool API, connection/session handlers, tool error responses and end-to-end integrations executed in this repository. Do not copy another repository's language/tool requirements, issue tracking, architecture approval or release schedule.

Drivers and example packages may be dependencies or documented usage links; another project's test pass does not certify MCP tool results here. Use external links as explicit dependency or research context; keep local tests, review decisions and issue closure local. Verify the relevant PR title/body, issue, contributor instructions and published docs for pasted foreign terminology. This is a manual writing check and leaves existing CI and maintainer approval unchanged.

## Human-led and bounded autonomous contributions

Human-only and human-directed AI-assisted contributions are equally welcome under the existing unclaimed-work path; no agent tool or tool-specific reviewer is required.

`good first issue` and any newcomer-reserved task are exclusively for human-led contributors, including people who direct AI assistance. Autonomous agents (external or maintainer-operated) must never claim, comment on, edit, assign, relabel, close, implement, submit PRs for, or otherwise take over or bypass existing newcomer-reserved issues. There are no exceptions, even with specific maintainer authorization. Human maintainers manage any newcomer issue lifecycle; agents may discover and report new opportunities without taking ownership or touching existing newcomer-reserved issues.

External or maintainer-operated autonomous agents may participate only on explicitly authorized, narrowly scoped, non-reserved local issues with an accountable human operator and a verified GitHub assignee. Check ownership and overlapping PRs, record acceptance criteria, affected files, non-goals and stop conditions before work, and stop when scope, permission, safety or evidence is uncertain. This is not authorization for other work, workflow privileges, merge or release. Report material agent involvement, actual checks and results, omitted checks, residual risks and the extent of human verification truthfully. No evaluation score or author/self-review replaces applicable CI, independent review or required human approval; a separate agent review may satisfy an existing independent-review requirement only where local policy permits, never a required human approval.

Preserve the existing MCP tool allowlists, read/write and destructive operation safety, credentials, integration evidence and release policy. Existing local engineering, testing, security, review and release requirements remain unchanged. Record and review actual evidence from a bounded pilot before expanding autonomous participation.
