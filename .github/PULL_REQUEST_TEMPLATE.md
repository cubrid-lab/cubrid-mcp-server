<!-- Title: `type: description` or `type(scope): description`, for example
`fix: refuse a write hidden in a comment`. The "PR title" check enforces this.
See CONTRIBUTING.md#pull-request-and-commit-titles. -->

## Summary

<!-- The problem and why it matters, in plain words. For a behavior change, fill in both lines;
otherwise delete them. -->

Before:

After:

## Changes

<!-- What changed, and what you left out on purpose. For a new tool, a dependency or a breaking
change, link the maintainer's decision, or say that it is pending. -->

-

## Safety impact

<!-- Tick what this PR touches and say how it stays safe. -->

- [ ] None (docs or tooling only)
- [ ] Read-only enforcement
- [ ] Write mode
- [ ] Audit logging
- [ ] MCP protocol (stdout is for the protocol, logs go to stderr)

## Validation

<!-- Commands you ran and their results, and the checks you did not run and why. For connection, SQL
or live-behavior changes, add the `make verify` result with the CUBRID version. -->

-

<!-- No docs change needed? Outside this comment, add a line that starts with "Docs: not needed",
then " - " and your reason, or ask for the `docs-not-needed` label. -->

## Related issues

<!-- "Closes #N" only for an issue in this repository that this PR completes; otherwise "Refs #N".
For another repository write "Refs owner/repo#N": the "PR title" check rejects closing keywords there.
If an open PR overlaps, add "Supersedes #N", "Depends on #N" or "Parallel to #N" and the
reason; otherwise write "No overlapping PRs". -->

<!-- If an AI agent did material work, say what it did, what a person checked,
and who is accountable. Autonomous agents never take `good first issue` work. -->
AI agent involvement (write "none" if there was none):
