# Writing guide

> Moved from the root [AGENTS.md](../../AGENTS.md) to keep that file short. Scope: issues, pull requests, reviews, documentation and code comments.
> The root file still applies. Where a rule below says "this file", it means AGENTS.md and its guides.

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
Makefile checks and the review and merge rules in the [pull request guide](pull-requests.md). The rule is a writing
convention checked during normal review, not a CI gate or required
reviewer. Do not rename test names, fixtures, agent-eval task IDs or other
machine-readable identifiers only to improve prose.

## Local design and evidence authority

This repository owns **the Python MCP server and CUBRID tool schemas**. Even when an issue, PR or release note mentions another CUBRID Lab project, its title, opening rationale, test evidence, ADR decision and implementation acceptance must be independently understandable using MCP protocol/tool API, connection/session handlers, tool error responses and end-to-end integrations executed in this repository. Do not copy another repository's language/tool requirements, issue tracking, architecture approval or release schedule.

Drivers and example packages may be dependencies or documented usage links; another project's test pass does not certify MCP tool results here. Use external links as explicit dependency or research context; keep local tests, review decisions and issue closure local. Verify the relevant PR title/body, issue, contributor instructions and published docs for pasted foreign terminology. This is a manual writing check and leaves existing CI and maintainer approval unchanged.
