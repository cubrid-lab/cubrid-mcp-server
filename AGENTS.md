# AGENTS.md

Guidance for AI agents and contributors working in this repository.

## Rules that always apply

This is the short form. The guides in the next section have the full rules, and they win if the two differ.

- Make one focused change. Before you start, check current `main`, the issue, its assignee and open pull requests. Do not take over claimed work.
- An existing `good first issue` is for people, including people who direct an AI agent. An agent that works on its own must not claim, comment on, label, implement or close one.
- An agent that works on its own starts only on an issue that a maintainer explicitly authorized for it.
- In work that a maintainer directs, a new public interface, runtime dependency or supported version needs a recorded maintainer decision before you implement it. People outside the project may propose one in a pull request without asking first.
- Merge only when a maintainer tells you to. Never merge a release pull request, push a tag, publish, or change a version by hand.
- Library code, public APIs, CI and publish workflows, and release notes need an independent review before a merge.
- Do not weaken CI, security checks or branch protection, and do not skip a test to hide a failure.
- Never report a test, review or approval that did not happen. Say what you did not run, and what an AI agent did.
- Answer every review comment before a merge, including comments from bots.
- Pull request titles are `type: description` or `type(scope): description`, without an issue number or a final period. If no documentation change is needed, the body needs a line `Docs: not needed - ` with the reason.
- Write issues, pull requests and comments in plain English for a reader who does not know the work. Explain internal names and numbers.
- Report a vulnerability privately, as [SECURITY.md](SECURITY.md) says, never in a public issue or pull request.

## Guides to open for your task

Your tool loads this file but not the guides. Open the guide before you do that kind of work; its rules are as binding as the ones here.

| When you | Read first |
|---|---|
| Open, change, review or merge a pull request | [Pull request guide](docs/agents/pull-requests.md) |
| File, check, triage or label an issue | [Issue guide](docs/agents/issues.md) |
| Need another CUBRID version or a clean database | [Verification guide](docs/agents/verification.md) |
| Write issue, pull request, review or documentation text, or code comments | [Writing guide](docs/agents/writing.md) |
| Work without a person directing each step | [Autonomous work guide](docs/agents/autonomous-work.md) |
| Touch a version, changelog, tag, release note or release workflow | [Release guide](docs/agents/release.md) |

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
- When the cause is in CUBRID itself or in another project outside cubrid-lab, show the person a draft instead of filing it. Those projects have their own process.
- File at most three issues per task, the ones that affect users most. List the others in your final report.
- Never put a vulnerability in a public issue, including a server crash or a way around a safety check; follow [SECURITY.md](SECURITY.md).
- Leave out passwords, connection details, and private code or data.

## Verify before you claim

"Reproduced", "fixed" and "works" need output from a real CUBRID in the current task. Reading the code or passing offline tests is not enough for a claim about database behavior.

When reviewing issue difficulty (`difficulty: beginner`, `difficulty: intermediate`, or `difficulty: advanced`), follow the [issue guide](docs/agents/issues.md); difficulty depends on evidence, not size. Leave it unset when evidence is insufficient, and never relabel newcomer-reserved issues as an autonomous agent.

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

For another CUBRID version or a clean database, follow the [verification guide](docs/agents/verification.md). Never open existing data with another CUBRID version, and delete only a server that you started for the check.

## Documentation definition of done

Any change that affects public behavior, MCP tools, configuration/environment variables, read-only safety semantics, installation, or release semantics MUST update the matching documentation in the **same PR**. At minimum keep in sync: `README.md` (tool table + configuration) and `CHANGELOG.md`.

If no documentation change is needed, state the reason explicitly in the PR body as `Docs: not needed - <reason>` or apply the `docs-not-needed` label. This is enforced by the `docs-sync` CI check.

Do not mark work complete until code, tests, and documentation are consistent.

## Related Projects

- [pycubrid](https://github.com/cubrid-lab/pycubrid) — Pure Python DB-API 2.0 driver for CUBRID
- [sqlalchemy-cubrid](https://github.com/cubrid-lab/sqlalchemy-cubrid) — SQLAlchemy 2.0 dialect for CUBRID
- [cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python) — Production-ready Python examples for CUBRID
