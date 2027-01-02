# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- MCP clients can now distinguish read-only tools from `execute_write`, which can modify or delete rows. [#725](https://github.com/cubrid-lab/cubrid-mcp-server/issues/725)
- Name the connection in every audit record, so a log line shows which database a statement ran on. [#694](https://github.com/cubrid-lab/cubrid-mcp-server/pull/694) by @yeongseon.

### Deprecated

- **`migrate_from_mysql` prompt (#555)** — it still works, but it will be removed in a later release, because this server supports CUBRID SQL only. Use the `write_cubrid_sql` prompt and describe what the statement should do. Tools and SQL checks are unchanged. [#699](https://github.com/cubrid-lab/cubrid-mcp-server/pull/699) by @yeongseon.

### Fixed

- **Client setup keeps the database password out of shared files (#484)** — the Claude Code and Cursor examples refer to `${CUBRID_PASSWORD}` or use a file in your home directory. ([#692](https://github.com/cubrid-lab/cubrid-mcp-server/pull/692)) by @yeongseon
- **Audit logging no longer scans SQL rejected for its length (#603)** — `execute_query`, `execute_write` and `explain_query` audited a request before the `CUBRID_MCP_MAX_SQL_LENGTH` check, and the error record then ran the SQL lexer over the whole oversized text twice (category and table names). A rejection for length now emits the same single `error` record with `error_type: ValueError` and the numeric `sql_length`, but `category` is `null` and `identifiers` is empty, and the text is not scanned. The client message, the per-connection limit, `explain_query` measuring the cleaned statement and every other audit field are unchanged.
- Record the table an `INSERT INTO` or `UPDATE` writes to in the audit log's `identifiers`. A double-quoted target is left out, because it can be a string literal (`ansi_quotes=no`). A table name that can't be read in full is now dropped, after `FROM` and `JOIN` too, instead of being cut short or replaced by the next word. [#678](https://github.com/cubrid-lab/cubrid-mcp-server/pull/678) by @noahkhomer18.

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- **Startup errors for named connections (#705)** — the English and Korean guides explain duplicate names and how to distinguish an unset password from an empty one in a disposable local lab. [#706](https://github.com/cubrid-lab/cubrid-mcp-server/pull/706) by @Sinan2114.
- **Skipped versions explained:** the changelog now says that 0.2.0 was never released and that 0.4.0 is the first version on PyPI. [#697](https://github.com/cubrid-lab/cubrid-mcp-server/pull/697) by @yeongseon.
- **One path to get help (#481)** — the README, in English and Korean, has a Getting Help section that leads to the Quick Start's failure table, Troubleshooting and `SUPPORT.md`. `SUPPORT.md` now starts with those pages, has a route for questions and says what to leave out of a public issue. [#693](https://github.com/cubrid-lab/cubrid-mcp-server/pull/693) by @yeongseon.
- Clarify that `table_row_counts` returns exact counts that can be expensive on large tables, and recommend requesting a few tables at a time (#578).
- **Tool-choice guide no longer promises that its tools only read** — the "Which tool to use first" paragraph in `docs/TOOLS.md` and `docs/ko/TOOLS.md` said every listed tool only reads from the database. It now says the tools are intended for reads, that a least-privilege, read-only database account is the primary control and that the SQL keyword check is a guardrail, not a security boundary. It also notes that a `SELECT`-only grant does not stop `INCR`, `DECR` or serial advances, which the server rejects, and links to the Security Model as the rest of the reference already does. Documentation only; tools and checks are unchanged. Follow-up to [#649](https://github.com/cubrid-lab/cubrid-mcp-server/pull/649).
- **Optional locked contributor setup with uv (#672):** a committed `uv.lock`, written with uv 0.12.17 (the version CI pins), lets contributors on Linux and macOS install the same development tool versions. `CONTRIBUTING.md` says how to install from it, check it and refresh it. The pip and Windows setups, CI and the published package are unchanged.

### CI

- **Retired release tools removed:** the offline release preparer that Release Please replaced (#254) and the footer-only Release editor, a workflow with write access that ran on push. The guarded single-Release repair script stays. [#696](https://github.com/cubrid-lab/cubrid-mcp-server/pull/696) by @yeongseon.
- **Release-note length and credit gate (#661):** `make release-check` now rejects a candidate whose introduction exceeds 300 visible characters, whose entry exceeds 350 or whose published body, with its compare link, exceeds 6,000. Every entry needs a linked local PR, every entry outside `Upgrade notes` needs an inline byline, and detached contributor lists are refused. Link destinations are not counted, and 0.8.0 and older are not checked.
- **Repeated release notes are refused (#564):** `make release-check` now fails when two entries under one heading credit the same PR, so a curated and a reworded entry are not both published. `Upgrade notes` may still list several steps for one PR. [#703](https://github.com/cubrid-lab/cubrid-mcp-server/pull/703) by @yeongseon.
- **Release drafts reach the release PR (#564):** Prepare release no longer fails on every push while a candidate's notes are not curated yet. It adds the draft to the release PR and warns about what is left, and `ci-gate` refuses to merge the PR until the notes are curated. [#704](https://github.com/cubrid-lab/cubrid-mcp-server/pull/704) by @yeongseon.

### Tests

- Remove duplicate SQL-safety, `explain_query` and connection-cleanup tests, and share one test config and one trace fake. No distinct check is lost. [#698](https://github.com/cubrid-lab/cubrid-mcp-server/pull/698) by @yeongseon.

## [0.8.1] - 2026-12-07

This patch improves query result reliability, row fetching and error redaction, and updates setup guidance and release tooling.

### Changed

- Fetch only the rows needed plus one lookahead when `CUBRID_MCP_MAX_ROWS` is small. [#625](https://github.com/cubrid-lab/cubrid-mcp-server/pull/625) by @surendraSinghKamboj (first contribution 🎉).
- Reuse counts for duplicate table names within one `table_row_counts` call, preserving response order and owner distinctions. [#630](https://github.com/cubrid-lab/cubrid-mcp-server/pull/630) by @surendraSinghKamboj.

### Fixed

- Replace unknown or ambiguous table names longer than 128 characters with a length-only marker. [#652](https://github.com/cubrid-lab/cubrid-mcp-server/pull/652) by @ZYZ666-RGB (first contribution 🎉).
- Serialize non-finite query floats as `"NaN"`, `"Infinity"` or `"-Infinity"` instead of failing the result. [#642](https://github.com/cubrid-lab/cubrid-mcp-server/pull/642) by @surendraSinghKamboj.
- Omit invalid Cobertura coverage rates without changing test outcomes. [#644](https://github.com/cubrid-lab/cubrid-mcp-server/pull/644) by @TEHILLA-O (first contribution 🎉).
- Preserve the published demo GIF if rendering fails or is interrupted. [#647](https://github.com/cubrid-lab/cubrid-mcp-server/pull/647) by @sarankumar1325.
- Exclude incomplete tests from the sdist and include the license inventory in both distributions. [#548](https://github.com/cubrid-lab/cubrid-mcp-server/pull/548) by @sarankumar1325.
- Report failed test commands as `FAIL` even when the JUnit report is empty. [#637](https://github.com/cubrid-lab/cubrid-mcp-server/pull/637) by @maoji-y (first contribution 🎉).
- Abort the demo if unsafe SQL is accepted or its result is malformed. [#593](https://github.com/cubrid-lab/cubrid-mcp-server/pull/593) by @Fangwenky (first contribution 🎉).

### Performance

- Avoid an extra buffer copy when summarizing oversized binary values. [#638](https://github.com/cubrid-lab/cubrid-mcp-server/pull/638) by @ywxy12138 (first contribution 🎉).

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Document the CUBRID Lab Python ecosystem's 2026 Open Source Developer Contest Bronze Award. [#650](https://github.com/cubrid-lab/cubrid-mcp-server/pull/650) by @yeongseon.
- Clarify that `CUBRID_MCP_MAX_CHARS` excludes JSON escaping and the response envelope. [#653](https://github.com/cubrid-lab/cubrid-mcp-server/pull/653) by @ZYZ666-RGB.
- Fix README links and images on PyPI. [#554](https://github.com/cubrid-lab/cubrid-mcp-server/pull/554) by @arpanjot-coding (first contribution 🎉).
- Distinguish the documentation's write-enabled DBA fixture from recommended read-only accounts. [#628](https://github.com/cubrid-lab/cubrid-mcp-server/pull/628) by @ZYZ666-RGB.
- Document Quick Start requirements: Python 3.11+, CUBRID 10.2–11.4, and uv or pipx for the respective launch commands. [#551](https://github.com/cubrid-lab/cubrid-mcp-server/pull/551) by @sarankumar1325.
- Document Claude Desktop log locations and warn that logs can contain SQL. [#552](https://github.com/cubrid-lab/cubrid-mcp-server/pull/552) by @sarankumar1325.
- Add Windows Claude Desktop and virtual-environment setup guidance. [#553](https://github.com/cubrid-lab/cubrid-mcp-server/pull/553) by @sarankumar1325.
- Add tool-selection guidance, including default read-only and opt-in write mode. [#649](https://github.com/cubrid-lab/cubrid-mcp-server/pull/649) by @kurodo-ai (first contribution 🎉).
- Add a question form, help and private security-reporting links, and standardize the triage label. [#570](https://github.com/cubrid-lab/cubrid-mcp-server/pull/570) by @CloudCorpRecords (first contribution 🎉).
- Add Windows PowerShell contributor setup and clarify POSIX-only full-suite requirements and Linux-only CI. [#648](https://github.com/cubrid-lab/cubrid-mcp-server/pull/648) by @kurodo-ai.
- Clarify contributor handoff and release review procedures; add an Improvement Idea form. [#528](https://github.com/cubrid-lab/cubrid-mcp-server/pull/528), [#542](https://github.com/cubrid-lab/cubrid-mcp-server/pull/542), [#544](https://github.com/cubrid-lab/cubrid-mcp-server/pull/544), [#556](https://github.com/cubrid-lab/cubrid-mcp-server/pull/556), [#557](https://github.com/cubrid-lab/cubrid-mcp-server/pull/557), [#550](https://github.com/cubrid-lab/cubrid-mcp-server/pull/550), [#595](https://github.com/cubrid-lab/cubrid-mcp-server/pull/595) by @yeongseon.
- Correct historical changelog tool counts, upgrade notes, comparison links and credits without editing published bodies. [#532](https://github.com/cubrid-lab/cubrid-mcp-server/pull/532), [#568](https://github.com/cubrid-lab/cubrid-mcp-server/pull/568), [#569](https://github.com/cubrid-lab/cubrid-mcp-server/pull/569), [#626](https://github.com/cubrid-lab/cubrid-mcp-server/pull/626), [#632](https://github.com/cubrid-lab/cubrid-mcp-server/pull/632), [#633](https://github.com/cubrid-lab/cubrid-mcp-server/pull/633), [#634](https://github.com/cubrid-lab/cubrid-mcp-server/pull/634), [#635](https://github.com/cubrid-lab/cubrid-mcp-server/pull/635), [#646](https://github.com/cubrid-lab/cubrid-mcp-server/pull/646) by @yeongseon.

### CI

- Allow Dependabot PR bodies to quote upstream closure links without weakening other reference checks. [#624](https://github.com/cubrid-lab/cubrid-mcp-server/pull/624) by @paikend.
- Standardize the package publication workflow, job and production environment. [#611](https://github.com/cubrid-lab/cubrid-mcp-server/issues/611), [#613](https://github.com/cubrid-lab/cubrid-mcp-server/pull/613) by @yeongseon.
- Allow consistent full-SHA setup-uv upgrades without changing the pin-consistency test. [#567](https://github.com/cubrid-lab/cubrid-mcp-server/pull/567) by @sarankumar1325.
- Deduplicate curated and generated release entries sharing an issue or PR reference. [#549](https://github.com/cubrid-lab/cubrid-mcp-server/pull/549) by @sarankumar1325.
- Reject DTD and entity declarations in test-report XML across encodings. [#589](https://github.com/cubrid-lab/cubrid-mcp-server/pull/589) by @techkayacodes (first contribution 🎉).
- Require Korean README translation updates again, with the existing maintainer exception. [#525](https://github.com/cubrid-lab/cubrid-mcp-server/pull/525), [#527](https://github.com/cubrid-lab/cubrid-mcp-server/pull/527) by @yeongseon.
- Restrict historical release synchronization to upstream `main`. [#533](https://github.com/cubrid-lab/cubrid-mcp-server/pull/533) by @yeongseon.
- Require Dependabot authorship for auto-merge and scope write permissions to the job. [#566](https://github.com/cubrid-lab/cubrid-mcp-server/pull/566) by @paikend.
- Reject uncurated release candidates and add guarded, dry-run-first historical body repair. [#565](https://github.com/cubrid-lab/cubrid-mcp-server/pull/565), [#581](https://github.com/cubrid-lab/cubrid-mcp-server/pull/581) by @yeongseon.

### Tests

- Check that the Korean reference documents every registered MCP tool. [#627](https://github.com/cubrid-lab/cubrid-mcp-server/pull/627) by @ZYZ666-RGB.
- Verify registry manifest and package versions match. [#591](https://github.com/cubrid-lab/cubrid-mcp-server/pull/591) by @Dio77799 (first contribution 🎉).
- Verify every tool schema exposes the optional `connection` selector. [#592](https://github.com/cubrid-lab/cubrid-mcp-server/pull/592) by @Dio77799.
- Verify redacted audit output follows the selected connection. [#610](https://github.com/cubrid-lab/cubrid-mcp-server/pull/610) by @pear1-pea (first contribution 🎉).
- Validate JSON examples in English and Korean documentation. [#629](https://github.com/cubrid-lab/cubrid-mcp-server/pull/629), [#631](https://github.com/cubrid-lab/cubrid-mcp-server/pull/631) by @pallantipranathi-max (first contribution 🎉).
- Verify `cubrid://schema` remains on the default connection. [#651](https://github.com/cubrid-lab/cubrid-mcp-server/pull/651) by @noahkhomer18 (first contribution 🎉).

## [0.8.0] - 2026-11-05

This release improves CLI usability, setup and security documentation, and build and test reliability.

### Added

- Support `--help` and `--version` before database configuration, keeping stdout available for MCP; unknown arguments exit with status 2. [#496](https://github.com/cubrid-lab/cubrid-mcp-server/pull/496) by @Oscar-Williams (first contribution 🎉).

### Fixed

- Require setuptools 77+ for source builds using SPDX license metadata. [#512](https://github.com/cubrid-lab/cubrid-mcp-server/pull/512) by @kcncb.
- Check both sides of renamed files for translation synchronization. [#468](https://github.com/cubrid-lab/cubrid-mcp-server/pull/468) by @Muhtasim-Munif-Fahim (first contribution 🎉).

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Correct the documented SQLAlchemy compatibility range. [#508](https://github.com/cubrid-lab/cubrid-mcp-server/pull/508) by @sarankumar1325 (first contribution 🎉).
- Complete the Korean multi-connection configuration example. [#509](https://github.com/cubrid-lab/cubrid-mcp-server/pull/509) by @sarankumar1325.
- Use literal troubleshooting errors and recommend least-privilege accounts instead of enabling writes. [#510](https://github.com/cubrid-lab/cubrid-mcp-server/pull/510), [#511](https://github.com/cubrid-lab/cubrid-mcp-server/pull/511) by @sarankumar1325.
- Clarify that write auditing requires opt-in and add stable Security Model anchors. [#514](https://github.com/cubrid-lab/cubrid-mcp-server/pull/514), [#515](https://github.com/cubrid-lab/cubrid-mcp-server/pull/515) by @sarankumar1325.
- Improve bug-report diagnostic prompts and title examples. [#493](https://github.com/cubrid-lab/cubrid-mcp-server/pull/493) by @Ai-Siiii (first contribution 🎉).
- Align README icons and site colors with the CUBRID Python branding. [#495](https://github.com/cubrid-lab/cubrid-mcp-server/pull/495), [#498](https://github.com/cubrid-lab/cubrid-mcp-server/pull/498) by @yeongseon.
- Clarify contributor guidance for readable communication and comments. [#458](https://github.com/cubrid-lab/cubrid-mcp-server/pull/458) by @yeongseon.

### CI

- Update development dependencies and pinned CI actions. [#517](https://github.com/cubrid-lab/cubrid-mcp-server/pull/517), [#518](https://github.com/cubrid-lab/cubrid-mcp-server/pull/518), [#519](https://github.com/cubrid-lab/cubrid-mcp-server/pull/519), [#520](https://github.com/cubrid-lab/cubrid-mcp-server/pull/520), [#521](https://github.com/cubrid-lab/cubrid-mcp-server/pull/521) by Dependabot.

### Tests

- Cover Docker exit-status and timeout handling. [#471](https://github.com/cubrid-lab/cubrid-mcp-server/pull/471) by @OpenDeernet (first contribution 🎉).
- Check README optional settings against configuration defaults. [#474](https://github.com/cubrid-lab/cubrid-mcp-server/pull/474) by @kcncb (first contribution 🎉).
- Verify unknown tables are rejected before schema metadata queries. [#464](https://github.com/cubrid-lab/cubrid-mcp-server/pull/464) by @Ochibueze474 (first contribution 🎉).
- Cover malformed PyPI duplicate-guard metadata. [#497](https://github.com/cubrid-lab/cubrid-mcp-server/pull/497) by @inmassat (first contribution 🎉).
- Cover invalid manifest versions in the release-label reconciler. [#499](https://github.com/cubrid-lab/cubrid-mcp-server/pull/499) by @Dikshant-Neupane (first contribution 🎉).
- Cover malformed SHA-256 maps in release summaries. [#500](https://github.com/cubrid-lab/cubrid-mcp-server/pull/500) by @a3643605788 (first contribution 🎉).

## [0.7.0] - 2026-10-27

Configure broker connection timeouts and response limits globally or per named connection.

### Added

- Configure `CUBRID_MCP_CONNECT_TIMEOUT` (positive finite seconds, default 10), `CUBRID_MCP_MAX_ROW_COUNT_TABLES` (positive integer, default 50), and `CUBRID_MCP_MAX_INLINE_BINARY_BYTES` (nonnegative, default 256; zero summarizes nonempty values). Named equivalents use `CUBRID_<NAME>_MCP_*`; invalid values fail at startup [#454](https://github.com/cubrid-lab/cubrid-mcp-server/pull/454) by @yeongseon.

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Update README brand marks [#457](https://github.com/cubrid-lab/cubrid-mcp-server/pull/457), [#470](https://github.com/cubrid-lab/cubrid-mcp-server/pull/470), [#473](https://github.com/cubrid-lab/cubrid-mcp-server/pull/473) by @yeongseon.

### CI

- Reduce routine live checks to CUBRID 11.4 while keeping full weekly and release matrices [#453](https://github.com/cubrid-lab/cubrid-mcp-server/pull/453) by @yeongseon.
- Update development and CI dependencies [#461](https://github.com/cubrid-lab/cubrid-mcp-server/pull/461), [#462](https://github.com/cubrid-lab/cubrid-mcp-server/pull/462), [#463](https://github.com/cubrid-lab/cubrid-mcp-server/pull/463) by Dependabot.

### Tests

- Verify default read-only servers refuse writes in live tests [#452](https://github.com/cubrid-lab/cubrid-mcp-server/pull/452) by @yeongseon.
- Cover owner-aware catalog helper conditions [#459](https://github.com/cubrid-lab/cubrid-mcp-server/pull/459) by @laozhej (first contribution 🎉).

## [0.6.0] - 2026-10-25

Contributors can run static checks, offline tests and live CUBRID verification in one command.

### Upgrade notes

- `make verify` now requires Docker and runs check, test and integration in order, even with parallel make. An unavailable database or fully skipped live suite fails; use `make check test` for offline-only checks [#447](https://github.com/cubrid-lab/cubrid-mcp-server/pull/447) by @yeongseon.

### Added

- Write aggregate and per-phase results under `test-results/verify/`, including failures and phases not run [#450](https://github.com/cubrid-lab/cubrid-mcp-server/pull/450) by @yeongseon.

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Mark new issues pending reviewed classification [#419](https://github.com/cubrid-lab/cubrid-mcp-server/pull/419) by @yeongseon.

### Tests

- Verify named-connection validation identifies the prefixed setting [#446](https://github.com/cubrid-lab/cubrid-mcp-server/pull/446) by @VeldanDev.

## [0.5.6] - 2026-10-25

Invalid Boolean startup settings now identify the exact variable to correct, including named connections.

### Fixed

- Name invalid READONLY, WRITE and AUDIT_LOG settings and accepted values; true/false aliases are unchanged [#443](https://github.com/cubrid-lab/cubrid-mcp-server/pull/443) by @VeldanDev (first contribution 🎉).

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Clarify review of SQL safety, write mode, audit and MCP protocol changes [#442](https://github.com/cubrid-lab/cubrid-mcp-server/pull/442) by @yeongseon.

## [0.5.5] - 2026-10-25

Improve audit and connection error handling and reduce credential leakage in test reports; MCP outputs are unchanged.

### Fixed

- Raise RuntimeError for missing audit loggers even with Python optimization enabled [#438](https://github.com/cubrid-lab/cubrid-mcp-server/pull/438) by @yeongseon.
- Log secondary connection close failures without driver error text, retaining the original error [#439](https://github.com/cubrid-lab/cubrid-mcp-server/pull/439) by @yeongseon.

### Security

- Redact common URL passwords and password/token/secret options in test environment reports. Masking is best effort and does not cover forms such as `-p secret`; use environment or CI secrets [#433](https://github.com/cubrid-lab/cubrid-mcp-server/pull/433) by @yeongseon.

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Document table-resolution and schema helper functions without API changes [#440](https://github.com/cubrid-lab/cubrid-mcp-server/pull/440) by @yeongseon.

### CI

- Remove the obsolete last-release-sha override after v0.5.4 [#427](https://github.com/cubrid-lab/cubrid-mcp-server/pull/427) by @yeongseon.

### Tests

- Cover license metadata fallback and README translation synchronization [#423](https://github.com/cubrid-lab/cubrid-mcp-server/pull/423), [#422](https://github.com/cubrid-lab/cubrid-mcp-server/pull/422) by @WilliamK112.

## [0.5.4] - 2026-10-24

Make integration tests reproducible and record per-run results. Upgrade directly from v0.5.2; v0.5.3 failed cookbook verification and was never published.

### Upgrade notes

- Use `make install` or `python -m pip install -e . --group dev` (pip 25.1+); the old dev extra is removed [#400](https://github.com/cubrid-lab/cubrid-mcp-server/pull/400) by @yeongseon.
- `make integration` requires Docker and Compose v2, starts a run-owned CUBRID 11.4 `demodb`, ignores external credentials and cleans up. Set `CUBRID_TEST_PORT` (default 33000; `INTEGRATION_PORT` takes precedence), or run `make integration-local` against an existing database [#380](https://github.com/cubrid-lab/cubrid-mcp-server/pull/380), [#401](https://github.com/cubrid-lab/cubrid-mcp-server/pull/401), [#408](https://github.com/cubrid-lab/cubrid-mcp-server/pull/408) by @yeongseon.

### Changed

- Make checks include formatting and repository-wide lint; offline tests require 95% coverage and test/integration runs write reports [#380](https://github.com/cubrid-lab/cubrid-mcp-server/pull/380), [#409](https://github.com/cubrid-lab/cubrid-mcp-server/pull/409) by @yeongseon.

### Fixed

- Attempt cleanup even when collecting service logs fails [#416](https://github.com/cubrid-lab/cubrid-mcp-server/pull/416) by @yeongseon.

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Correct Korean redaction terminology [#389](https://github.com/cubrid-lab/cubrid-mcp-server/pull/389) by @rahul05ranjan (first contribution 🎉).
- Clarify repository-local issue and review policies [#383](https://github.com/cubrid-lab/cubrid-mcp-server/pull/383), [#396](https://github.com/cubrid-lab/cubrid-mcp-server/pull/396) by @yeongseon.

### CI

- Select live tests for integration-runner changes, upload test reports and verify against the current cookbook after the abandoned candidate [#382](https://github.com/cubrid-lab/cubrid-mcp-server/pull/382), [#412](https://github.com/cubrid-lab/cubrid-mcp-server/pull/412), [#424](https://github.com/cubrid-lab/cubrid-mcp-server/pull/424) by @yeongseon.

### Tests

- Cover empty serial catalogs and case/whitespace-insensitive names [#376](https://github.com/cubrid-lab/cubrid-mcp-server/pull/376), [#377](https://github.com/cubrid-lab/cubrid-mcp-server/pull/377) by @Enard52.
- Cover doctor diagnostics for old Python and missing dependencies [#386](https://github.com/cubrid-lab/cubrid-mcp-server/pull/386) by @AuraFamerCode (first contribution 🎉).
- Cover release extraction for unprefixed tags and undated sections [#387](https://github.com/cubrid-lab/cubrid-mcp-server/pull/387) by @tyza66 (first contribution 🎉).
- Cover invalid CLI use and nonstable tags [#392](https://github.com/cubrid-lab/cubrid-mcp-server/pull/392) by @rahul05ranjan.
- Cover version-level changelog structure [#406](https://github.com/cubrid-lab/cubrid-mcp-server/pull/406) by @bh-official (first contribution 🎉).
- Expand live integration and reporting tests [#415](https://github.com/cubrid-lab/cubrid-mcp-server/pull/415), [#414](https://github.com/cubrid-lab/cubrid-mcp-server/pull/414) by @WilliamK112 (first contribution 🎉).
- Fail live verification when no tests pass and check default read-only rejection [#407](https://github.com/cubrid-lab/cubrid-mcp-server/pull/407) by @yeongseon.

## [0.5.2] - 2026-10-20

Serial discovery distinguishes a catalog-column rejection from connection failures; setup guidance and regression coverage improve.

### Fixed

- Retry alternate serial column spelling only on server rejection, propagate sanitized failures and invalidate results if the connection resets [#357](https://github.com/cubrid-lab/cubrid-mcp-server/pull/357) by @yeongseon.

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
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

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Add per-tool JSON examples, record the demo from real MCP calls and refresh Korean README and project guidance [#285](https://github.com/cubrid-lab/cubrid-mcp-server/pull/285), [#287](https://github.com/cubrid-lab/cubrid-mcp-server/pull/287), [#289](https://github.com/cubrid-lab/cubrid-mcp-server/pull/289), [#293](https://github.com/cubrid-lab/cubrid-mcp-server/pull/293), [#316](https://github.com/cubrid-lab/cubrid-mcp-server/pull/316) by @yeongseon.
- Document release recovery when a candidate has no tag [#323](https://github.com/cubrid-lab/cubrid-mcp-server/pull/323) by @yeongseon.

### CI

- Restore the publisher workflow filename [#282](https://github.com/cubrid-lab/cubrid-mcp-server/pull/282) by @yeongseon.
- Update development and CI dependencies [#312](https://github.com/cubrid-lab/cubrid-mcp-server/pull/312), [#313](https://github.com/cubrid-lab/cubrid-mcp-server/pull/313), [#314](https://github.com/cubrid-lab/cubrid-mcp-server/pull/314), [#315](https://github.com/cubrid-lab/cubrid-mcp-server/pull/315) by Dependabot.

## [0.5.0] - 2026-10-12

This release changes `table_row_counts`, rejects DML in `execute_query` even with its whitelist disabled, and requires Python 3.11+.

### Upgrade notes

- Read row-count entries from `result["tables"]` and inspect `truncated`; no names counts the first 50 tables, an explicit list over 50 fails, and an empty list counts nothing [#252](https://github.com/cubrid-lab/cubrid-mcp-server/pull/252) by @yeongseon.
- Use `explain_query` for plans. Clients that sent INSERT, UPDATE or DELETE through `execute_query` with `CUBRID_MCP_READONLY=0` must move to `execute_write`; opt in using `CUBRID_MCP_WRITE=1`, or `CUBRID_<NAME>_MCP_WRITE=1` per connection. Transaction control, prepared statements, DO and multiple statements are rejected [#249](https://github.com/cubrid-lab/cubrid-mcp-server/pull/249), [#252](https://github.com/cubrid-lab/cubrid-mcp-server/pull/252) by @yeongseon.
- Upgrade Python 3.10 to 3.11+ or remain on a compatible older server and driver; pycubrid 1.10+ does not support Python 3.10 [#226](https://github.com/cubrid-lab/cubrid-mcp-server/pull/226) by @yeongseon.

### Added

- Add five CUBRID reference resources, five prompts, tool hints and server dialect instructions [#163](https://github.com/cubrid-lab/cubrid-mcp-server/pull/163) by @yeongseon.

### Changed

- Allow FastMCP 4 by widening the supported range to `fastmcp>=3.0,<5` [#144](https://github.com/cubrid-lab/cubrid-mcp-server/pull/144) by Dependabot.

### Fixed

- Distinguish empty and omitted table selections [#183](https://github.com/cubrid-lab/cubrid-mcp-server/pull/183) by @Srikanthmadhan (first contribution 🎉).
- Reject non-finite query timeouts [#184](https://github.com/cubrid-lab/cubrid-mcp-server/pull/184) by @xuu33030 (first contribution 🎉).
- Validate broker port range (1–65535) and nonblank required connection values; allow empty passwords [#193](https://github.com/cubrid-lab/cubrid-mcp-server/pull/193), [#194](https://github.com/cubrid-lab/cubrid-mcp-server/pull/194) by @soyeladice-svg (first contribution 🎉).
- Accept leading comments in explain queries [#203](https://github.com/cubrid-lab/cubrid-mcp-server/pull/203) by @soyeladice-svg.
- End read transactions, recover failed cursor/rollback/trace cleanup, and refresh the cached serial column after reconnect [#200](https://github.com/cubrid-lab/cubrid-mcp-server/pull/200), [#246](https://github.com/cubrid-lab/cubrid-mcp-server/pull/246), [#269](https://github.com/cubrid-lab/cubrid-mcp-server/pull/269) by @yeongseon.
- Preserve composite primary-key order and resolve class hierarchy table names case-insensitively [#198](https://github.com/cubrid-lab/cubrid-mcp-server/pull/198), [#252](https://github.com/cubrid-lab/cubrid-mcp-server/pull/252) by @yeongseon.

### Security

- Reject DML and transaction control in the query tool with the whitelist off (counter writes and serial advances are rejected only from v0.5.1), redact host/database names in errors, mark prompt inputs untrusted, and use a least-privilege database account as the primary control. Explain executes the supplied read under tracing and attempts rollback [#248](https://github.com/cubrid-lab/cubrid-mcp-server/pull/248), [#249](https://github.com/cubrid-lab/cubrid-mcp-server/pull/249), [#252](https://github.com/cubrid-lab/cubrid-mcp-server/pull/252) by @yeongseon.

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
- Add Korean setup, tools, security, multi-connection and troubleshooting guides, update the demo and licensing inventory [#161](https://github.com/cubrid-lab/cubrid-mcp-server/pull/161), [#166](https://github.com/cubrid-lab/cubrid-mcp-server/pull/166), [#167](https://github.com/cubrid-lab/cubrid-mcp-server/pull/167), [#233](https://github.com/cubrid-lab/cubrid-mcp-server/pull/233), [#253](https://github.com/cubrid-lab/cubrid-mcp-server/pull/253) by @yeongseon.

### CI

- Introduce release-please, verify the built wheel against the cookbook before publishing, guard duplicate PyPI artifacts and standardize release/CI policies [#192](https://github.com/cubrid-lab/cubrid-mcp-server/pull/192), [#195](https://github.com/cubrid-lab/cubrid-mcp-server/pull/195), [#205](https://github.com/cubrid-lab/cubrid-mcp-server/pull/205), [#207](https://github.com/cubrid-lab/cubrid-mcp-server/pull/207), [#260](https://github.com/cubrid-lab/cubrid-mcp-server/pull/260), [#273](https://github.com/cubrid-lab/cubrid-mcp-server/pull/273) by @yeongseon.
- Use tiered compatibility checks, full release matrix and pinned workflow actions [#174](https://github.com/cubrid-lab/cubrid-mcp-server/pull/174), [#197](https://github.com/cubrid-lab/cubrid-mcp-server/pull/197), [#227](https://github.com/cubrid-lab/cubrid-mcp-server/pull/227), [#231](https://github.com/cubrid-lab/cubrid-mcp-server/pull/231), [#247](https://github.com/cubrid-lab/cubrid-mcp-server/pull/247), [#268](https://github.com/cubrid-lab/cubrid-mcp-server/pull/268) by @yeongseon.

## [0.4.0] - 2026-09-09

Improve package installation, documentation and release verification, and fix serial discovery on CUBRID 11.4.

### Added

- Publish PyPI entry points (`uvx` and `pipx`), MCP Registry/Glama metadata and a documentation site with Korean README [#145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145) by @yeongseon.

### Changed

- Raise the project classifier to Beta and test latest FastMCP in the canary; supported FastMCP remains `>=3.0,<4` [#145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145) by @yeongseon.

### Fixed

- Adapt `list_serials` to CUBRID 11.4's `attr_name` column without changing response fields [#145](https://github.com/cubrid-lab/cubrid-mcp-server/pull/145) by @yeongseon.

### Documentation

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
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

- **Views are not listed by `all_table_names` (#732)** — the English and Korean tools references explain how to find views in `db_vclass` and read a known view with `execute_query`.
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

> **0.2.0 was never released.** The version number was set in the source (#32), but no tag, GitHub Release or PyPI package was made from it. Everything below first shipped in [0.2.1](https://github.com/cubrid-lab/cubrid-mcp-server/releases/tag/v0.2.1). The first version on PyPI is 0.4.0; 0.1.0, 0.2.1, 0.3.0 and 0.3.1 exist only as tags and GitHub Releases.

### Security
- `explain_query` now rejects multi-statement input as defense in depth, closing a bypass where input like `SELECT 1; DROP TABLE users` cleared the SELECT/WITH gate. (#29)

### Changed
- Raised `pycubrid` minimum from `>=1.0` to `>=1.4,<2` to pull in upstream bug fixes from the 1.x line. Setups pinned to older `pycubrid` releases will need to upgrade. (#28)
- `_render_rows` now always emits at least one row when truncating; previously a single oversized first row produced an empty `rows` list with `truncated: true`. (#30)
- `cubrid_mcp_server.__version__` is now in sync with `pyproject.toml` (was stuck at `0.0.1`).
  From `0.2.1` onward the package version is derived from it, so the two cannot drift apart. (#58)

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
