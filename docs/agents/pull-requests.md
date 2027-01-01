# Pull request guide

> Moved from the root [AGENTS.md](../../AGENTS.md) to keep that file short. Scope: preparing, writing, reviewing and merging a pull request.
> The root file still applies. Where a rule below says "this file", it means AGENTS.md and its guides.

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

## Commit Convention

Pull request titles and commit subjects follow
[CONTRIBUTING.md](../../CONTRIBUTING.md#pull-request-and-commit-titles):
`type(scope)!: description` with types `feat`, `fix`, `docs`, `test`, `perf`,
`refactor`, `ci`, `build`, `chore`, `style`, `revert`; English, lowercase start
unless the first word is an API name, acronym, or proper noun; no trailing
period, no issue numbers in pull request titles (use `Closes #N` /
`Refs #N` in the body). Pull requests are squash-merged and the pull request
title becomes the commit title. The `PR title` check enforces it.

There is no `security` type: security fixes use `fix:` plus the `security` label.
