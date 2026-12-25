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

Serial discovery now distinguishes a missing catalog column from a connection failure, so callers can tell when to retry.

### Fixed

- `list_serials` retries the alternate catalog spelling only for a server rejection. Timeouts and other failures propagate as sanitized errors. A connection reset during the probe invalidates the result; retry the request to probe the new connection. (#357)

### Documentation

- English and Korean quick starts walk through a read-only lab with one client. The site identifies its main-branch build and directs users to tagged docs for published versions. (#356, #358, #359)

### Tests

- Offline evaluation fixtures cover redaction and trace cleanup. Regression tests cover empty schema results, table filtering, Boolean inputs and named-connection isolation. (#335, #353, #364, #365, #368, #369, #374)

**Contributors:** @Enard52, @yeongseon, @Aaqibhafeezkhan, @thymeed.

**First merged contributions:** @Enard52 (#320), @Aaqibhafeezkhan (#368), @thymeed (#369).

## [0.5.1] - 2026-10-14

Clients on CUBRID 11.2 and later now receive owner-qualified table names. Read-only checks cover additional statements with side effects.

### Upgrade notes

- Accept `owner.table` in schema and row-count responses. Bare inputs still work when unambiguous or owned by the configured user. CUBRID 10.2 and 11.0 retain their earlier naming behavior. (#307)
- `execute_query` rejects CALL, EVALUATE, KILL, counter writes and serial advances with the whitelist disabled. Use `execute_write` for supported DML and `CURRENT_VALUE` for serial reads. Use a least-privilege database account. (#302, #304, #305)

### Removed

- Test-only `AppContext.single()` and `ConnectionRegistry.names` helpers were removed from the package. (#309)

### Fixed

- The MCP handshake reports the package version. Audit categories handle leading SQL comments. Query results, including the first row, and execution plans respect the configured character budget. (#283, #288, #306, #308)

### Security

- SQL checks follow CUBRID comment and quote boundaries and reject ambiguous quotes and multiple statements. Use doubled quote characters for embedded quotes. (#302)

### Documentation

- Tool response examples and the README demo now show real MCP calls. (#285, #287)

**Contributors:** @yeongseon.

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

Improve package installation, documentation and release verification, and fix serial discovery on CUBRID 11.4.

### Added

- Publish PyPI entry points (`uvx` and `pipx`), MCP Registry/Glama metadata and a documentation site with Korean README [#145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145) by @yeongseon.

### Changed

- Raise the project classifier to Beta and test latest FastMCP in the canary; supported FastMCP remains `>=3.0,<4` [#145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145) by @yeongseon.

### Fixed

- Adapt `list_serials` to CUBRID 11.4's `attr_name` column without changing response fields [#145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145) by @yeongseon.

### Documentation

- Add license inventory and NOTICE, clarify the CUBRID server license relationship and record verified copyright holders [#151](https://github.com/cubrid-lab/cubrid-mcp-server/pull/151), [#152](https://github.com/cubrid-lab/cubrid-mcp-server/pull/152) by @yeongseon.

### CI

- Create GitHub Releases from CHANGELOG and expand real CUBRID integration to 11.2 and 11.4 [#141](https://github.com/cubrid-lab/cubrid-mcp-server/pull/141), [#148](https://github.com/cubrid-lab/cubrid-mcp-server/pull/148) by @yeongseon.
- Publish coverage to Codecov [#147](https://github.com/cubrid-lab/cubrid-mcp-server/pull/147) by @paikend.
- Update Ruff [#142](https://github.com/cubrid-lab/cubrid-mcp-server/pull/142) by Dependabot.

## [0.3.1] - 2026-09-02

Fix named-connection write targeting and permission checks. Users of v0.3.0 multi-database write mode should upgrade.

### Fixed

- Route `execute_write(connection=...)` to the selected database and check that connection's permission; register the tool when any connection opts in and apply per-connection write/audit settings, including write audit records [#138](https://github.com/cubrid-lab/cubrid-mcp-server/pull/138) by @yeongseon.

### CI

- Build and verify once before PyPI deployment [#139](https://github.com/cubrid-lab/cubrid-mcp-server/pull/139) by @yeongseon.
- Update Dependabot metadata action [#134](https://github.com/cubrid-lab/cubrid-mcp-server/pull/134) by Dependabot.

## [0.3.0] - 2026-09-01

Add MCP schema resources, prompts, named read connections, opt-in audit logging and an optional DML tool. Read-only remains the default.

### Upgrade notes

- In v0.3.0, `execute_write` has no `connection` argument: it always targets `default`, and only the default write flag controls registration and permission. Named write/audit settings are parsed but not applied, and writes are not audited. Upgrade to v0.3.1 for named write isolation ([fix #138](https://github.com/cubrid-lab/cubrid-mcp-server/pull/138)) [#133](https://github.com/cubrid-lab/cubrid-mcp-server/pull/133) by @yeongseon.
- Change the project license from Apache-2.0 to MIT [#80](https://github.com/cubrid-lab/cubrid-mcp-server/pull/80) by @yeongseon.

### Added

- Expose `cubrid://schema` and `cubrid://schema/{table}` resources [#129](https://github.com/cubrid-lab/cubrid-mcp-server/pull/129) by @yeongseon.
- Add four MCP prompts for table summaries, plans, schema inspection and index candidates; prompts do not execute SQL [#130](https://github.com/cubrid-lab/cubrid-mcp-server/pull/130) by @yeongseon.
- Add named database connections with `CUBRID_CONNECTIONS` and per-name read configuration [#131](https://github.com/cubrid-lab/cubrid-mcp-server/pull/131) by @yeongseon.
- Add opt-in redacted stderr audit records for query category, identifiers, timing and row counts [#132](https://github.com/cubrid-lab/cubrid-mcp-server/pull/132) by @yeongseon.
- Add optional atomic `execute_write` for INSERT, UPDATE and DELETE; no default registration, DDL or transaction-control support. Use a database account with appropriate permissions [#133](https://github.com/cubrid-lab/cubrid-mcp-server/pull/133) by @yeongseon.
- Add `health_check` and lazy connection recovery [#113](https://github.com/cubrid-lab/cubrid-mcp-server/pull/113) by @yeongseon.

### Fixed

- Enforce socket read timeouts and sanitize client errors [#108](https://github.com/cubrid-lab/cubrid-mcp-server/pull/108), [#114](https://github.com/cubrid-lab/cubrid-mcp-server/pull/114) by @yeongseon.
- Fix duplicate server startup blocks that broke CI [#89](https://github.com/cubrid-lab/cubrid-mcp-server/pull/89) by @paikend.

### Security

- Strip SQL comments before validation, pin sqlparse below 1, limit SQL length, configure query timeouts and clean up connections on exit [#77](https://github.com/cubrid-lab/cubrid-mcp-server/pull/77), [#86](https://github.com/cubrid-lab/cubrid-mcp-server/pull/86) by @yeongseon.

### Documentation

- Document the LLM threat model and connection concurrency model [#78](https://github.com/cubrid-lab/cubrid-mcp-server/pull/78), [#110](https://github.com/cubrid-lab/cubrid-mcp-server/pull/110) by @yeongseon.
- Add LLM-facing project guidance [#98](https://github.com/cubrid-lab/cubrid-mcp-server/pull/98) by @SHIL0018 (first contribution 🎉).
- Add contributor and roadmap guides and an independence notice [#121](https://github.com/cubrid-lab/cubrid-mcp-server/pull/121), [#122](https://github.com/cubrid-lab/cubrid-mcp-server/pull/122), [#128](https://github.com/cubrid-lab/cubrid-mcp-server/pull/128) by @yeongseon.

### CI

- Add Makefile targets, CodeQL, upstream canaries, cookbook verification and review/documentation guards [#64](https://github.com/cubrid-lab/cubrid-mcp-server/pull/64), [#66](https://github.com/cubrid-lab/cubrid-mcp-server/pull/66), [#67](https://github.com/cubrid-lab/cubrid-mcp-server/pull/67), [#79](https://github.com/cubrid-lab/cubrid-mcp-server/pull/79), [#85](https://github.com/cubrid-lab/cubrid-mcp-server/pull/85), [#97](https://github.com/cubrid-lab/cubrid-mcp-server/pull/97), [#116](https://github.com/cubrid-lab/cubrid-mcp-server/pull/116), [#119](https://github.com/cubrid-lab/cubrid-mcp-server/pull/119), [#120](https://github.com/cubrid-lab/cubrid-mcp-server/pull/120) by @yeongseon.
- Pin Ruff lint rules [#90](https://github.com/cubrid-lab/cubrid-mcp-server/pull/90) by @paikend.
- Update development dependencies and CI actions [#68](https://github.com/cubrid-lab/cubrid-mcp-server/pull/68), [#69](https://github.com/cubrid-lab/cubrid-mcp-server/pull/69), [#70](https://github.com/cubrid-lab/cubrid-mcp-server/pull/70), [#71](https://github.com/cubrid-lab/cubrid-mcp-server/pull/71), [#72](https://github.com/cubrid-lab/cubrid-mcp-server/pull/72), [#92](https://github.com/cubrid-lab/cubrid-mcp-server/pull/92), [#99](https://github.com/cubrid-lab/cubrid-mcp-server/pull/99), [#117](https://github.com/cubrid-lab/cubrid-mcp-server/pull/117), [#118](https://github.com/cubrid-lab/cubrid-mcp-server/pull/118), [#135](https://github.com/cubrid-lab/cubrid-mcp-server/pull/135) by Dependabot.

### Tests

- Cover read-only SQL checker edge cases [#109](https://github.com/cubrid-lab/cubrid-mcp-server/pull/109) by @yeongseon.

## [0.2.1] - 2026-08-06

This release strengthens read-only SQL checks, bounds query results, improves connection lifecycle and requires FastMCP 3.x.

### Upgrade notes

- Require `fastmcp>=3.0,<4` and limit query results to `CUBRID_MCP_MAX_ROWS` rows (default 1000), truncate oversized individual values, and cap row counts at 50 tables per call [#61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61) by @yeongseon (first contribution 🎉).
- Require `pycubrid>=1.4,<2` for upstream driver fixes [#28](https://github.com/cubrid-lab/cubrid-mcp-server/pull/28) by @paikend.

### Added

- Add typed-package metadata and release verification including coverage, dependency floors, version consistency and attestations [#61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61) by @yeongseon.

### Changed

- Validate user-table names, encode small binary values as base64, summarize large values and serialize the full trace lifecycle [#61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61) by @yeongseon.

### Fixed

- Validate startup configuration, close stale connections, serialize cursor access and keep credentials out of client errors and logs [#61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61) by @yeongseon.
- Keep at least one row when truncating oversized results [#30](https://github.com/cubrid-lab/cubrid-mcp-server/pull/30) by @paikend.

### Security

- Reject multi-statement input in `explain_query` [#29](https://github.com/cubrid-lab/cubrid-mcp-server/pull/29) by @paikend.
- Reject write CTEs and `SELECT ... FOR UPDATE`, keep `explain_query` read-only regardless of the whitelist setting, and document least-privilege GRANT syntax. Database privileges remain the final protection against unintended writes [#61](https://github.com/cubrid-lab/cubrid-mcp-server/pull/61) by @yeongseon.

### Tests

- Cover SQL safety, renderers, coercion, explain acceptance and identifier escaping [#31](https://github.com/cubrid-lab/cubrid-mcp-server/pull/31) by @paikend.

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

The first release provides ten MCP tools for inspecting CUBRID tables, schema, indexes, serials and query results; database access is read-only by default.

### Added

- Add the project license and initial package setup [#1](https://github.com/cubrid-lab/cubrid-mcp-server/pull/1), [#10](https://github.com/cubrid-lab/cubrid-mcp-server/pull/10) by @paikend (first contribution 🎉).
- Configure CUBRID using environment variables and reconnect through the database wrapper [#11](https://github.com/cubrid-lab/cubrid-mcp-server/pull/11), [#13](https://github.com/cubrid-lab/cubrid-mcp-server/pull/13), [#19](https://github.com/cubrid-lab/cubrid-mcp-server/pull/19), [#25](https://github.com/cubrid-lab/cubrid-mcp-server/pull/25) by @paikend.
- Provide ten inspection tools, including table discovery, schema, indexes, plans, row counts, serials, hierarchy and queries [#14](https://github.com/cubrid-lab/cubrid-mcp-server/pull/14), [#27](https://github.com/cubrid-lab/cubrid-mcp-server/pull/27) by @paikend.
- Use FastMCP and align package version metadata [#17](https://github.com/cubrid-lab/cubrid-mcp-server/pull/17), [#18](https://github.com/cubrid-lab/cubrid-mcp-server/pull/18) by @paikend.

### Security

- Enforce the read-only query path and recommend a least-privilege database account [#12](https://github.com/cubrid-lab/cubrid-mcp-server/pull/12), [#15](https://github.com/cubrid-lab/cubrid-mcp-server/pull/15) by @paikend.

### CI

- Add lint, test, live integration and PyPI publication workflows [#16](https://github.com/cubrid-lab/cubrid-mcp-server/pull/16), [#25](https://github.com/cubrid-lab/cubrid-mcp-server/pull/25) by @paikend.
