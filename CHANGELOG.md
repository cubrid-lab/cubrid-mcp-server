# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Documentation

- **Tool-choice guide no longer promises that its tools only read** — the "Which tool to use first" paragraph in `docs/TOOLS.md` and `docs/ko/TOOLS.md` said every listed tool only reads from the database. It now says the tools are intended for reads, that a least-privilege, read-only database account is the primary control and that the SQL keyword check is a guardrail, not a security boundary. It also notes that a `SELECT`-only grant does not stop `INCR`, `DECR` or serial advances, which the server rejects, and links to the Security Model as the rest of the reference already does. Documentation only; tools and checks are unchanged. Follow-up to [#649](https://github.com/cubrid-lab/cubrid-mcp-server/pull/649).

## [0.8.1] - 2026-12-07

This release stops echoing oversized unknown table names, reads fewer rows for small row limits, and keeps non-finite floats from breaking query results. It also adds Windows setup and tool-choice guidance to the docs and tightens the release and CI checks.

### Changed

- **A small `CUBRID_MCP_MAX_ROWS` no longer fetches a 100-row batch (#599)** — `Database.fetch_many` now asks the cursor for only the rows still needed plus one lookahead row (never more than 100 per call), so `execute_query` with `CUBRID_MCP_MAX_ROWS=1` fetches 2 rows instead of up to 100. The returned rows, `truncated`, `row_count`, rollback and cursor closing are unchanged, and an unlimited read still fetches 100 rows per call. Offline fake-cursor tests record the requested sizes for limits 1, 2, 99, 100 and 101, an exact-size result and an empty result; no live CUBRID timing was measured. [#625](https://github.com/cubrid-lab/cubrid-mcp-server/pull/625) by @surendraSinghKamboj (first contribution 🎉).
- **`table_row_counts` counts a table once per call (#600)** — a name repeated in one `table_names` list, in any spelling (`users`, ` USERS `, `alice.users`), now issues one `COUNT(*)` instead of one per repetition. The response is unchanged: one entry per requested name, in the requested order, with the same `row_count`, `error`, `truncated` and `total_tables`. The reuse lasts only for that call, same-named tables of different owners stay separate, and nothing is cached between calls or connections. Offline fake-database tests cover repeats, owners, repeated errors and unknown names; no live CUBRID timing was measured. [#630](https://github.com/cubrid-lab/cubrid-mcp-server/pull/630) by @surendraSinghKamboj.

### Fixed

- **An oversized unknown table name is no longer echoed whole (#604)** — a requested table name longer than 128 characters that is unknown or ambiguous is now replaced by a length-only marker that gives only its length (`<name of N characters>`, none of the name's text) in the `unknown table` and `ambiguous table name` errors and in the `table` field of a `table_row_counts` entry, instead of being repeated in full. Names of 128 characters or fewer, matched tables, row counts and the read-only checks are unchanged. Documented in `docs/TOOLS.md` and `docs/ko/TOOLS.md`; offline fake-database tests cover the oversized and short cases. [#652](https://github.com/cubrid-lab/cubrid-mcp-server/pull/652) by @ZYZ666-RGB (first contribution 🎉).
- **A NaN or infinite floating-point value no longer fails the whole query result (#597)** — `_coerce` returned such a float unchanged, which is not a valid JSON number, and FastMCP rejects a tool result that contains one, so a single `NaN`/`Infinity` value made `execute_query` fail with an error. It is now returned as the string `"NaN"`, `"Infinity"` or `"-Infinity"` (the spelling `Decimal` values already use); finite floats, `truncated`, `row_count` semantics and the read-only checks are unchanged. Documented in `docs/TOOLS.md` and `docs/ko/TOOLS.md`. [#642](https://github.com/cubrid-lab/cubrid-mcp-server/pull/642) by @surendraSinghKamboj.
- **Omit unusable Cobertura coverage rates from test summaries (#643)** — `scripts/report_results.py` now drops a `line-rate` that is not finite or is outside the Cobertura range [0, 1] (`nan`, `inf`, a value above 1 or below 0). The summary keeps the same PASS/FAIL/INCOMPLETE status and exit code, and simply omits the `coverage` field, as it already does for a missing or non-numeric rate. Offline tests cover these inputs; the test outcome is unchanged. [#644](https://github.com/cubrid-lab/cubrid-mcp-server/pull/644) by @TEHILLA-O (first contribution 🎉).
- **The demo recorder keeps the published GIF when rendering fails (#596)** — `demos/record_demo.sh` now has `agg` render into a temporary GIF in `docs/` and moves it over `docs/demo.gif` only after `agg` succeeds and the file is not empty. A failed, empty or interrupted render leaves the old GIF byte-for-byte, and the temporary file is removed on every exit, including Ctrl-C and SIGTERM. The demo exit-status check, the recording and the output location are unchanged. Offline tests run the script with fake `asciinema`, `python` and `agg` (no CUBRID); no real recording was made. [#647](https://github.com/cubrid-lab/cubrid-mcp-server/pull/647) by @sarankumar1325.
- **Ship a self-consistent sdist and the license inventory NOTICE references (#507)** — the source distribution no longer ships a partial `tests/` tree (test modules without `conftest.py` or `helpers.py`). `THIRD_PARTY_LICENSES.md` is included in both the wheel and the sdist so the file NOTICE refers to is present, and the inventory no longer claims the sdist carries the test suite. [#548](https://github.com/cubrid-lab/cubrid-mcp-server/pull/548) by @sarankumar1325.
- **A failing test command is reported as `FAIL`, not `INCOMPLETE`** — the test result summary now checks the command's exit code first, so a nonzero exit (including pytest exit code 5 with an empty report) is no longer hidden behind an empty JUnit report. [#637](https://github.com/cubrid-lab/cubrid-mcp-server/pull/637) by @maoji-y (first contribution 🎉).
- **The recorded MCP demo aborts when unsafe SQL is accepted** — `demos/mcp_demo.py` exits nonzero with a short error if `execute_query` accepts `DROP TABLE` or returns a malformed result, so `demos/record_demo.sh` no longer records a misleading safety demo. [#593](https://github.com/cubrid-lab/cubrid-mcp-server/pull/593) by @Fangwenky (first contribution 🎉).

### Performance

- **Summarizing oversized binary values avoids an extra buffer copy (#602)** — bytearrays larger than `CUBRID_MCP_MAX_INLINE_BINARY_BYTES` are summarized before conversion to `bytes`. Inline base64 values, size summaries and the configured limit are unchanged. [#638](https://github.com/cubrid-lab/cubrid-mcp-server/pull/638) by @ywxy12138 (first contribution 🎉).

### Documentation

- **README names the 2026 Open Source Developer Contest award (#650)** — `README.md` and `docs/README.ko.md` add a Bronze Award badge linking to the oss.kr results page and a line saying the project is part of the CUBRID Lab Python ecosystem that won the Bronze Award (동상). The award category is not named beyond that. Documentation only; behavior is unchanged. [#650](https://github.com/cubrid-lab/cubrid-mcp-server/pull/650) by @yeongseon.
- **Tools reference says the query result character budget excludes JSON escaping (#598)** — `docs/TOOLS.md` and `docs/ko/TOOLS.md` now state that `CUBRID_MCP_MAX_CHARS` counts the text length of each value as `_render_rows` does (`len(str(value))`), so JSON escaping, such as a backslash before a quote or an escaped control character, and the response envelope are outside the budget, and the budget is not a limit on the size of the serialized response. Budgeting, the first-row allowance, `truncated` and the response schema are unchanged. [#653](https://github.com/cubrid-lab/cubrid-mcp-server/pull/653) by @ZYZ666-RGB.
- **README links and images are absolute so they work on PyPI (#504)** — the repository-relative links and the demo image in `README.md` (Quick Start, Multi-Connection, `SECURITY.md` and the other docs links) now use absolute `https://github.com/cubrid-lab/cubrid-mcp-server/blob/main/...` and `raw.githubusercontent.com` URLs, so they no longer break when PyPI renders the README as the package description; the docs-alignment test expects the absolute Quick Start URL. Documentation only; behavior is unchanged. [#554](https://github.com/cubrid-lab/cubrid-mcp-server/pull/554) by @arpanjot-coding (first contribution 🎉).
- **Tools reference separates the DBA fixture from recommended MCP accounts (#572)** — `docs/TOOLS.md` and `docs/ko/TOOLS.md` now state after the example-fixture paragraph that the write-enabled `dba` session used to capture the examples is a documentation fixture, not the default or recommended MCP account, and they point to the read-only Quick Start and the Security Model. Documentation only; example payloads and behavior are unchanged. [#628](https://github.com/cubrid-lab/cubrid-mcp-server/pull/628) by @ZYZ666-RGB.
- **README Quick Start lists its requirements (#485)** — `README.md` and `docs/README.ko.md` add a Requirements list before Configure: Python 3.11 or later (`requires-python`), a reachable CUBRID 10.2–11.4 broker on port 33000 (the server's supported range; installing the package does not install CUBRID) with a link to Quick Start Step 1 for a disposable one, and uv for `uvx` or pipx for `pipx run`. The Korean Quick Start's Step 1 gets the explicit `step-1-start-a-disposable-cubrid-lab` anchor, and a docs-alignment test keeps both lists in step with `pyproject.toml` and the server instructions. Documentation only; behavior is unchanged. [#551](https://github.com/cubrid-lab/cubrid-mcp-server/pull/551) by @sarankumar1325.
- **Troubleshooting says where Claude Desktop keeps the server's error output (#483)** — tool results carry only an error category and the cause goes to stderr, but a Claude Desktop user has no terminal. The "No logs anywhere" entry of `docs/TROUBLESHOOTING.md` and `docs/ko/TROUBLESHOOTING.md` now names the file, `mcp-server-cubrid.log` for the README's `cubrid` key, and its folder on macOS (`~/Library/Logs/Claude`), Windows (`%APPDATA%\Claude\logs`) and Linux (`~/.config/Claude/logs`), as the MCP guide documents, keeps the `2>server.log` advice and warns that the log can contain SQL. The entry gets an explicit `no-logs-anywhere` anchor, and both Quick Start "If something fails" paragraphs point chat-client users to it. Documentation only; behavior is unchanged. [#552](https://github.com/cubrid-lab/cubrid-mcp-server/pull/552) by @sarankumar1325.
- **Windows client setup next to macOS/Linux (#480)** — README, `docs/README.ko.md`, Troubleshooting and the English/Korean Quick Start now give Claude Desktop's Windows configuration file (`%APPDATA%\Claude\claude_desktop_config.json`) beside the macOS one, as the MCP guide documents, and mention Settings → Developer → Edit Config. The Quick Start's install step shows the Windows `.venv\Scripts` layout, `activate`/`Activate.ps1`, and `where` / `Get-Command` instead of `which`, labelled as not run for the walkthrough, and the chat-client section shows the `.exe` path with JSON-escaped backslashes. Documentation only; behavior is unchanged. [#553](https://github.com/cubrid-lab/cubrid-mcp-server/pull/553) by @sarankumar1325.
- **The tools reference starts with a short guide to choosing a tool (#579)** — `docs/TOOLS.md` and `docs/ko/TOOLS.md` add a "Which tool to use first" table before the detailed reference: `health_check` to check the connection, `all_table_names` or `filter_table_names` to find tables, `describe_table` to inspect one table, read-only `execute_query` to read values and `explain_query` to see a query plan, each linking to its section. It states that read-only is the default and that `execute_write` exists only when write mode is turned on. Documentation only; no tool, permission or example output changed. [#649](https://github.com/cubrid-lab/cubrid-mcp-server/pull/649) by @kurodo-ai (first contribution 🎉).
- **Issue chooser gains a question form and help routes (#482)** — `.github/ISSUE_TEMPLATE` adds a Question form, so usage questions file separately from defects while GitHub Discussions is disabled, and the chooser gains contact links for Troubleshooting and for SECURITY.md. The security link names the documented private email route only; it does not claim GitHub private vulnerability reporting, which is not enabled for this repository. The site Help nav and the docs index already describe the same routes, so no site text changes. The bug, feature, improvement-idea and question forms and `issue-triage.yml` now apply the plain `needs triage` label instead of `status: needs triage`; AGENTS.md and CONTRIBUTING.md match. Documentation only; behavior is unchanged. [#570](https://github.com/cubrid-lab/cubrid-mcp-server/pull/570) by @CloudCorpRecords (first contribution 🎉).
- **Contributor setup for Windows PowerShell (#571)** — `CONTRIBUTING.md` Development Setup adds a Windows (PowerShell) block: `py -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `python -m pip install -e . --group dev`, a platform-neutral offline smoke test (`python -m pytest tests/test_server.py`, the server unit tests against a mocked database) and the `ruff`/`mypy` checks, none of which need `source`, GNU Make or Docker. It notes the process-scoped execution-policy workaround for `Activate.ps1`, that the smoke test is a first check only — the full offline suite is not platform-neutral (some tests invoke `bash`, GNU Make or `signal.SIGHUP`), so the full suite and the coverage gate still need WSL or another POSIX Python environment — and that integration targets still need Make and Docker. CI runs on Linux only, so the Windows commands are not CI-verified. Documentation only; behavior is unchanged. [#648](https://github.com/cubrid-lab/cubrid-mcp-server/pull/648) by @kurodo-ai.
- **Contributor guidance is self-contained and welcomes improvement ideas** — `AGENTS.md` and `CONTRIBUTING.md` state which issue and PR evidence belongs to this repository, define issue handoff states without project boards, drop obsolete organization roadmap links, explain that release candidates freeze only when review starts, and add an Improvement Idea issue form. [#528](https://github.com/cubrid-lab/cubrid-mcp-server/pull/528), [#542](https://github.com/cubrid-lab/cubrid-mcp-server/pull/542), [#544](https://github.com/cubrid-lab/cubrid-mcp-server/pull/544), [#556](https://github.com/cubrid-lab/cubrid-mcp-server/pull/556), [#557](https://github.com/cubrid-lab/cubrid-mcp-server/pull/557), [#550](https://github.com/cubrid-lab/cubrid-mcp-server/pull/550), [#595](https://github.com/cubrid-lab/cubrid-mcp-server/pull/595) by @yeongseon.
- **Earlier release notes are corrected** — the changelog for v0.1.0 through v0.8.0 now has accurate tool counts, upgrade notes (including the exact v0.3.0 `execute_write` limitation), restored comparison links and verified contributor credits; published release pages are not changed by this. [#532](https://github.com/cubrid-lab/cubrid-mcp-server/pull/532), [#568](https://github.com/cubrid-lab/cubrid-mcp-server/pull/568), [#569](https://github.com/cubrid-lab/cubrid-mcp-server/pull/569), [#626](https://github.com/cubrid-lab/cubrid-mcp-server/pull/626), [#632](https://github.com/cubrid-lab/cubrid-mcp-server/pull/632), [#633](https://github.com/cubrid-lab/cubrid-mcp-server/pull/633), [#634](https://github.com/cubrid-lab/cubrid-mcp-server/pull/634), [#635](https://github.com/cubrid-lab/cubrid-mcp-server/pull/635), [#646](https://github.com/cubrid-lab/cubrid-mcp-server/pull/646) by @yeongseon.

### CI

- **Dependabot bodies may quote upstream closures (#623)** — the cross-repository closing guard in `.github/workflows/pr-title.yml` ignores an issue link only when it is on `redirect.github.com`, sits in the PR body, the author is exactly `dependabot[bot]` and the target is outside cubrid-lab, as cubrid-lab/pycubrid#1150 does. Dependabot PRs such as the ruff 0.17.6 bump failed the required `PR title` check on quoted release notes. Plain references, `github.com` links, sibling repositories, the title and the commit messages are still checked. [#624](https://github.com/cubrid-lab/cubrid-mcp-server/pull/624) by @paikend.
- Standardize the package publisher as `publish.yml` with job `publish-production` and environment `production`, including release tooling and recovery documentation ([#611](https://github.com/cubrid-lab/cubrid-mcp-server/issues/611)). [#613](https://github.com/cubrid-lab/cubrid-mcp-server/pull/613) by @yeongseon.
- **A Dependabot bump of setup-uv passes the workflow install test (#523)** — `tests/test_workflow_installs.py` no longer hard-codes the `astral-sh/setup-uv` commit SHA. It requires every Python job in `ci.yml` and `integration-full.yml` to pin setup-uv to one shared full 40-character commit SHA, so a bump that moves every ref to the same new SHA passes without a test edit, while two different refs, a tag or a short SHA still fail. [#567](https://github.com/cubrid-lab/cubrid-mcp-server/pull/567) by @sarankumar1325.
- **List each change once when composing release notes (#506)** — `scripts/compose_release_changelog.py` drops a generated bullet that references the same issue or pull request as a curated `[Unreleased]` entry. Historical release notes are left unchanged. [#549](https://github.com/cubrid-lab/cubrid-mcp-server/pull/549) by @sarankumar1325.
- **`report_results.py` rejects DTD and entity declarations in report XML (#588)** — `scripts/report_results.py` now reads the JUnit and coverage files as raw bytes and runs an expat pre-parse that rejects any doctype, entity or notation declaration in every encoding, including UTF-16 and UTF-32, before the XML is parsed. Such a file, an unknown encoding or invalid bytes make `parse_junit` and `parse_coverage` return `None`, so the run is reported as incomplete or failed, never as passed. Offline unit tests cover UTF-8 and UTF-16 (BOM, LE, BE) variants. Refs #588. [#589](https://github.com/cubrid-lab/cubrid-mcp-server/pull/589) by @techkayacodes (first contribution 🎉).
- **Korean README translation updates are required again** — the translation check first treated drift as advisory, then (final state) fails a pull request that changes the English README without the Korean one; the maintainer-managed `translations-deferred` exception and other-language warnings are kept. [#525](https://github.com/cubrid-lab/cubrid-mcp-server/pull/525), [#527](https://github.com/cubrid-lab/cubrid-mcp-server/pull/527) by @yeongseon.
- **Historical release edits run only from upstream `main`** — the note-synchronization workflow, which has `contents: write`, no longer runs from another branch or fork. [#533](https://github.com/cubrid-lab/cubrid-mcp-server/pull/533) by @yeongseon.
- **Dependabot auto-merge requires a Dependabot-authored pull request** — `dependabot-auto-merge.yml` checks the PR author as well as the actor, and its write permissions move to the job. [#566](https://github.com/cubrid-lab/cubrid-mcp-server/pull/566) by @paikend.
- **Uncurated release notes are rejected before release** — `make release-check` now runs `scripts/check_release_note_quality.py` on the candidate version, and a guarded, dry-run-by-default script prepares body-only repairs of historical release pages. [#565](https://github.com/cubrid-lab/cubrid-mcp-server/pull/565), [#581](https://github.com/cubrid-lab/cubrid-mcp-server/pull/581) by @yeongseon.

### Tests

- **Korean tools reference lists every registered MCP tool (#576)** — the docs-alignment test now checks each tool heading in `docs/ko/TOOLS.md` as well as in `docs/TOOLS.md`, still using the existing `####` format and the `execute_write` opt-in exception. Prompt and resource checks are unchanged. Test only; tool contracts are unchanged. [#627](https://github.com/cubrid-lab/cubrid-mcp-server/pull/627) by @ZYZ666-RGB.
- **Registry manifest versions are pinned to the package version** — an offline test compares `.mcpb/server.json` versions with `__version__` and the release manifest. [#591](https://github.com/cubrid-lab/cubrid-mcp-server/pull/591) by @Dio77799 (first contribution 🎉).
- **Every tool schema must offer the optional `connection` selector** — checked with default and write-enabled registration. [#592](https://github.com/cubrid-lab/cubrid-mcp-server/pull/592) by @Dio77799.
- **Audit output follows the selected connection** — offline tests assert redacted stderr JSON for default and named connections. [#610](https://github.com/cubrid-lab/cubrid-mcp-server/pull/610) by @pear1-pea (first contribution 🎉).
- **JSON examples in the docs must parse** — the tools references and the README client configuration snippets, English and Korean, are validated offline. [#629](https://github.com/cubrid-lab/cubrid-mcp-server/pull/629), [#631](https://github.com/cubrid-lab/cubrid-mcp-server/pull/631) by @pallantipranathi-max (first contribution 🎉).
- **Schema resources stay on the default connection** — a regression test pins that `cubrid://schema` ignores a named connection while schema tools honor it. [#651](https://github.com/cubrid-lab/cubrid-mcp-server/pull/651) by @noahkhomer18 (first contribution 🎉).

## [0.8.0] - 2026-11-05

Use `cubrid-mcp-server --help` or `--version` without configuring a database. Both commands exit successfully and print to stderr, leaving stdout available for MCP.

### Added

- The console and module entry points handle help and version before reading configuration. Unknown arguments exit with status 2. (#496)

### Fixed

- Source builds require setuptools 77 or newer for SPDX license metadata. Translation checks now consider both paths when a file is renamed. (#512, #468)

### Documentation

- Troubleshooting uses the literal error messages and least-privilege account guidance. The security docs clarify that write auditing requires opt-in. The Korean multi-connection example supplies settings for both named connections. (#509, #510, #511, #514)

**Contributors:** @Muhtasim-Munif-Fahim, @OpenDeernet, @kcncb, @yeongseon, @Ochibueze474, @Oscar-Williams, @Ai-Siiii, @inmassat, @Dikshant-Neupane, @a3643605788, @sarankumar1325.

**First merged contributions:** @Muhtasim-Munif-Fahim (#468), @OpenDeernet (#471), @kcncb (#474), @Ochibueze474 (#464), @Oscar-Williams (#496), @Ai-Siiii (#493), @inmassat (#497), @Dikshant-Neupane (#499), @a3643605788 (#500), @sarankumar1325 (#508).

## [0.7.0] - 2026-10-27

Deployments can now tune the broker connection timeout and two response limits globally or per named connection.

### Added

- Set `CUBRID_MCP_CONNECT_TIMEOUT` to a positive finite number of seconds (default 10), `CUBRID_MCP_MAX_ROW_COUNT_TABLES` to a positive integer (default 50), or `CUBRID_MCP_MAX_INLINE_BINARY_BYTES` to a nonnegative integer (default 256). Zero summarizes every nonempty binary value. Named connections use `CUBRID_<NAME>_MCP_*`; invalid values fail at startup. (#454)

### Tests

- Live tests check that a default read-only server refuses writes. The full weekly and release compatibility matrices remain in place, with routine main-branch integration on CUBRID 11.4. (#452, #453, #459)

**Contributors:** @yeongseon, @laozhej.

**First merged contributions:** @laozhej (#459).

## [0.6.0] - 2026-10-25

Contributors now get one verification result covering static checks, offline tests and a live CUBRID run.

### Upgrade notes

- `make verify` requires Docker. It runs `make check`, `make test` and then `make integration`, including with parallel make. An unavailable database or a fully skipped live suite fails verification. For the former offline workflow, run `make check test`. (#447)

### Added

- `test-results/verify/` records an aggregate summary and per-phase evidence, including failures and phases that did not run. (#450)

### Tests

- Named-connection validation tests check that an error identifies the prefixed variable. (#446)

**Contributors:** @yeongseon, @VeldanDev.

## [0.5.6] - 2026-10-25

Startup errors now identify the exact Boolean setting to correct, including the connection name in multi-database configurations.

### Fixed

- Invalid values for `CUBRID_MCP_READONLY`, `CUBRID_MCP_WRITE`, `CUBRID_MCP_AUDIT_LOG` and their named equivalents report the variable and accepted values. The accepted true and false aliases are unchanged. (#443)

### Documentation

- Contributor guidance clarifies how to review changes to SQL safety, write mode, auditing and protocol behavior. (#442)

**Contributors:** @yeongseon, @VeldanDev.

**First merged contributions:** @VeldanDev (#443).

## [0.5.5] - 2026-10-25

This maintenance release strengthens audit/connection error reporting and prevents common credential strings from leaking into integration-test reports. MCP tool outputs remain unchanged.

### Fixed

- **audit:** Raise `RuntimeError` when required audit loggers are missing, even under `python -O` (which removes assertions); normal audit behavior is unchanged ([#438](https://github.com/cubrid-lab/cubrid-mcp-server/pull/438), refs [#429](https://github.com/cubrid-lab/cubrid-mcp-server/issues/429)) by @yeongseon.

- **connection:** Log secondary close failures at WARNING with the connection name and exception type only, without driver error text that could expose connection details. Preserve the original first close error ([#439](https://github.com/cubrid-lab/cubrid-mcp-server/pull/439), refs [#431](https://github.com/cubrid-lab/cubrid-mcp-server/issues/431)) by @yeongseon.

### Security

- **test reports:** Redact URL passwords and common `password`/`token`/`secret` assignments or command options before storing `environment.json`. Masking is best-effort: forms such as `-p secret` are **not** detected; pass secrets through environment variables or CI secrets instead. Test commands, exit codes and report schema are unchanged ([#433](https://github.com/cubrid-lab/cubrid-mcp-server/pull/433), refs [#426](https://github.com/cubrid-lab/cubrid-mcp-server/issues/426)) by @yeongseon.

### Documentation

- **schema tools:** Document table-resolution and index/schema helpers without changing their APIs or outputs ([#440](https://github.com/cubrid-lab/cubrid-mcp-server/pull/440), refs [#432](https://github.com/cubrid-lab/cubrid-mcp-server/issues/432)) by @yeongseon.

### CI

- **release recovery:** Remove the obsolete `last-release-sha` override now that v0.5.4 is published; subsequent release candidates resume tag-based discovery ([#427](https://github.com/cubrid-lab/cubrid-mcp-server/pull/427), refs [#388](https://github.com/cubrid-lab/cubrid-mcp-server/issues/388)) by @yeongseon.

### Tests

- **quality gates:** Add regression tests for license metadata fallbacks and README translation-sync rules ([#423](https://github.com/cubrid-lab/cubrid-mcp-server/pull/423), [#422](https://github.com/cubrid-lab/cubrid-mcp-server/pull/422)) by @WilliamK112.

## [0.5.4] - 2026-10-24

Contributors can run reproducible CUBRID integration tests and inspect per-run results. Upgrade directly from 0.5.2. The 0.5.3 candidate failed cookbook verification and was never published. (#388, #424)

### Upgrade notes

- Install contributor tools with `make install` or `python -m pip install -e . --group dev` (pip 25.1+). The old `.[dev]` extra is gone. Runtime dependencies are unchanged. (#400)
- `make integration` requires Docker and Compose v2, starts its own CUBRID 11.4 `demodb` by default, ignores external database credentials and removes the run-owned service. Choose a free `CUBRID_TEST_PORT` (default 33000); `INTEGRATION_PORT` takes precedence. Use `make integration-local` for an existing database. (#380, #408)

### Changed

- `make check` now includes formatting, lint covers the whole repository, and offline tests enforce 95% coverage. `make test` and `make integration` write reports under `test-results/`. (#380, #409)
- Live verification fails when no test passes, checks default read-only rejection, and still attempts cleanup when saving diagnostics fails. (#407, #416)

**Contributors:** @yeongseon, @Enard52, @AuraFamerCode, @tyza66, @rahul05ranjan, @bh-official, @WilliamK112.

**First merged contributions:** @AuraFamerCode (#386), @tyza66 (#387), @rahul05ranjan (#389), @bh-official (#406), @WilliamK112 (#415).

## [0.5.2] - 2026-10-20

Serial discovery distinguishes a catalog-column rejection from connection failures; setup guidance and regression coverage improve.

### Fixed

- Retry alternate serial column spelling only on server rejection, propagate sanitized failures and invalidate results if the connection resets [#357](https://github.com/cubrid-lab/cubrid-mcp-server/pull/357) by @yeongseon.

### Documentation

- Correct Korean documentation typos and links [#320](https://github.com/cubrid-lab/cubrid-mcp-server/pull/320) by @Enard52 (first contribution 🎉).
- Add a read-only single-client walkthrough and mark main-branch documentation with its build commit [#356](https://github.com/cubrid-lab/cubrid-mcp-server/pull/356), [#358](https://github.com/cubrid-lab/cubrid-mcp-server/pull/358), [#359](https://github.com/cubrid-lab/cubrid-mcp-server/pull/359) by @yeongseon.
- Clarify human contributor access and review/release evidence requirements [#322](https://github.com/cubrid-lab/cubrid-mcp-server/pull/322), [#342](https://github.com/cubrid-lab/cubrid-mcp-server/pull/342), [#344](https://github.com/cubrid-lab/cubrid-mcp-server/pull/344), [#360](https://github.com/cubrid-lab/cubrid-mcp-server/pull/360) by @yeongseon.

### CI

- Require traceable review evidence, reject missing reviewer identities and ignore empty Copilot reply-only records [#341](https://github.com/cubrid-lab/cubrid-mcp-server/pull/341), [#347](https://github.com/cubrid-lab/cubrid-mcp-server/pull/347), [#349](https://github.com/cubrid-lab/cubrid-mcp-server/pull/349) by @yeongseon.
- Run site-notice checks and add offline agent-evaluation fixtures, redaction/cleanup tasks and summaries [#362](https://github.com/cubrid-lab/cubrid-mcp-server/pull/362), [#363](https://github.com/cubrid-lab/cubrid-mcp-server/pull/363), [#364](https://github.com/cubrid-lab/cubrid-mcp-server/pull/364), [#365](https://github.com/cubrid-lab/cubrid-mcp-server/pull/365), [#366](https://github.com/cubrid-lab/cubrid-mcp-server/pull/366) by @yeongseon.
- Update development and CI dependencies [#370](https://github.com/cubrid-lab/cubrid-mcp-server/pull/370), [#371](https://github.com/cubrid-lab/cubrid-mcp-server/pull/371), [#372](https://github.com/cubrid-lab/cubrid-mcp-server/pull/372) by Dependabot.

### Tests

- Cover empty hierarchy/index results and release extraction errors [#335](https://github.com/cubrid-lab/cubrid-mcp-server/pull/335), [#336](https://github.com/cubrid-lab/cubrid-mcp-server/pull/336), [#337](https://github.com/cubrid-lab/cubrid-mcp-server/pull/337), [#353](https://github.com/cubrid-lab/cubrid-mcp-server/pull/353) by @Enard52.
- Cover table filters and whitespace in named selectors [#368](https://github.com/cubrid-lab/cubrid-mcp-server/pull/368), [#367](https://github.com/cubrid-lab/cubrid-mcp-server/pull/367) by @Aaqibhafeezkhan (first contribution 🎉).
- Cover Boolean aliases, invalid values and named-connection isolation [#369](https://github.com/cubrid-lab/cubrid-mcp-server/pull/369), [#374](https://github.com/cubrid-lab/cubrid-mcp-server/pull/374) by @thymeed (first contribution 🎉).

## [0.5.1] - 2026-10-14

Owner-qualified table names are returned on CUBRID 11.2+; read-only SQL checks and result limits are strengthened.

### Upgrade notes

- Accept `owner.table` in schema and row-count responses; bare names still work when unambiguous or owned by the configured user. CUBRID 10.2/11.0 retain earlier naming [#307](https://github.com/cubrid-lab/cubrid-mcp-server/pull/307) by @yeongseon.
- Reject CALL, EVALUATE, KILL, counter writes and serial advances in `execute_query` even with its whitelist disabled; use `execute_write` for supported DML and `CURRENT_VALUE` for serial reads [#302](https://github.com/cubrid-lab/cubrid-mcp-server/pull/302), [#304](https://github.com/cubrid-lab/cubrid-mcp-server/pull/304), [#305](https://github.com/cubrid-lab/cubrid-mcp-server/pull/305) by @yeongseon.

### Removed

- Remove test-only AppContext and ConnectionRegistry helpers from production [#309](https://github.com/cubrid-lab/cubrid-mcp-server/pull/309) by @yeongseon.

### Fixed

- Report the package version in the MCP handshake and categorize audit statements with leading comments [#283](https://github.com/cubrid-lab/cubrid-mcp-server/pull/283), [#288](https://github.com/cubrid-lab/cubrid-mcp-server/pull/288) by @yeongseon.
- Cap the first result row and explain plans at the configured character budget [#306](https://github.com/cubrid-lab/cubrid-mcp-server/pull/306), [#308](https://github.com/cubrid-lab/cubrid-mcp-server/pull/308) by @yeongseon.

### Security

- Respect CUBRID quote/comment boundaries and reject ambiguous quoting and multiple statements; use doubled quotes for embedded quotes and least-privilege accounts [#302](https://github.com/cubrid-lab/cubrid-mcp-server/pull/302) by @yeongseon.

### Documentation

- Add per-tool JSON examples, record the demo from real MCP calls and refresh Korean README and project guidance [#285](https://github.com/cubrid-lab/cubrid-mcp-server/pull/285), [#287](https://github.com/cubrid-lab/cubrid-mcp-server/pull/287), [#289](https://github.com/cubrid-lab/cubrid-mcp-server/pull/289), [#293](https://github.com/cubrid-lab/cubrid-mcp-server/pull/293), [#316](https://github.com/cubrid-lab/cubrid-mcp-server/pull/316) by @yeongseon.
- Document release recovery when a candidate has no tag [#323](https://github.com/cubrid-lab/cubrid-mcp-server/pull/323) by @yeongseon.

### CI

- Restore the publisher workflow filename [#282](https://github.com/cubrid-lab/cubrid-mcp-server/pull/282) by @yeongseon.
- Update development and CI dependencies [#312](https://github.com/cubrid-lab/cubrid-mcp-server/pull/312), [#313](https://github.com/cubrid-lab/cubrid-mcp-server/pull/313), [#314](https://github.com/cubrid-lab/cubrid-mcp-server/pull/314), [#315](https://github.com/cubrid-lab/cubrid-mcp-server/pull/315) by Dependabot.

## [0.5.0] - 2026-10-12

This release changes the `table_row_counts` response, keeps `execute_query` read-only even when its whitelist is disabled, and requires Python 3.11 or later. Review the upgrade notes before updating MCP clients or write-enabled connections.

### Upgrade notes

- **`table_row_counts` result shape (#239)** — clients that read the result as a list must read `result["tables"]` instead, and check `truncated` after a call without `table_names`.
- **`EXPLAIN` in `execute_query` (#250)** — it never ran on CUBRID; use the `explain_query` tool for execution plans.
- **`execute_query` with `CUBRID_MCP_READONLY=0` (#235)** — clients that sent `INSERT`/`UPDATE`/`DELETE` through `execute_query` with the whitelist disabled must use `execute_write` (enable it with `CUBRID_MCP_WRITE=1`, or `CUBRID_<NAME>_MCP_WRITE=1` per connection). Those statements, `COMMIT`/`ROLLBACK`, `PREPARE`/`EXECUTE`/`DEALLOCATE`, `DO` and multi-statement input now fail before execution.
- **Python 3.10 users** must either upgrade to Python 3.11 or later, or stay on the last cubrid-mcp-server release that supports 3.10 together with a driver release compatible with 3.10. Newer pycubrid lines (1.10+) do not support Python 3.10, and this project does not imply otherwise.

### Added

- Five CUBRID reference resources and five prompts help clients explore an unfamiliar database, interpret plans, migrate MySQL queries, and generate CUBRID SQL. The server now provides dialect instructions when clients connect. (#163, @yeongseon)

### Changed

- With no table names, `table_row_counts` counts the first 50 user tables in name order and reports the total number available. An explicit list over 50 raises an error. Passing an empty list counts nothing. (#183, #252)

### Fixed

- Reads now end their transactions so later calls see fresh data and release locks. Broken cursors, failed rollbacks and failed trace cleanup discard the shared session. Reconnecting also refreshes the cached serial-column name. (#200, #246, #269)
- Composite primary keys preserve declared key order. Class hierarchy lookups resolve stored table names case-insensitively. Query plans accept SQL with leading comments. (#203, #252)
- Startup validates required host, user and database names, broker ports (1–65535), and positive finite query timeouts for default and named connections. Empty passwords remain valid. (#184, #193, #194)

### Security

- Read-only keyword checks supplement database privileges. Use a dedicated least-privilege account. The plan tool executes the supplied read under tracing and attempts a rollback during cleanup. Prompt arguments are marked as untrusted data. Connection and health-check errors hide database and host details from clients. (#248, #249, #252)

### Documentation

- Korean guides cover setup, tools, security, multiple connections and troubleshooting. The [detailed tagged changelog](https://github.com/cubrid-lab/cubrid-mcp-server/blob/v0.5.0/CHANGELOG.md) records additional documentation, release tooling and test changes. (#161, #273)

**Contributors:** @yeongseon, @Srikanthmadhan, @xuu33030 and @soyeladice-svg. First merged contributions came from @Srikanthmadhan (#183, empty table selections), @xuu33030 (#184, timeout validation) and @soyeladice-svg (#193, broker port validation).

## [0.4.0] - 2026-09-09

This release improves PyPI installation, documentation and release verification, and fixes `list_serials` on CUBRID 11.4. It does not introduce a new default write path.

### Added

- **Install and discover the server** — `uvx cubrid-mcp-server` and `pipx run cubrid-mcp-server` use the PyPI distribution; package metadata and README now expose the documentation and changelog, MCP Registry verification marker and Glama indexing information ([PR #145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145)) by @yeongseon.

- **Published documentation** — The MkDocs site includes quickstart, tools, read-only/write permissions, named connections and troubleshooting; the README also has a Korean translation ([PR #145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145)) by @yeongseon.

### Changed

- **Beta and dependency visibility** — The project status classifier is raised from Pre-Alpha to Beta and FastMCP latest is added to the upstream canary. The supported FastMCP package range remains `>=3.0,<4`; canary success is not a compatibility promise ([PR #145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145)) by @yeongseon.

### Fixed

- **CUBRID 11.4 serial metadata** — `list_serials` now adapts to the `db_serial.attr_name` column in CUBRID 11.4 (called `att_name` in older catalog versions), preserving the tool's response fields across tested versions ([PR #145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145)) by @yeongseon.

### Documentation

- **Licenses and authorship** — Added `THIRD_PARTY_LICENSES.md` and `NOTICE`, documented the CUBRID server's own license relationship separately from this client, and recorded the verified primary copyright holders ([PR #151](https://github.com/cubrid-lab/cubrid-mcp-server/pull/151), [PR #152](https://github.com/cubrid-lab/cubrid-mcp-server/pull/152)) by @yeongseon.

### CI

- **Broader real-database coverage** — Live integration checks now cover CUBRID 11.2 and 11.4; coverage results are also published to Codecov ([PR #148](https://github.com/cubrid-lab/cubrid-mcp-server/pull/148)) by @yeongseon; ([PR #147](https://github.com/cubrid-lab/cubrid-mcp-server/pull/147)) by @paikend.

**Contributors:** @yeongseon and @paikend.

## [0.3.1] - 2026-09-02

This patch fixes the targeting and permission checks of `execute_write` for named database connections and makes connection-specific audit and write settings work as intended. Users of v0.3.0 multi-database write mode should upgrade.

### Fixed

- **Named write target and permissions** — `execute_write(connection=...)` now uses the selected database instead of always using `default`; write permission is checked against the *selected* connection. The write tool is registered when any connection opts in. Each connection's `CUBRID_<NAME>_MCP_WRITE` and `CUBRID_<NAME>_MCP_AUDIT_LOG` settings take effect independently, and writes are included in audit logs ([#136](https://github.com/cubrid-lab/cubrid-mcp-server/issues/136), [#137](https://github.com/cubrid-lab/cubrid-mcp-server/issues/137), [PR #138](https://github.com/cubrid-lab/cubrid-mcp-server/pull/138)) by @yeongseon.

**Contributors:** @yeongseon.

## [0.3.0] - 2026-09-01

This release adds schema Resources, MCP Prompt templates, named database connections, redacted audit logging and an optional DML write tool. **Read-only mode remains the default.** Review the write-mode limitation below before enabling it.

### Upgrade notes

- **Named-connection write limitation in this version** — In v0.3.0 the new `execute_write` tool takes no `connection` argument: it always writes to the `default` connection and is registered and permitted only by the default `CUBRID_MCP_WRITE` setting. Each connection's `CUBRID_<NAME>_MCP_WRITE` and `CUBRID_<NAME>_MCP_AUDIT_LOG` settings are parsed but not applied, and writes are not recorded in the audit log. v0.3.1 adds the `connection` argument and per-connection write/audit settings; use v0.3.1 or later before relying on named-connection write isolation ([#136](https://github.com/cubrid-lab/cubrid-mcp-server/issues/136), [#137](https://github.com/cubrid-lab/cubrid-mcp-server/issues/137), [PR #133](https://github.com/cubrid-lab/cubrid-mcp-server/pull/133), [v0.3.1 fix](https://github.com/cubrid-lab/cubrid-mcp-server/pull/138)) by @yeongseon.

### Added

- **Schema MCP Resources** — `cubrid://schema` lists user tables and the `cubrid://schema/{table}` resource provides read-only column, key and index metadata ([PR #129](https://github.com/cubrid-lab/cubrid-mcp-server/pull/129)) by @yeongseon.

- **MCP Prompt templates** — `summarize_table`, `explain_query`, `inspect_schema` and `find_index_candidates` guide callers to existing tools; the prompts do not execute SQL ([PR #130](https://github.com/cubrid-lab/cubrid-mcp-server/pull/130)) by @yeongseon.

- **Named database connections** — `CUBRID_CONNECTIONS` and per-name settings add connection selection to the read tools while retaining the original `default` configuration ([PR #131](https://github.com/cubrid-lab/cubrid-mcp-server/pull/131)) by @yeongseon.

- **Opt-in redacted audit logs** — `CUBRID_MCP_AUDIT_LOG` records statement category, identifiers, timing and row counts to stderr without raw SQL, parameters or literal values ([PR #132](https://github.com/cubrid-lab/cubrid-mcp-server/pull/132)) by @yeongseon.

- **Optional DML tool** — `CUBRID_MCP_WRITE=1` enables `execute_write` for one atomic `INSERT`, `UPDATE` or `DELETE` statement. The tool is not registered by default; DDL and transaction-control statements are unsupported ([PR #133](https://github.com/cubrid-lab/cubrid-mcp-server/pull/133)) by @yeongseon.

### Changed

- **Stable lint rule selection** — Explicit Ruff rule selection prevents a tool update from unexpectedly expanding the required lint rules ([PR #90](https://github.com/cubrid-lab/cubrid-mcp-server/pull/90)) by @paikend.

### Security

- **Separate read and write paths** — `execute_query` continues to require read-only statements, and `execute_write` uses an opt-in DML-only whitelist. Use a database account with appropriate permissions; the v0.3.0 named-connection caveat above still applies ([PR #133](https://github.com/cubrid-lab/cubrid-mcp-server/pull/133)) by @yeongseon.

### Documentation

- **Contributor and project guides** — Added `ROADMAP.md` and repository-local `CONTRIBUTING.md` with development and CI instructions ([PR #121](https://github.com/cubrid-lab/cubrid-mcp-server/pull/121), [PR #122](https://github.com/cubrid-lab/cubrid-mcp-server/pull/122)) by @yeongseon.

**Contributors:** @yeongseon, @paikend and @SHIL0018. @SHIL0018 made a first merged contribution in #98, adding project guidance for LLM clients.

## [0.2.1] - 2026-08-06

This release strengthens read-only SQL validation, limits query output, improves per-connection lifecycle safety and packaging, and requires FastMCP 3.x. The database account's privileges remain the final protection against unintended writes.

### Upgrade notes

- **FastMCP 3.x and bounded query results** — FastMCP 2.x is no longer supported (`fastmcp>=3.0,<4`). `execute_query` now returns at most `CUBRID_MCP_MAX_ROWS` rows (default 1000), truncates oversized individual values and reports the actual returned row count; `table_row_counts` is limited to 50 tables per call (#35, #37, #38, #45, [PR #61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61)) by @yeongseon.

### Added

- **Typing and release metadata** — A `py.typed` marker exposes package type information. The version comes from the package, and the CI/publish checks include coverage, lowest-direct dependencies, version consistency and attestations (#50, #51, #54, #55, #56, [PR #61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61)) by @yeongseon.

### Changed

- **Catalog and row representations** — Schema, index and row-count tools reject unknown or system-only tables instead of silently returning an invalid result. Binary data is base64-encoded when small or summarized by byte count when large (#42, #43, #47, #48, [PR #61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61)) by @yeongseon.

- **Trace consistency** — `explain_query` keeps the connection locked for the full `SET TRACE` / `SHOW TRACE` sequence without consuming the user's result set (#44, [PR #61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61)) by @yeongseon.

### Fixed

- **Connection and configuration failures** — Missing/invalid configuration fails at startup; cached connections are closed before replacement, cursor use is serialized, passwords are excluded from config `repr()`, and error messages do not echo credentials. Logs go to stderr, keeping the stdio MCP protocol stream clean (#33, #34, #39, #41, #46, #57, [PR #61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61)) by @yeongseon.

- **Query explanation and truncated display** — The `explain_query` tool rejects a multiple-statement bypass, and truncated results retain at least one row when appropriate ([PR #29](https://github.com/cubrid-lab/cubrid-mcp-server/pull/29), [PR #30](https://github.com/cubrid-lab/cubrid-mcp-server/pull/30)) by @paikend.

### Security

- **No hidden write inside a read-only query** — The full SQL token stream is checked: a CTE containing `DELETE` and a `SELECT ... FOR UPDATE` are refused, not accepted merely because the input begins with an allowed keyword. `explain_query` remains read-only regardless of `CUBRID_MCP_READONLY`; use a database user with only the required privileges (#40, #59, [PR #61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61)) by @yeongseon.

### Documentation

- **Installation and permissions** — The README describes source installation alongside PyPI entry points, and `SECURITY.md` gives correct per-table CUBRID GRANT syntax (#36, #49, [PR #61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61)) by @yeongseon.

### Tests

- **Safety and renderer regressions** — Added edge-case tests for SQL safety, row rendering, values and identifier quoting; pytest now continues to report the full failure surface instead of stopping after 25 failures ([PR #31](https://github.com/cubrid-lab/cubrid-mcp-server/pull/31), #60, [PR #61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61)) by @paikend and @yeongseon.

**Contributors:** @paikend and @yeongseon. @yeongseon made a first merged contribution in #61.

**Full Changelog**: https://github.com/cubrid-lab/cubrid-mcp-server/compare/v0.1.0...v0.2.1

## [0.2.0] - 2026-05-15

> Note: there is no `v0.2.0` git tag for this release; the published history is `v0.1.0`, `v0.2.1`, `v0.3.0`, `v0.3.1`, `v0.4.0`. The tag was not created retroactively.

### Security
- `explain_query` now rejects multi-statement input as defense in depth, closing a bypass where input like `SELECT 1; DROP TABLE users` cleared the SELECT/WITH gate. (#29)

### Changed
- Raised `pycubrid` minimum from `>=1.0` to `>=1.4,<2` to pull in upstream bug fixes from the 1.x line. Setups pinned to older `pycubrid` releases will need to upgrade. (#28)
- `_render_rows` now always emits at least one row when truncating; previously a single oversized first row produced an empty `rows` list with `truncated: true`. (#30)
- `cubrid_mcp_server.__version__` is now in sync with `pyproject.toml` (was stuck at `0.0.1`).
  Note: this sync landed in the 0.2.0 source but the originally published 0.2.0 metadata may still reflect the old value; from `0.2.1` onward the version is derived dynamically to prevent drift. (#58)

### Added
- Edge-case test coverage across `safety`, `_render_rows`, `_coerce`, `explain_query` keyword acceptance, and `_quote_ident` escaping. (#31)

## [0.1.0] - 2026-04-13

This first release provides ten MCP tools for inspecting CUBRID tables, schema, indexes, sequences and query results. It includes the initial four-tool implementation and six additional tools merged before the v0.1.0 tag; all database access is read-only by default.

### Added

- **Ten inspection tools** — `all_table_names`, `filter_table_names`, `schema_definitions`, `describe_table`, `list_indexes`, `explain_query`, `table_row_counts`, `list_serials`, `list_class_hierarchy` and `execute_query` are present in the tagged server ([PR #14](https://github.com/cubrid-lab/cubrid-mcp-server/pull/14), [PR #27](https://github.com/cubrid-lab/cubrid-mcp-server/pull/27)) by @paikend.

- **Connection and setup** — Environment-based CUBRID configuration, a connection wrapper with reconnection handling, and the client setup guide are included ([PR #25](https://github.com/cubrid-lab/cubrid-mcp-server/pull/25)) by @paikend.

### Security

- **Read-only default** — The SQL safety checker limits the default query path, and the security guide recommends using a database account without write permissions; this is not a promise that every CUBRID configuration has been tested ([PR #12](https://github.com/cubrid-lab/cubrid-mcp-server/pull/12), [PR #15](https://github.com/cubrid-lab/cubrid-mcp-server/pull/15)) by @paikend.

**Contributors:** @paikend (#1) made the first merged contribution.
