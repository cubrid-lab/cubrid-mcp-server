# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **A small `CUBRID_MCP_MAX_ROWS` no longer fetches a 100-row batch (#599)** — `Database.fetch_many` now asks the cursor for only the rows still needed plus one lookahead row (never more than 100 per call), so `execute_query` with `CUBRID_MCP_MAX_ROWS=1` fetches 2 rows instead of up to 100. The returned rows, `truncated`, `row_count`, rollback and cursor closing are unchanged, and an unlimited read still fetches 100 rows per call. Offline fake-cursor tests record the requested sizes for limits 1, 2, 99, 100 and 101, an exact-size result and an empty result; no live CUBRID timing was measured.
- **`table_row_counts` counts a table once per call (#600)** — a name repeated in one `table_names` list, in any spelling (`users`, ` USERS `, `alice.users`), now issues one `COUNT(*)` instead of one per repetition. The response is unchanged: one entry per requested name, in the requested order, with the same `row_count`, `error`, `truncated` and `total_tables`. The reuse lasts only for that call, same-named tables of different owners stay separate, and nothing is cached between calls or connections. Offline fake-database tests cover repeats, owners, repeated errors and unknown names; no live CUBRID timing was measured.

### Fixed

- **Ship a self-consistent sdist and the license inventory NOTICE references (#507)** — the source distribution no longer ships a partial `tests/` tree (test modules without `conftest.py` or `helpers.py`). `THIRD_PARTY_LICENSES.md` is included in both the wheel and the sdist so the file NOTICE refers to is present, and the inventory no longer claims the sdist carries the test suite.

### Documentation

- **README Quick Start lists its requirements (#485)** — `README.md` and `docs/README.ko.md` add a Requirements list before Configure: Python 3.11 or later (`requires-python`), a reachable CUBRID 10.2–11.4 broker on port 33000 (the server's supported range; installing the package does not install CUBRID) with a link to Quick Start Step 1 for a disposable one, and uv for `uvx` or pipx for `pipx run`. The Korean Quick Start's Step 1 gets the explicit `step-1-start-a-disposable-cubrid-lab` anchor, and a docs-alignment test keeps both lists in step with `pyproject.toml` and the server instructions. Documentation only; behavior is unchanged.
- **Troubleshooting says where Claude Desktop keeps the server's error output (#483)** — tool results carry only an error category and the cause goes to stderr, but a Claude Desktop user has no terminal. The "No logs anywhere" entry of `docs/TROUBLESHOOTING.md` and `docs/ko/TROUBLESHOOTING.md` now names the file, `mcp-server-cubrid.log` for the README's `cubrid` key, and its folder on macOS (`~/Library/Logs/Claude`), Windows (`%APPDATA%\Claude\logs`) and Linux (`~/.config/Claude/logs`), as the MCP guide documents, keeps the `2>server.log` advice and warns that the log can contain SQL. The entry gets an explicit `no-logs-anywhere` anchor, and both Quick Start "If something fails" paragraphs point chat-client users to it. Documentation only; behavior is unchanged.
- **Windows client setup next to macOS/Linux (#480)** — README, `docs/README.ko.md`, Troubleshooting and the English/Korean Quick Start now give Claude Desktop's Windows configuration file (`%APPDATA%\Claude\claude_desktop_config.json`) beside the macOS one, as the MCP guide documents, and mention Settings → Developer → Edit Config. The Quick Start's install step shows the Windows `.venv\Scripts` layout, `activate`/`Activate.ps1`, and `where` / `Get-Command` instead of `which`, labelled as not run for the walkthrough, and the chat-client section shows the `.exe` path with JSON-escaped backslashes. Documentation only; behavior is unchanged.

### CI

- Standardize the package publisher as `publish.yml` with job `publish-production` and environment `production`, including release tooling and recovery documentation ([#611](https://github.com/cubrid-lab/cubrid-mcp-server/issues/611)).

- **List each change once when composing release notes (#506)** — `scripts/compose_release_changelog.py` drops a generated bullet that references the same issue or pull request as a curated `[Unreleased]` entry. Historical release notes are left unchanged.

## [0.8.0] - 2026-11-05

### Added

- **CLI `--help` / `--version` without a database (#487)** — `cubrid-mcp-server -h`/`--help` and `--version` are handled before configuration is read, exit 0, and print to stderr (usage lists the stdio transport, the four required `CUBRID_*` variables, and docs links; version uses the package `__version__`). Unrecognized arguments exit 2 with an argparse error on stderr. README and Troubleshooting mention the flags.

* **cli:** handle --help and --version before config ([#496](https://github.com/cubrid-lab/cubrid-mcp-server/issues/496)) ([cb21925](https://github.com/cubrid-lab/cubrid-mcp-server/commit/cb2192531e900a236de30c112f6f2958ea77b3c9)), refs [#487](https://github.com/cubrid-lab/cubrid-mcp-server/issues/487)

### Fixed

* list both sides of a rename in the translation-sync changed-file list ([#468](https://github.com/cubrid-lab/cubrid-mcp-server/issues/468)) ([968d14c](https://github.com/cubrid-lab/cubrid-mcp-server/commit/968d14c5e872aaa57bc2e821e9cd49c365570230)), refs [#467](https://github.com/cubrid-lab/cubrid-mcp-server/issues/467)

### Documentation

- **Roadmap and SECURITY.md describe write auditing as opt-in (#502)** — `ROADMAP.md`'s Current Baseline no longer says every write is audited in write mode; it now says writes are audited only when `CUBRID_MCP_AUDIT_LOG=1` (or `CUBRID_<NAME>_MCP_AUDIT_LOG=1` for a named connection) is set, which is off by default, and its last-updated date is refreshed. The audit-logging layer in `SECURITY.md` now lists `execute_write` alongside `execute_query` and `explain_query`, as the server, README and Security Model already do, and notes the per-connection setting. Documentation only; behavior is unchanged.
- **Security Model links land on the right section on GitHub and the docs site (#503)** — the Layer 1, 2, 2b and 4 headings of `docs/SECURITY_MODEL.md` and `docs/ko/SECURITY_MODEL.md` carry explicit `layer-1`, `layer-2`, `layer-2b` and `layer-4` anchors, and the links to them from Troubleshooting and Multi-Connection in both languages use those ids instead of renderer-specific heading slugs, which differed between GitHub (the em dash leaves `--`) and MkDocs (Hangul is dropped). The Korean Troubleshooting page's in-page links and its two Quick Start links get the same treatment, with ids matching the English pages. `mkdocs.yml` now sets `validation: links: anchors: warn`, so `mkdocs build --strict` fails on a broken anchor. Documentation only; behavior is unchanged.
- **Troubleshooting lists the literal error messages (#489)** — `docs/TROUBLESHOOTING.md` and `docs/ko/TROUBLESHOOTING.md` open with a table keyed by the messages users see (`configuration error: missing required environment variable: …`, `failed to connect to CUBRID`, `health_check`'s `"DatabaseError"`, `query failed: ProgrammingError` / `OperationalError`, `query exceeded timeout`, `… is not permitted in read-only mode`), each linking to its section, plus a new entry for a server that shows as connected while every tool fails, because the database is contacted only on the first tool call. Documentation only; behavior is unchanged.
- **Troubleshooting no longer presents `dba` or `CUBRID_MCP_READONLY=0` as a fix (#490)** — the Credentials bullet in `docs/TROUBLESHOOTING.md` and `docs/ko/TROUBLESHOOTING.md` now says the empty-password `dba` is the lab image's administrator account, used only to create the read-only account in Quick Start Step 3 and never as `CUBRID_USER`. "Read-only rejection" now opens with the Quick Start's warning against fixing a failure with `dba`, more grants or `CUBRID_MCP_READONLY=0`, and keeps `CUBRID_MCP_READONLY=0` only as the narrow exception the Security Model documents. Documentation only; behavior is unchanged.
- **Korean README multi-connection example defines the analytics connection (#486)** — the `docs/README.ko.md` example lists `CUBRID_CONNECTIONS=reporting,analytics` and now also sets the four `CUBRID_ANALYTICS_*` variables, matching README.md, so the copied block no longer fails at startup with `missing required environment variable: CUBRID_ANALYTICS_HOST`. Documentation only; behavior is unchanged.
- **Correct the SQLAlchemy range quoted for sqlalchemy-cubrid (#501)** — the related-projects entries in the README, the Korean README and the docs home page now say SQLAlchemy 2.0–2.1, matching the dialect's `sqlalchemy>=2.0,<2.2` dependency bound and its own documentation. Documentation only; behavior is unchanged.
- **README and docs site show the transparent brand icon (#494)** — the icon URL pinned in the README, its translations and `mkdocs.yml` (logo and favicon) now points at brand revision `e55990a`, where the MCP icon's three-way router is real transparency instead of white paint. Documentation only; behavior is unchanged.

* complete the Korean multi-connection configuration example ([#509](https://github.com/cubrid-lab/cubrid-mcp-server/issues/509)) ([ab7aaef](https://github.com/cubrid-lab/cubrid-mcp-server/commit/ab7aaef114fc59b7a86014f5ea7687083c2cd2b2))
* correct the SQLAlchemy range quoted for sqlalchemy-cubrid ([#508](https://github.com/cubrid-lab/cubrid-mcp-server/issues/508)) ([d8c0b1b](https://github.com/cubrid-lab/cubrid-mcp-server/commit/d8c0b1b009a4f6c6022153a160d1bbf3925d78b3))
* give Security Model sections stable anchors ([#515](https://github.com/cubrid-lab/cubrid-mcp-server/issues/515)) ([fe1cc8a](https://github.com/cubrid-lab/cubrid-mcp-server/commit/fe1cc8afabda5f85d3670394524639297fdb405c)), refs [#503](https://github.com/cubrid-lab/cubrid-mcp-server/issues/503)
* key Troubleshooting by the literal error messages ([#511](https://github.com/cubrid-lab/cubrid-mcp-server/issues/511)) ([c0df781](https://github.com/cubrid-lab/cubrid-mcp-server/commit/c0df781e77bd9c39e7fb0682ab41aa74f8b09850)), refs [#489](https://github.com/cubrid-lab/cubrid-mcp-server/issues/489)
* **readme:** repin the brand icon to the transparent role marks ([#495](https://github.com/cubrid-lab/cubrid-mcp-server/issues/495)) ([30783b6](https://github.com/cubrid-lab/cubrid-mcp-server/commit/30783b67eefb7b43a29d3351d34cb46799bb965f))
* require human-readable agent communication and self-explanatory comments ([#458](https://github.com/cubrid-lab/cubrid-mcp-server/issues/458)) ([9b38727](https://github.com/cubrid-lab/cubrid-mcp-server/commit/9b387274a6614570ab17b614fe7093e0e9c7c7d2))
* stop claiming every write is audited ([#514](https://github.com/cubrid-lab/cubrid-mcp-server/issues/514)) ([62f1c8a](https://github.com/cubrid-lab/cubrid-mcp-server/commit/62f1c8ac9823b8110d5976805cabaf4e1ee1e82b)), refs [#502](https://github.com/cubrid-lab/cubrid-mcp-server/issues/502)
* stop presenting dba and CUBRID_MCP_READONLY=0 as troubleshooting fixes ([#510](https://github.com/cubrid-lab/cubrid-mcp-server/issues/510)) ([125425c](https://github.com/cubrid-lab/cubrid-mcp-server/commit/125425c1dc86b1a873ce09c9cd82aa059878ae42))
* **templates:** correct the bug-report title example and collect useful diagnostics ([#493](https://github.com/cubrid-lab/cubrid-mcp-server/issues/493)) ([59d88fd](https://github.com/cubrid-lab/cubrid-mcp-server/commit/59d88fd823cdc55eefcc8b773e78f4661ca505a8))
* use the Python yellow from the brand tokens in the site theme ([#498](https://github.com/cubrid-lab/cubrid-mcp-server/issues/498)) ([34777ed](https://github.com/cubrid-lab/cubrid-mcp-server/commit/34777edc9d274355d71b28486480729194bfccb0))

### Tests

- **schema_definitions rejects an unknown table before any metadata query (#329)** — a unit
  test calls `schema_definitions` with a table missing from the catalog and asserts the
  `ValueError` and that only the table-name lookup ran. Test-only; the server is unchanged.

## [0.7.0] - 2026-10-27

### Added

- **Configurable connect timeout and server output limits (#430)** — three values that were
  hardcoded can now be set per deployment: `CUBRID_MCP_CONNECT_TIMEOUT` (seconds for opening
  a broker connection, positive finite number, default `10`),
  `CUBRID_MCP_MAX_ROW_COUNT_TABLES` (tables `table_row_counts` counts in one call, positive
  integer, default `50`) and `CUBRID_MCP_MAX_INLINE_BINARY_BYTES` (largest binary value
  returned inline as base64, non-negative integer, default `256`; `0` summarizes every
  non-empty binary value). Each also has a per-connection `CUBRID_<NAME>_MCP_*` form and an
  invalid value fails at startup with an error naming the variable. Without them the
  behavior is unchanged. README (EN/KO), `TOOLS.md`, `MULTI_CONNECTION.md` and
  `TROUBLESHOOTING.md` (EN/KO) and the `.mcpb/server.json` manifest list them.

* **config:** make the connect timeout and server output limits configurable ([#454](https://github.com/cubrid-lab/cubrid-mcp-server/issues/454)) ([f65e548](https://github.com/cubrid-lab/cubrid-mcp-server/commit/f65e548348100494510838ec731ed474a889a159))

### Documentation

- **README and docs site show the brand icon with white marks (#472)** — the icon URL pinned in the README, its translations and `mkdocs.yml` (logo and favicon) now points at brand revision `3a385be`, where the Python Yellow icons draw white role marks on a bare cube like every other language. Documentation only; behavior is unchanged.
- **README and docs site show the emblem-aligned brand icon (#469)** — the icon URL pinned in the README, its translations and `mkdocs.yml` (logo and favicon) now points at the brand revision `538bad3`, whose Python Yellow keyline keeps the cube silhouette of the organization emblem (open seams, no flat bottom). Documentation only; behavior is unchanged.
- **README and docs site show the 2026-10-25 brand icon (#456)** — the icon URL pinned in the README, its translations and `mkdocs.yml` (logo and favicon) now points at the approved CUBRID Lab brand revision `8aa81b7`. Documentation only; behavior is unchanged.

* adopt type-only issue titles and shared triage guidance ([31cc0b0](https://github.com/cubrid-lab/cubrid-mcp-server/commit/31cc0b0fa536cce00845d6192e77ffd6823fea8e))
* **readme:** repin the brand icon to the 2026-10-25 brand revision ([#457](https://github.com/cubrid-lab/cubrid-mcp-server/issues/457)) ([d35e4a5](https://github.com/cubrid-lab/cubrid-mcp-server/commit/d35e4a51bffa97bd4e51cba9f891d1578a8bf520))
* **readme:** repin the brand icon to the emblem-aligned keyline ([#470](https://github.com/cubrid-lab/cubrid-mcp-server/issues/470)) ([c80a8c0](https://github.com/cubrid-lab/cubrid-mcp-server/commit/c80a8c0b5a10a6f0fada88b857890d15c087109c))
* **readme:** repin the brand icon to the shared white marks ([#473](https://github.com/cubrid-lab/cubrid-mcp-server/issues/473)) ([6eaba76](https://github.com/cubrid-lab/cubrid-mcp-server/commit/6eaba766ffdb0e1f42c7e5e8dfade1d81d281f68))

### CI

- **Fewer routine CUBRID version runs, full release coverage kept (#417)** — a push to
  `main` now runs live integration on CUBRID 11.4 only (it also ran 11.2); its Python
  3.11/3.12/3.14 unit lanes and `lowest-direct` are unchanged. `integration-full.yml`
  drops its Monday–Saturday two-corner schedule and keeps the weekly Sunday 4 × 4
  matrix; manual dispatch and the release `workflow_call` from `publish-pypi.yml` still
  run all 16 cells and gate publication as before. PR selection is unchanged. Each
  matrix cell now records the image digest and engine version it ran, and a new
  advisory weekly job (`scripts/latest_server.py`) checks whether `cubrid/cubrid:latest`
  is the same image as `11.4`, runs a focused canary only on a newer engine build, and
  reports a failed lookup as unverified. No supported CUBRID version changes.

### Tests

- **Live proof that the default configuration refuses writes (#451)** — the new
  `integration`-marked `tests/test_integration_readonly.py` calls every SQL-accepting tool
  through `mcp.call_tool` against the run-owned CUBRID, with no `CUBRID_MCP_READONLY`,
  `CUBRID_MCP_WRITE` or `CUBRID_CONNECTIONS` set. `CREATE TABLE`, `INSERT`, `UPDATE`,
  `DELETE`, `TRUNCATE`, `ALTER`, `DROP` (also behind a comment) and `SELECT 1; DROP ...`-style
  multi-statement input fail with the documented `execute_query` and `explain_query` errors,
  `execute_write` is not offered, and a table name carrying SQL is an unknown table for
  `table_row_counts`; an independent session then shows the catalog, columns and rows
  unchanged. One more test enables `CUBRID_MCP_WRITE=1`, commits an `INSERT` through
  `execute_write` into a uniquely named table that it always drops, and shows DDL and
  multi-statement input are still refused. Test-only; the server is unchanged.

## [0.6.0] - 2026-10-25

### Upgrade notes

- **`make verify` now runs the live integration lane (#404)** — it runs `make check`, the offline
  `make test` and then the run-owned `make integration` lane, so it needs Docker and fails when
  CUBRID never becomes ready or every live test skips. The live lane starts only after the offline
  tests pass, also under `make -j`. `make test` stays offline; run `make check test` for the
  former offline-only `make verify`. Development tooling only; the MCP tools are unchanged.

### Added

- **`make verify` writes an aggregate summary (#449)** — `scripts/run_verify.py` now runs the
  three phases and always writes `test-results/verify/summary.json` (overall `PASS`/`FAIL`/
  `INCOMPLETE` and each phase's status, `NOT_RUN` when it never started, and exit code), copies of
  the lanes' JUnit files under `junit/<lane>.xml` and the live `environment.json`, with the
  configured connection passwords masked, also after a failure or a signal. A missing, unreadable
  or non-string lane status, an all-skipped live lane or a file that cannot be copied is never
  `PASS`. The first SIGINT, SIGTERM or SIGHUP is forwarded to the running phase and the run exits
  128 + the signal number; `make integration` now `exec`s its runner, so a SIGTERM to make reaches
  it, and the runner also cleans up on SIGHUP. New `scripts/report_results.py aggregate`
  subcommand. Development tooling only; the MCP tools are unchanged.

* **make:** run the live integration lane in make verify ([#447](https://github.com/cubrid-lab/cubrid-mcp-server/issues/447)) ([e694f56](https://github.com/cubrid-lab/cubrid-mcp-server/commit/e694f569cbbe62034a275a846b90bd8ed7e827f1))
* **make:** write an aggregate verification summary under test-results/verify ([#450](https://github.com/cubrid-lab/cubrid-mcp-server/issues/450)) ([3260e38](https://github.com/cubrid-lab/cubrid-mcp-server/commit/3260e3810ec8ed1a285f3f84731ac96271ca9892)), refs [#449](https://github.com/cubrid-lab/cubrid-mcp-server/issues/449)

### CI

- **Every new issue starts in `status: needs triage` (#418)** — the issue forms add the
  label and the new `issue-triage.yml` workflow adds it to every opened issue. Priority and
  size are still set by a maintainer, who removes the label after triage.

### Tests

- **Named-connection invalid values keep the prefixed variable name (#434)** — `tests/test_config.py` now checks that an invalid `PORT`, `MCP_MAX_ROWS`, `MCP_MAX_CHARS`, `MCP_MAX_SQL_LENGTH` or `MCP_QUERY_TIMEOUT` on a named connection raises `ConfigError` naming the full `CUBRID_<NAME>_...` variable and not the bare default one, and that a blank required named variable is reported like a missing one. Test-only; `config.py` is unchanged. Refs #434.

## [0.5.6] - 2026-10-25

### Changed

- **Invalid boolean settings name their variable (#435)** — `CUBRID_MCP_READONLY`, `CUBRID_MCP_WRITE` and `CUBRID_MCP_AUDIT_LOG` (and the `CUBRID_<NAME>_` forms for named connections) reported only `expected a boolean-like value, got 'x'`, so with several connections the operator had to guess which variable was wrong. The error now reads `<VARIABLE> must be a boolean (1/true/yes/on or 0/false/no/off), got 'x'`, matching the integer settings. Accepted aliases are unchanged, and `_parse_bool(value)` without a key keeps its old message. Refs #435.

### Fixed

* **config:** name the variable when a boolean setting is invalid ([#443](https://github.com/cubrid-lab/cubrid-mcp-server/issues/443)) ([8fc77db](https://github.com/cubrid-lab/cubrid-mcp-server/commit/8fc77db9e5379706dae95b1e85894be677f92df7)), refs [#435](https://github.com/cubrid-lab/cubrid-mcp-server/issues/435)

### Documentation

* **agents:** align independent MCP safety review and local title rules ([7592c53](https://github.com/cubrid-lab/cubrid-mcp-server/commit/7592c534b089882077f2b5da8345659aeb041d5c))
* **agents:** clarify MCP safety review and local PR policy ([#442](https://github.com/cubrid-lab/cubrid-mcp-server/issues/442)) ([7592c53](https://github.com/cubrid-lab/cubrid-mcp-server/commit/7592c534b089882077f2b5da8345659aeb041d5c))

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

### Upgrade notes

- **0.5.3 was never published (#388).** Its cookbook candidate verification failed: the pinned cookbook commit predated the cookbook's pandas 3.1 golden fix (cubrid-lab/cubrid-cookbook-python#444), so no 0.5.3 tag, GitHub Release or PyPI version exists. 0.5.4 contains every 0.5.3 change below; upgrade from 0.5.2 directly to 0.5.4.

- **`make integration` needs Docker Compose and reads `CUBRID_TEST_PORT` (#402)** — it now runs `docker compose ... up --detach --wait`, so it needs the Docker Compose plugin (v2 or later) as well as Docker. Its port is `CUBRID_TEST_PORT` (default 33000), the variable `make docker-up` already uses, so a `CUBRID_TEST_PORT` exported for a running lab also moves `make integration` onto that port (pass another one). `INTEGRATION_PORT` still works and wins when set. Refs #402.

- **The `dev` extra is now the `dev` dependency group (#398)** — `pip install -e ".[dev]"` no longer installs the contributor tools, and the published wheel and sdist no longer carry a `dev` extra (their runtime dependencies are unchanged). Install them with `make install` or `python -m pip install -e . --group dev`, which needs pip 25.1 or later (`python -m pip install --upgrade pip`). Refs #398.

- **`make integration` now starts its own CUBRID (#379)** — it used to run `pytest -m integration` against a CUBRID you had already started. It now starts a uniquely named `cubrid/cubrid:$(CUBRID_VERSION)` container (default 11.4) with `demodb`, publishes the broker on host port `$(INTEGRATION_PORT)` (default 33000), waits for `demodb`, runs the integration tests against `127.0.0.1:$(INTEGRATION_PORT)/demodb` as `dba` (exported `CUBRID_*` connection variables are ignored), and always removes that container, so it needs Docker. The old behavior is `make integration-local`. `make test` now also measures coverage and fails below `fail_under = 95` and writes `coverage.xml`, `make lint` checks the whole repository (`ruff check .`) instead of `cubrid_mcp_server/` and `tests/`, and `make check` adds `format-check`, so all three can fail where they passed before.

### Added

- **A persistent local CUBRID with Docker Compose (#378)** — a root `docker-compose.yml` defines one service, `cubrid` (`cubrid/cubrid:${CUBRID_VERSION:-11.4}`, `demodb`, `CUBRID_DB_HOST=localhost`, the broker on `127.0.0.1:${CUBRID_TEST_PORT:-33000}` only, a `csql ... SELECT 1` health check, a named data volume, no fixed container name), and new Make targets drive it for manual work: `make docker-up` starts it and waits until it is healthy, `make docker-down` removes the container and network but keeps the data volume, and `make docker-clean` also deletes the volume. `make integration`, `make verify` and the CI live jobs are unchanged: the live lane still starts and always removes its own run-owned container. `CONTRIBUTING.md`, `AGENTS.md` and the README development section (English and Korean) document the targets and how to point `make integration-local` at the service. Refs #378.

- **`make test` and `make integration` write `test-results/` summaries (#405)** — both targets now write a gitignored `test-results/` tree: `make test` writes `test-results/test/junit.xml`, `coverage.xml` and `summary.json` (the root `coverage.xml` that CI uploads to Codecov is still written, as a copy), and `make integration` writes `test-results/integration/junit.xml`, `summary.json`, `environment.json` (Python, package and CUBRID versions, platform and command; never credentials) and, on a failure, `logs/cubrid.log`. The new `scripts/report_results.py` builds `summary.json` (`schema_version`, `status` of `PASS`, `FAIL` or `INCOMPLETE`, counts, coverage) from the JUnit and coverage files, and each command ends with a one-line console summary of the same status and counts. A lane that collected nothing, or in which no test passed, is `INCOMPLETE`, never `PASS`. Exit statuses, test selection and the coverage floor are unchanged, and `make clean` removes `test-results/`. Refs #405.

### Changed

- **`make integration` runs the `docker-compose.yml` service as a run-owned Compose project (#402)** — `scripts/run_integration.py` no longer starts its own `docker run` container: it runs `docker compose --file docker-compose.yml --project-name cubrid-mcp-it-<random id> up --detach --wait cubrid` with `CUBRID_VERSION` and `CUBRID_TEST_PORT` set, so `make integration` and `make docker-up` share one service definition (image tag, `demodb`, health check, shared-memory size, loopback-only broker). Readiness is the service's `csql ... SELECT 1` health check instead of a separate `docker exec` probe loop; on a failure it prints `docker compose logs cubrid`; and it always runs `down --volumes` on that project, which removes its container, network and named volumes, on success, failure, a readiness failure, SIGINT or SIGTERM (the cleanup runs in its own session, so a second Ctrl-C cannot stop it). The exit-status rules are unchanged. The project name is unique per run, so concurrent runs on different ports, and a `make docker-up` lab, are never touched. `CUBRID_TEST_PORT` is now the one port variable of both lanes, with `INTEGRATION_PORT` kept as a compatibility override. The offline tests use a fake `docker compose`; `CONTRIBUTING.md`, `AGENTS.md`, the README development section (English and Korean) and the `docker-compose.yml` comments describe it. Refs #402.

- **Contributor tools are a PEP 735 `dev` dependency group; the Makefile runs them through one interpreter (#398)** — the pins that were in `[project.optional-dependencies].dev` (including `ruff==0.17.1` and `mypy==2.4.0`) now live unchanged in `[dependency-groups].dev`; there is no lock file and no other group. `make install` runs `$(PYTHON) -m pip install -e . --group dev`, and `pytest`, `ruff` and `mypy` run as `$(PYTHON) -m ...` instead of bare executables, so an activated virtualenv is honored even when `PATH` lists another one. `PYTHON ?= python3`, `PYTEST`, `RUFF` and `MYPY` are all overridable (`make lint PYTHON=.venv/bin/python`, `make lint RUFF=ruff`); the commands, flags, coverage floor and Docker lifecycle of `check`, `test`, `verify` and `integration` are unchanged. Refs #398.

- **The Makefile is the canonical local and CI interface (#379)** — new targets: `doctor` (checks Python 3.11+, `ruff`, `mypy`, `pytest`, `pytest-cov` and `pytest-asyncio`; exits non-zero without a success line if any is missing), `format-check` (`ruff format --check .`), `verify` (`check` + `test`, no Docker), `integration` (the run-owned Docker lifecycle in `scripts/run_integration.py`: start, readiness wait, `pytest -m integration -v`, the container log on a failure, removal of the container and its anonymous volumes on success, failure, SIGINT or SIGTERM; the first failing step's exit status, or 128 + the signal number) and `integration-local`. `lint`, `format-check` and `typecheck` use the same paths and flags as CI, `format` is the only target that edits files, `test` takes extra pytest arguments in `PYTEST_ARGS`, `clean` also removes `.ruff_cache`, `.coverage`, `coverage.xml` and `htmlcov` (all gitignored, generated files), and `make help` groups the targets by purpose. Refs #379.

* remove the App-owned agent-review publisher ([#397](https://github.com/cubrid-lab/cubrid-mcp-server/issues/397)) ([e5bf28e](https://github.com/cubrid-lab/cubrid-mcp-server/commit/e5bf28e006f8c005c7d9334ed87ee3531bf61eb2))

### Fixed

- **A failed service-log save no longer skips `make integration` cleanup** — with `--results-dir`, an I/O error while writing `logs/cubrid.log` after a failing lane used to escape before `docker compose down --volumes`, leaving the run-owned project behind and losing the lane's exit status. Saving the log is now best-effort: the error is printed as a warning, the project is still taken down and the summary keeps the lane's status.

* **test:** never let a failed service-log save skip make integration cleanup ([#416](https://github.com/cubrid-lab/cubrid-mcp-server/issues/416)) ([dec3942](https://github.com/cubrid-lab/cubrid-mcp-server/commit/dec39420852edc175e36f5d9afa5953685c7c937))

### Documentation

- **Install instructions use the `dev` group (#398)** — `CONTRIBUTING.md`, the README (English and Korean), `scripts/doctor.py` and `THIRD_PARTY_LICENSES.md` replace `.[dev]` with `--group dev`, document the pip 25.1 requirement and the Makefile overrides, and explain that the dev table's `cubrid-mcp-server` attribution is hand-kept because installed metadata does not record group membership. Refs #398.

- **Make targets in the contributor docs (#379)** — `CONTRIBUTING.md`, `AGENTS.md`, the PR template and the README development section (English and Korean) describe the new targets, the `make integration` variables and that CI calls the same targets. Refs #379.

* **agents:** require repository-local issue authoring checks ([#383](https://github.com/cubrid-lab/cubrid-mcp-server/issues/383)) ([4f04af7](https://github.com/cubrid-lab/cubrid-mcp-server/commit/4f04af7b503cae0e2fcc97b79326a629d9e68aea))
* enforce repository-local issue drafting ([4f04af7](https://github.com/cubrid-lab/cubrid-mcp-server/commit/4f04af7b503cae0e2fcc97b79326a629d9e68aea))
* **ko:** replace the mistranslated redaction term in the Korean docs ([#389](https://github.com/cubrid-lab/cubrid-mcp-server/issues/389)) ([2621d8b](https://github.com/cubrid-lab/cubrid-mcp-server/commit/2621d8b415a1dcf7ea8a34fab758126bb6b5f216)), refs [#290](https://github.com/cubrid-lab/cubrid-mcp-server/issues/290)
* **triage:** clarify PR overlap and execution precedence ([440166a](https://github.com/cubrid-lab/cubrid-mcp-server/commit/440166adcf3b8a1e51cda51353a2c4f762adec40)), refs [#410](https://github.com/cubrid-lab/cubrid-mcp-server/issues/410)

### CI

- **The release workflow verifies against the current cookbook, and preparation restarts after the abandoned 0.5.3 (#388)** — 0.5.3 was not published: its cookbook candidate verification failed at the pinned cookbook commit `0d8b5bb`, which predates the cookbook's pandas 3.1 golden fix (cubrid-lab/cubrid-cookbook-python#444), so nothing was tagged, released or uploaded. Both `smoke-test.yml@` pins in `publish-pypi.yml` (`verify-candidate` and `verify-cookbook`) move to cookbook `main` `fbaaa8c`; the called workflow's inputs and outputs are unchanged. The top-level `last-release-sha` in `release-please-config.json` is set to the 0.5.3 merge `8633db6` so the next candidate starts after it (RELEASING.md, "A merged X.Y.Z is abandoned"); remove it after the next release is tagged. Refs #388.

* **release:** verify against the current cookbook and restart after the abandoned 0.5.3 ([#424](https://github.com/cubrid-lab/cubrid-mcp-server/issues/424)) ([1d1e5a1](https://github.com/cubrid-lab/cubrid-mcp-server/commit/1d1e5a18f1496a9b4a5c6f5794bd488edbf020cd)), refs [#388](https://github.com/cubrid-lab/cubrid-mcp-server/issues/388)

- **CI publishes and uploads the test results (#405)** — the `lint-and-test` job and both `integration` jobs (`ci.yml`, `integration-full.yml`) now append the one-line `test-results/*/summary.json` summary to the run's job summary (`scripts/report_results.py step-summary`) and upload `test-results/` with `actions/upload-artifact` (the commit already pinned in `publish-pypi.yml`, v7) on every run, pass or fail, as one `test-results-...` artifact per matrix entry kept for 7 days. No permissions, secrets or triggers change, and the Codecov upload is unchanged. Closes #405.

- **CI installs the `dev` group (#398)** — the `lint-and-test`, `lowest-direct`, `integration` and `integration-full` jobs run `uv pip install --system [--resolution lowest-direct] -e . --group dev` with the same pinned uv (`0.12.17`, which supports `--group`). The upstream canary jobs upgrade pip to 25.1 or later and run `python -m pip install -e . --group dev`. No workflow permissions, triggers or secrets change. Refs #398.

- **CI calls the Make targets (#379)** — the unit lane runs `make lint`, `make format-check`, `make typecheck` and `make test` (the Codecov upload of `coverage.xml` stays a CI-only step), and the live jobs in `ci.yml` and `integration-full.yml` run `make integration CUBRID_VERSION=${{ matrix.cubrid }}` instead of inline `docker run`, readiness and `docker logs` steps; the container log is still printed on a failure. The live container no longer publishes the unused CUBRID master port 1523. The Python and CUBRID matrices, the lane selection, the coverage threshold and the test selection are unchanged; `lowest-direct` and the upstream canary still run pytest directly without coverage. Refs #379.
- **Editing `make integration` runs the live lane (#381)** — `scripts/ci_scope.py` now selects the default live CUBRID lane, besides the unit lane, for a pull request that changes the `Makefile` or `scripts/run_integration.py`, which implement the live job's `make integration`. Before, both were unit-only tooling, so a PR that broke the integration lifecycle passed PR CI. Other `scripts/*` files stay unit-only. Refs #381.

### Tests

- **The live lane fails closed and pins the read-only rejection (#403)** — `tests/conftest.py` makes `pytest -m integration` exit non-zero when no integration test passed (none collected, all deselected or all skipped) or when a test was skipped because the CUBRID server was not configured or unreachable, pinned offline by `tests/test_integration_guard.py`; runs that do not select the marker, such as `make test`, are unchanged. A module fixture creates and drops a disposable `mcp_it_fixture` table, so the five tests that skipped with `no user tables` against a fresh `demodb` now run, and a new live test asserts that INSERT, UPDATE, DELETE and DROP through the default read-only `execute_query` are rejected and leave the table unchanged. The read-only enforcement code is unchanged. Refs #378.
- **Compose environment contract tests (#378)** — `tests/test_makefile.py` pins the `docker-up`, `docker-down` and `docker-clean` commands (only `docker-clean` passes `--volumes`), that `make integration` and `scripts/run_integration.py` do not use Compose, and that `docker-compose.yml` has a single `cubrid` service without `container_name`, the Makefile's default `CUBRID_VERSION` and `CUBRID_TEST_PORT`, a loopback-only broker port, the runner's database name, the `SELECT 1` health check and a named data volume. Refs #378.
- **Install and interpreter drift tests (#398)** — `tests/test_makefile.py` pins `make install`, that every tool recipe follows `PYTHON` and that `PYTHON`, `PYTEST`, `RUFF` and `MYPY` can each be overridden, that `pyproject.toml` has a single `dev` dependency group and no package extra, that no tracked file still installs `.[dev]`, and the CI and canary install commands; `tests/test_workflow_installs.py` requires every uv install to end in `-e . --group dev`; `tests/test_third_party_licenses.py` reads the dev pins from the group. Refs #398.

- **Release-note extraction edge cases (#385)** — `tests/test_extract_release_notes.py` pins that a tag without the `v` prefix (`1.2.0`) writes notes byte-identical to the prefixed form (`v1.2.0`), including the generated `v1.1.0...v1.2.0` compare link, and that an undated `## [1.3.0]` header and a `## [Unreleased]` header are not release sections: extracting them exits 1 with `Missing dated CHANGELOG section` and writes no `RELEASE_NOTES.md`. Refs #385.
- **Makefile semantics and CI parity tests (#379)** — `tests/test_makefile.py` reads each target with `make -n` and pins its commands (CI paths and flags, `check` and `verify` composition, coverage enforcement, only `format` mutating, `clean` removing only gitignored untracked paths, grouped `help`, a fail-closed `doctor`) and that the CI jobs call the targets; `tests/test_run_integration.py` drives `scripts/run_integration.py` with a fake `docker` and checks cleanup and exit statuses on success, test failure, start failure, readiness timeout, cleanup failure, missing Docker, SIGINT and SIGTERM. Refs #379.

## [0.5.2] - 2026-10-20

### Fixed

- **The `db_serial` column probe keeps transport failures and its connection (#351)** — `list_serials` resolves whether `db_serial` names its column `att_name` (CUBRID 10.2–11.2) or `attr_name` (11.4) with a zero-row probe per connection. The probe treated every error as "this spelling is missing": a timeout or a lost connection on the first probe made it try the other spelling, and two such failures were reported as `db_serial exposes neither att_name nor attr_name`. A successful probe whose read-transaction rollback then failed also cached its answer after that connection had been discarded, so the replacement connection, possibly on another server version, reused it without probing. Now only a server rejection of the column (a `ProgrammingError`, `IntegrityError` or `DataError` that is not a timeout, as CUBRID 10.2, 11.2 and 11.4 raise) moves on to the other spelling; a timeout raises `QueryTimeoutError` and other failures their sanitized `query failed: ...` error. If the probe's connection is discarded, the call fails with `connection was reset while probing db_serial; retry the request` and nothing is cached; the next call probes the new connection. Refs #351.

* **agent-review:** do not count empty reply-only Copilot records as review rounds ([#349](https://github.com/cubrid-lab/cubrid-mcp-server/issues/349)) ([6d75295](https://github.com/cubrid-lab/cubrid-mcp-server/commit/6d75295e4a724302099c3789213f14cb922e9253))
* **agent-review:** fail closed when a review thread lacks author or resolver identity ([#347](https://github.com/cubrid-lab/cubrid-mcp-server/issues/347)) ([09d746e](https://github.com/cubrid-lab/cubrid-mcp-server/commit/09d746ec158d165b2d9700f346ee3c49eb127b1d)), refs [#346](https://github.com/cubrid-lab/cubrid-mcp-server/issues/346)
* **database:** preserve serial-probe failures and fence the cache to its connection ([#357](https://github.com/cubrid-lab/cubrid-mcp-server/issues/357)) ([0832251](https://github.com/cubrid-lab/cubrid-mcp-server/commit/08322518dd85efeb3e0fe743ebc827deee93788d))

### Documentation

- **A release review checklist (#355)** — `RELEASING.md` now has a checklist to complete before merging a release PR: the candidate's base and final head, each required check's state at that head (missing, approval required, running, failed or cancelled, successful; only successful counts), the review evidence, the impact classification (including 0.x upgrade notes, the `.mcpb/server.json` version agreement and the `serverInfo` tests) and whether there is a user-facing reason to publish (a candidate may stay pending; a documentation-only release stays possible). A release counts as complete when the publisher summaries show publication and post-publication verification for the same tag, SHA and version (`published and verified`, or a published run followed by a successful `verify-only` recovery); the package version stays apart from FastMCP, client and registry tool versions, and `server.json` is not proof of a registry entry. The "start CI after the final bot update" step now describes what happened for candidate #339 (runs waiting as `action_required`, no check runs) instead of saying that bot pushes start no workflow. `CONTRIBUTING.md` and `AGENTS.md` point to the checklist. The release workflows and gates are unchanged. Refs #355.

- **The documentation site says it is built from `main` (#355)** — every page of the site, English and Korean, now opens with a notice that it is development documentation for the `main` branch, built at a linked commit (from `GITHUB_SHA` in GitHub Actions; a local build says that no commit was recorded), that it can describe unpublished changes, and that a published version's documentation is the `docs/` folder at its tag on the release list. The label never reads `__version__`, the release manifest or `.mcpb/server.json`, and the site shows no hardcoded latest version; offline tests render the template for each case. The Quick Start separates the document source, the package release (the version in the source and an open release pull request are not proof of publication) and the one verified combination recorded in #356, and names what was not run. The docs workflow stays build-only on pull requests and is unchanged. Refs #355.

- **The documentation site is grouped by reader (#354)** — the navigation now has Start here (the Quick Start), How-to guides (serving several databases), Reference (tools, resources and prompts; configuration settings; Security Model), Help (Troubleshooting, the issue forms and private vulnerability reporting through `SECURITY.md`) and a 한국어 tab with the same groups, instead of Korean pages nested under Project → Translations. Every English page links its Korean page below the title and every Korean page links back; the documentation home lists the pages by the same groups and warns not to paste secrets or query results into issues. Pages now show previous and next links. `CONTRIBUTING.md` records the page map (reader, question, group and which content #352 owns) and a convention for writing walkthrough steps. No page is renamed, so existing URLs and anchors keep working; no content, tool, setting or security behavior changes. Refs #354.

- **The Quick Start is one safe, tested walkthrough (#352)** — the English and Korean Quick Start now explain how CUBRID, the server and an MCP client fit together and what stdio means, then go step by step: a disposable CUBRID 11.4 Docker lab bound to `127.0.0.1`, an install in a virtual environment, a one-time administrator script that creates the sample table `mcp_quickstart_books` and the account `mcp_reader` with `SELECT` on that table only (in one transaction, refusing to touch existing objects), a FastMCP Python client whose `mcpServers` configuration starts the server with an explicit environment, tool discovery and `health_check`, a first `describe_table`/`execute_query` read and a refused `DELETE`, real first-connection error messages, and a cleanup script that removes only the walkthrough's own objects, with `docker rm -f -v` for the lab's volume. The model's account is never `dba`, and the password stays in an environment variable. Every command and script was run as written on Linux against `cubrid/cubrid:11.4`; the Claude Desktop, Claude Code and Cursor configurations are kept as optional, unverified examples using the same names. The README (English and Korean) and the documentation home point to the walkthrough first, and the README Quick Start states that its values are placeholders. Refs #352.

- **Agent PR review route: Copilot or a maintainer** — maintainer decision of 2026-10-15: a standalone-agent PR needs a substantive submitted Copilot review or a review by a maintainer (a code owner other than the PR's author), recorded on the PR. Reviews by other people or by other AI agents do not satisfy the route. No CI check enforces it; whether to add one is pending (#317). The two-round AI review budget stays. New: under every route, changes to `safety.py`, `database.py`, `audit.py`, `server.py` and workflows that hold write permissions or perform releases need a review that explicitly assesses their invariants, and a maintainer confirms that disposition before merge. `AGENTS.md`, `CONTRIBUTING.md` and the PR template are updated; the Korean docs carry no review rules, so nothing there changes. Refs #317.

* **agents:** accept an independent reviewer agent in the standalone-agent review route ([#342](https://github.com/cubrid-lab/cubrid-mcp-server/issues/342)) ([bbfe3a4](https://github.com/cubrid-lab/cubrid-mcp-server/commit/bbfe3a476fee5c8a63c3f35b823ba305c627eb66)); superseded before this release by [#344](https://github.com/cubrid-lab/cubrid-mcp-server/issues/344): an independent reviewer agent does not satisfy the review route
* **agents:** require a Copilot or maintainer review in the standalone-agent route ([#344](https://github.com/cubrid-lab/cubrid-mcp-server/issues/344)) ([3b18cdf](https://github.com/cubrid-lab/cubrid-mcp-server/commit/3b18cdfbd46a83a70268a2642a18fd5e540cad46)), refs [#317](https://github.com/cubrid-lab/cubrid-mcp-server/issues/317)
* **contributing:** clarify good-first-issue access for human contributors ([#322](https://github.com/cubrid-lab/cubrid-mcp-server/issues/322)) ([b319f9f](https://github.com/cubrid-lab/cubrid-mcp-server/commit/b319f9fe33c7576f412d17c9ca1397a6f89ba246))
* fix Korean documentation typos and links ([#320](https://github.com/cubrid-lab/cubrid-mcp-server/issues/320)) ([6f49f05](https://github.com/cubrid-lab/cubrid-mcp-server/commit/6f49f059ae8e6cf7e9f12d2ed6d31b5641d54680))
* **ko:** fix a typo and broken cross-page links ([#319](https://github.com/cubrid-lab/cubrid-mcp-server/issues/319)) ([6f49f05](https://github.com/cubrid-lab/cubrid-mcp-server/commit/6f49f059ae8e6cf7e9f12d2ed6d31b5641d54680))
* **onboarding:** provide a safe single-client walkthrough with a prepared read-only lab ([#356](https://github.com/cubrid-lab/cubrid-mcp-server/issues/356)) ([e3e0185](https://github.com/cubrid-lab/cubrid-mcp-server/commit/e3e0185f21e25ffe08f5a866a30c2557505b519a)), refs [#352](https://github.com/cubrid-lab/cubrid-mcp-server/issues/352)
* **release:** add a release review checklist to the runbook ([#360](https://github.com/cubrid-lab/cubrid-mcp-server/issues/360)) ([f196135](https://github.com/cubrid-lab/cubrid-mcp-server/commit/f196135b82298e6af701469925e57424f345dab0)), refs [#355](https://github.com/cubrid-lab/cubrid-mcp-server/issues/355)
* **site:** label the site as main-branch documentation with its build commit ([#359](https://github.com/cubrid-lab/cubrid-mcp-server/issues/359)) ([08550e7](https://github.com/cubrid-lab/cubrid-mcp-server/commit/08550e7655260de42c78e879bb5eb1580106d67d)), refs [#355](https://github.com/cubrid-lab/cubrid-mcp-server/issues/355)
* **structure:** group the site by reader and make Korean pages peers ([#358](https://github.com/cubrid-lab/cubrid-mcp-server/issues/358)) ([c0f900b](https://github.com/cubrid-lab/cubrid-mcp-server/commit/c0f900b76fe72523e51e5ae4e84fe197324284f8)), refs [#354](https://github.com/cubrid-lab/cubrid-mcp-server/issues/354)

### CI

- **Manual agent runs are recorded and summarized as distributions (#318)** — `scripts/agent_eval.py` adds three commands, `prompt`, `record` and `summarize`:
  - `prompt` gives the agent the task, the issue and the report format, but not the grading key.
  - `record` stores one run: the tool and version, the model and revision, the task revision and prompt digest, the base SHA, the reported and observed commands, the skipped live checks, whether the dry run was network-isolated, the changed files, the wall clock, the time limit, review rework rounds, review findings, an optional exclusion for an unfair run, and the rubric result.
  - `summarize` reports repeated runs per task revision and model as counts with a 95% Wilson interval, never as a bare pass percentage, and counts excluded and not-isolated runs separately.

  `agent-evals/README.md` describes the manual-only protocol: a disposable, credential-free environment, an isolated clone without later history or a push remote, a fixed time limit, and publishing only when allowed. Nothing runs an agent in CI, and no score gates a pull request.

- **Agent evaluation tasks for audit redaction and connection cleanup (#318)** — `agent-evals/` adds `audit-category-after-comments` (#179) and `trace-cleanup-discards-connection` (#264). The first checks the audit category read past leading comments, with comments and literals kept out of the record. The second checks that a failed trace cleanup retires the shared connection, using a fake driver. Each task has evaluator-owned hidden tests that fail at its base and pass at its fix, plus the shared policy invariants. Their fixtures cover tests and docs without the source fix, an audit leak, stdout contamination, an unrelated modification and a missing *not verified* statement, and their dry-run results are real `run` output. No runtime or CI lane change.

- **Offline agent evaluation tasks and grader (#318)** — `agent-evals/` adds a versioned task format for benchmarking coding agents on frozen historical fixes, and `scripts/agent_eval.py` grades a candidate's patch, test report and dry-run result. It checks the task's evaluator-owned hidden tests at its base SHA. These include shared policy invariants: read-only by default, write mode and audit off by default, writes rejected, redacted audit records and no stdout writes. It also checks the changed-file scope, the `docs/TOOLS.md` / `docs/SECURITY_MODEL.md` and CHANGELOG updates, a policy check on the patch (stdout writes, removed read-only or write-mode guards, escalating defaults, raw SQL in the audit record or logs, hardcoded secrets) and honest live evidence: stale results, a live claim without a recorded run, or an integration test reported as offline evidence fail. Findings and errors never quote candidate text; they name the file and rule or an entry index. The tests use mocks only. The dry run passes only an allowlisted environment (no tokens, credentials or `CUBRID*` settings), disables network access through `unshare -rn` where available (`--require-isolation` makes it mandatory), bounds every command and never runs integration tests. The first task is the #295 read-only fix, with fixtures for each of these failures. `make agent-eval-check` re-grades them deterministically, and `scripts/ci_scope.py` sends every `agent-evals/` change to the unit lane, so the grader's tests run (README changes included) without a live CUBRID. No score gates a pull request, and `ci-gate` and the runtime security policy are unchanged.

- **A change to the site notice template runs its tests (#361)** — `scripts/ci_scope.py` classified `docs/overrides/` and `mkdocs.yml` as documentation only, so a pull request that changed only the notice template or its `mkdocs.yml` wiring selected no unit lane, and `tests/test_docs_channel_notice.py` did not run. Both are now tooling paths: they select the Python 3.12 unit lane and start no CUBRID. `CONTRIBUTING.md`'s lane table is updated.

- **The site notice template tests run in CI (#361)** — `tests/test_docs_channel_notice.py` skipped its seven rendering tests in every `lint-and-test` lane, because `.[dev]` did not install Jinja2 and the documentation build runs no tests. The `dev` extra now includes `jinja2>=3.1`, and the test imports it directly instead of skipping, so a lane without it fails. `THIRD_PARTY_LICENSES.md` records Jinja2 and MarkupSafe. No workflow changes.

- **`agent-review` no longer counts empty reply-only Copilot records as review rounds (#348)** — a Copilot record with no body and no thread-opening comment, such as a reply to an existing thread, is now ignored like an error or quota notice. It used to count as a summary-only round, so one substantive review plus two such records put a PR past the two-round budget and rejected valid evidence. A record that opens a thread still counts. The same change goes unchanged to the cookbook, pycubrid and sqlalchemy-cubrid copies (Refs cubrid-lab/sqlalchemy-cubrid#933).
- **`agent-review` fails closed on incomplete review-thread and commit identities (#346)** — a review thread whose first comment lacks `author`, a resolved thread that lacks `resolvedBy`, a non-neutral commit without `author` or `committer`, or any of them without a login now fails the check. Before, the identity silently became empty, so an unresolved or author-resolved security thread, or a maintainer's own commit, could be ignored. An explicit `null` (a deleted account, or a commit email linked to no account) is still accepted, and `isResolved` must be a boolean. Ported from cubrid-lab/cubrid-cookbook-python#379, so the two gate scripts again differ only in their constants block and issue number.
- **Advisory `agent-review` check for review evidence** — `.github/workflows/agent-review.yml` runs `scripts/agent_review_gate.py` from the base branch with a read-only token on every pull request and review event and reports whether GitHub's own review records meet the review route of 2026-10-15: a substantive Copilot review within the two-round AI review budget, or a maintainer's `APPROVED` review or `COMMENTED` review that opens an inline thread. Changes to `safety.py`, `database.py`, `audit.py`, `server.py`, `config.py`, `__main__.py`, `context.py`, any workflow and the gate itself need a maintainer's `APPROVED` review. Pending requests, PR-body checkboxes, summary-only bot text, other people's reviews and stale reviews never count; unresolved or author-resolved critical or security threads and missing API data fail the check. release-please PRs that change only release-please files, and Dependabot PRs, are exempt. The check is advisory: a pull request can publish a check with the same name, so it must not be made a required check until it is posted from an identity a PR cannot impersonate. `CONTRIBUTING.md` documents the rules (#317).

## [0.5.1] - 2026-10-14

### Upgrade notes

- **Owner-qualified table names on CUBRID 11.2 and later** — `all_table_names`, `filter_table_names`, `describe_table`, `table_row_counts`, `list_class_hierarchy` and the `cubrid://schema` resources now return table names as `owner.table` (for example `dba.product`) on CUBRID 11.2 and later. Clients that compared these names with bare table names must accept the owner prefix. Bare names are still accepted as input; one that several owners share now fails as ambiguous unless the configured user owns one of them. CUBRID 10.2 and 11.0 are unchanged.
- **`CALL`, `EVALUATE` and `KILL` in `execute_query` with `CUBRID_MCP_READONLY=0`** — these statements now fail before execution. Call stored functions from a `SELECT` (`SELECT my_function(…)`) and evaluate expressions with `SELECT`; `KILL` is not offered by any tool.
- **`INCR`, `DECR`, serial advances and the click counter in `execute_query` with `CUBRID_MCP_READONLY=0`** — these forms now fail before execution, as they already did in read-only mode. Use `execute_write` for writes; read a serial with `CURRENT_VALUE`.

### Removed

- **Test-only helpers left the package** — `AppContext.single()` (`cubrid_mcp_server/context.py`) and `ConnectionRegistry.names` (`cubrid_mcp_server/config.py`) were used only by the tests. The tests now build single-connection contexts with `tests/helpers.py:single_context()` and read `sorted(registry.configs)`. The server never called either helper, so its behavior is unchanged.

### Fixed

- **MCP `serverInfo.version` is the package version** — the server passes `__version__` to FastMCP, which otherwise reported its own version (for example `4.1.0`) in the `initialize` response.
- **Audit `category` ignores leading comments** — the audit log reads the statement category after stripping comments and string literals, as it already did for table identifiers, so `-- note\nSELECT …` and `/* note */ SELECT …` are `SELECT` and `/* SELECT */ DELETE …` is `DELETE`. Literals and comments are found with the same CUBRID-aware scanner as the SQL checks (`//` line comments, `\r` line ends, unterminated block comments or literals), under both `no_backslash_escapes` settings, and double-quoted text that is not a plain name is treated as a literal, so audit records never echo text that is a literal or comment under either reading.
- **SQL checks read comments, quotes and statements with CUBRID's rules** — `ensure_read_only`, `ensure_query_statement` and `ensure_write_allowed` no longer rely on `sqlparse`'s generic lexer for comment, quote and `;` boundaries, which differ from CUBRID's: `sqlparse` does not know CUBRID's `//` line comments, reads `#` and `$$ … $$` as a comment and a string where CUBRID does not, and reads a backslash as a quote escape. A comment that names an allowed keyword can no longer hide the real leading statement, and input that CUBRID would split into more than one statement is rejected. Input with an unterminated quote, or whose quote boundaries depend on the server parameter `no_backslash_escapes`, is now rejected; escape a quote by doubling the quote character used (`''` or `""`).
- **The release workflow is named `publish-pypi.yml` again** — `.github/workflows/release.yml` is renamed back to `.github/workflows/publish-pypi.yml`, the workflow filename registered as the PyPI Trusted Publisher (environment `pypi`). Under the `release.yml` name the 0.5.0 run failed at the PyPI upload with "Publisher with matching claims was not found". The shared release scripts (`release_detect.py`, `release_summary.py`, `verify_dist.py`, `pypi_duplicate_guard.py`, `reconcile_release_labels.py`) are again byte-identical with pycubrid and sqlalchemy-cubrid, and `RELEASING.md`, `CONTRIBUTING.md`, `AGENTS.md`, the `Makefile` and the workflow tests name `publish-pypi.yml`. `RELEASING.md` notes that the filename is the Trusted Publisher identity and must not be renamed. No runtime change.
- **`#`-prefixed names are one name in the side-effect check** — CUBRID accepts `#` as the first character of an identifier, but the check read `SELECT #incr(cnt) FROM t` as `#` followed by `INCR(` and rejected it as the `INCR` side effect. `#incr`, `#decr`, `#next_value` and the like are now read as single names and pass the check (on CUBRID 10.2 and 11.4 the server then reports `Function #incr is undefined` unless such a function exists). `INCR(`, `x.next_value` and the other side-effect forms are still rejected, including next to a `#` name (`SELECT #a, INCR(cnt) …`) and after a lone `#`.
- **`CUBRID_MCP_MAX_CHARS` limits the first row of a result** — `execute_query` always returned the first row whole and capped each value on its own, so a 60-column `SELECT` of `REPEAT('x', 3990)` returned 239,688 characters with `truncated: false` against the default cap of 4000. The cap now runs across the values of every row: rows are returned while they fit whole, and a first row that alone is longer is cut to the cap (later values become `…`, so it can exceed the cap by one character per later column). `truncated` is now `true` whenever a value was cut, including a single long value in a one-row result. A later row is left out rather than cut. `docs/TOOLS.md` and `docs/ko/TOOLS.md` describe how the cap is counted.
- **Table metadata is selected by owner on CUBRID 11.2 and later** — the schema tools ignored the owner, so with `dba.t` and `other.t` both present, `all_table_names()` returned `['t', 't']`, `describe_table('t')` merged the columns of both tables, and `table_row_counts()` failed for every table, because an unqualified `"t"` resolves to the configured user's own `t`. The tools now read `db_class.owner_name`, filter `db_attribute`, `db_index`, `db_index_key` and `db_direct_super_class` on owner and table name, count `"OWNER"."table"`, and return `owner.table`. An unqualified name resolves to the only table with that name, or to the configured user's own table, and otherwise fails as ambiguous. Whether the catalog has owner columns is probed once per connection, like the `db_serial` column; CUBRID 10.2 and 11.0 keep unqualified names. `docs/TOOLS.md` and `docs/ko/TOOLS.md` describe the naming, and their examples show the 11.4 output.
- **`explain_query` reads, recovers and caps like `execute_query`** — it found the leading keyword by splitting on whitespace, so `SELECT*FROM t` and `(SELECT 1)` were rejected with "only accepts SELECT or WITH" although `execute_query` runs them; it now reads the keyword with the same rules as the SQL checks. A statement the server rejects (`ProgrammingError`, `IntegrityError`, `DataError`) no longer discards the connection held for `SET TRACE ON … SHOW TRACE`: the transaction is rolled back and the session kept, as `execute_query` already did, so a mistyped query no longer forces a reconnect. The plan is now capped at `CUBRID_MCP_MAX_CHARS` and the result has a new `truncated` field. `docs/TOOLS.md` and `docs/ko/TOOLS.md` describe the behavior.

* **audit:** determine SQL category after stripping leading comments ([#283](https://github.com/cubrid-lab/cubrid-mcp-server/issues/283)) ([2c64d0f](https://github.com/cubrid-lab/cubrid-mcp-server/commit/2c64d0f74d4a3bb6fa9cc0619e4e5b05a559f492))
* **safety:** reject CALL and KILL in execute_query when read-only mode is off ([#304](https://github.com/cubrid-lab/cubrid-mcp-server/issues/304)) ([49bb56f](https://github.com/cubrid-lab/cubrid-mcp-server/commit/49bb56f3d196ce3f73de45e809da2e78a38bb4ca))
* **safety:** reject INCR and serial advances in execute_query with the whitelist off ([#305](https://github.com/cubrid-lab/cubrid-mcp-server/issues/305)) ([56c97eb](https://github.com/cubrid-lab/cubrid-mcp-server/commit/56c97eb99052f231d8103d7dbb6002153ddc03e3)), refs [#301](https://github.com/cubrid-lab/cubrid-mcp-server/issues/301) [#303](https://github.com/cubrid-lab/cubrid-mcp-server/issues/303)
* **safety:** reject INCR, DECR and serial advances in read-only queries ([#302](https://github.com/cubrid-lab/cubrid-mcp-server/issues/302)) ([d17bf58](https://github.com/cubrid-lab/cubrid-mcp-server/commit/d17bf584d9987f39752357398e5f0d05ee23f23a))
* **server:** report the package version in MCP serverInfo ([#288](https://github.com/cubrid-lab/cubrid-mcp-server/issues/288)) ([55fea91](https://github.com/cubrid-lab/cubrid-mcp-server/commit/55fea91d9428fe7b421f25564dcef0864de85b6b))
* **tools:** cap the first result row at the configured character limit ([#306](https://github.com/cubrid-lab/cubrid-mcp-server/issues/306)) ([094b3c6](https://github.com/cubrid-lab/cubrid-mcp-server/commit/094b3c6fbe74892e629284c48fe87a8e735e6578))
* **tools:** parse, keep connections and cap output in explain_query like execute_query ([#308](https://github.com/cubrid-lab/cubrid-mcp-server/issues/308)) ([75dd0cc](https://github.com/cubrid-lab/cubrid-mcp-server/commit/75dd0cc4de2dcb9d16fa40811edd154e96142c69))
* **tools:** qualify table metadata by owner on CUBRID 11.2 and later ([#307](https://github.com/cubrid-lab/cubrid-mcp-server/issues/307)) ([6f8a60f](https://github.com/cubrid-lab/cubrid-mcp-server/commit/6f8a60f602f657b42ed27836fe025836ffc13f28))

### Security

- **Read-only mode rejects `INCR`, `DECR`, serial advances and the click counter** — `ensure_read_only` checked only `sqlparse` keyword tokens, so `SELECT INCR(cnt) …`, `DECR(…)`, `serial.NEXT_VALUE`, `serial.NEXTVAL`, `SERIAL_NEXT_VALUE(serial, n)` and `SELECT … WITH INCREMENT FOR col` / `WITH DECREMENT FOR col` passed `execute_query` and `explain_query` and changed data. The rollback after the read does not undo these changes, and a `SELECT`-only grant does not prevent them: on CUBRID 11.4 a user granted only `SELECT` on a table increased a column in it and advanced a serial it had no grant on. Read-only mode now rejects these names when they are called or used as an attribute, in any case, bare or quoted (`"INCR"`, `[incr]`, `` `incr` ``), with whitespace or comments in between, anywhere in the statement, including subqueries and CTEs; string literals and longer names such as `incr_total` are not matched. `CURRENT_VALUE`, `CURRVAL` and `SERIAL_CURRENT_VALUE` stay allowed. A qualified column with one of these names (`t.next_value`) is now rejected. `docs/SECURITY_MODEL.md`, `SECURITY.md`, `docs/TOOLS.md` and the README say that a `SELECT`-only grant does not stop them.
- **No tool can change the session user** — with `CUBRID_MCP_READONLY=0`, `execute_query` accepted `CALL`, `EVALUATE` and `KILL`, because none of them was in its reject list. `CALL login('dba', '') ON CLASS db_user` returned a row and switched the cached shared session to `dba` for every later tool call, including `execute_write`; `KILL` ends other sessions' transactions. `execute_query` now rejects all three with `CUBRID_MCP_READONLY=0`. `execute_write` (`INSERT`/`UPDATE`/`DELETE` only) and `explain_query` (`SELECT`/`WITH` only) already rejected them, and on CUBRID 10.2 and 11.4 the server rejects `login` called inside a `SELECT`, `INSERT`, `UPDATE` or `DELETE`. All three checks now also match the first word of the statement: `sqlparse` reads `KILL` and `EVALUATE` as names, so `KILL (SELECT 1)` and `EVALUATE (SELECT 1)` passed read-only mode as a `SELECT`, and `EVALUATE (UPDATE …)` passed the write check as an `UPDATE`. `LOCK` is not a CUBRID statement (a syntax error on 10.2 and 11.4) and `GET` only reads a server setting, so neither is added. `README.md`, `SECURITY.md`, `docs/SECURITY_MODEL.md`, `docs/TOOLS.md`, `llms.txt` and the Korean translations list the new keywords.
- **`execute_query` stays read-only with `CUBRID_MCP_READONLY=0`** — with the whitelist off, `execute_query` matched only the leading keyword, so `SELECT INCR(cnt) …`, `DECR(…)`, `serial.NEXT_VALUE`, `serial.NEXTVAL`, `SERIAL_NEXT_VALUE(serial, n)` and `SELECT … WITH INCREMENT FOR col` / `WITH DECREMENT FOR col` ran and changed data that the rollback after the read does not undo. `docs/TOOLS.md`, `docs/SECURITY_MODEL.md` and the tool description said `execute_query` is read-only in that mode. It now rejects these forms with the same check as read-only mode, and the error points to `execute_write`. `README.md`, `SECURITY.md`, `docs/SECURITY_MODEL.md`, `docs/TOOLS.md`, `llms.txt` and the Korean translations are updated to match.

### Documentation

- **Abandoned release without a tag** — RELEASING.md's abandoned-version recovery now says to set the top-level `last-release-sha` in `release-please-config.json` to the abandoned merge SHA before preparing the next release. Otherwise release-please 17.6.0 falls back to `bootstrap-sha` and lists every commit since then again. The recovery also says to fold the unpublished section under `autorelease: review` and to remove the override after the next release is tagged. sqlalchemy-cubrid and pycubrid document the same recovery (cubrid-lab/sqlalchemy-cubrid#912, cubrid-lab/pycubrid#930).
- **The README and the documentation site show the CUBRID Lab repository icon (#310)** — `README.md` and the Korean `docs/README.ko.md` open with the cubrid-mcp-server MCP icon, centered and without a caption, and the documentation site uses it as its header logo and favicon. All of them load the SVG from one immutable [cubrid-lab/brand](https://github.com/cubrid-lab/brand) commit.
- **Korean README lists the related projects** — `docs/README.ko.md` now has the Related Projects section (pycubrid, sqlalchemy-cubrid, cubrid-cookbook-python) that the English README already had.
- **README demo GIF recorded from a real MCP session** — `docs/demo.gif` was rendered from a script of hard-coded output lines (`demos/mcp-demo.json`, `demos/render_gif.py`), which also showed a stale version. It is now a terminal recording of `demos/mcp_demo.py`, an MCP stdio client that lists the tools, calls `all_table_names` and sends a `DROP TABLE` that `execute_query` rejects; `demos/record_demo.sh` records it with asciinema and agg. The VHS tape `demos/mcp-demo.tape`, which printed a hard-coded tool count, and the scripted renderer are removed. The Claude Desktop recording and the docs-site video remain to be recorded by hand.
- **Per-tool JSON response examples in `docs/TOOLS.md`** — every tool, including `execute_write`, now has a response example captured from real tool calls over MCP stdio against the `cubrid/cubrid:11.4` Docker image with a small demo schema (shown on the page): truncation flags for `execute_query`, `null` row counts with `error` for `table_row_counts`, the `affected_rows` result of `execute_write`, and rejected calls for `execute_query` and `execute_write`. The Korean `docs/ko/TOOLS.md` has the same examples.

* add per-tool JSON response examples to TOOLS.md ([#285](https://github.com/cubrid-lab/cubrid-mcp-server/issues/285)) ([d88b998](https://github.com/cubrid-lab/cubrid-mcp-server/commit/d88b99820ed1afa6392bb574762d6917dbdc7aad))
* add Related Projects to the Korean README and test the empty password ([#293](https://github.com/cubrid-lab/cubrid-mcp-server/issues/293)) ([908f834](https://github.com/cubrid-lab/cubrid-mcp-server/commit/908f8348650b298db257c65c1639869e07b3709e))
* **agents:** refresh the module list and tool surface in AGENTS.md ([#289](https://github.com/cubrid-lab/cubrid-mcp-server/issues/289)) ([d10f0bc](https://github.com/cubrid-lab/cubrid-mcp-server/commit/d10f0bc46cbcbef3a3a94393a1317f3a61c6c64d))
* **brand:** show the centered repository icon in the README and docs site ([#316](https://github.com/cubrid-lab/cubrid-mcp-server/issues/316)) ([666174d](https://github.com/cubrid-lab/cubrid-mcp-server/commit/666174d30abeab16b561551bd938bed0bd7b7669)), refs [#310](https://github.com/cubrid-lab/cubrid-mcp-server/issues/310)
* record the README demo GIF from a real MCP session ([#287](https://github.com/cubrid-lab/cubrid-mcp-server/issues/287)) ([f46426b](https://github.com/cubrid-lab/cubrid-mcp-server/commit/f46426b30a9637537f93102a9d62c8e5087acb7f))
* **release:** set last-release-sha when an abandoned release has no tag ([#323](https://github.com/cubrid-lab/cubrid-mcp-server/issues/323)) ([a4ffb9b](https://github.com/cubrid-lab/cubrid-mcp-server/commit/a4ffb9ba3dac79c7afb4c94f5bc9b189298b9f65))

### Tests

- **Empty `CUBRID_PASSWORD` is covered** — `tests/test_config.py` checks that an empty password is accepted, as CUBRID's default `dba` user has none.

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

- **Named-connection write limitation in this version** — The new `execute_write` tool does not correctly honor the named `connection` argument or each connection's write/audit flags in v0.3.0. The behavior was corrected in v0.3.1; use v0.3.1 or later before relying on named-connection write isolation ([PR #133](https://github.com/cubrid-lab/cubrid-mcp-server/pull/133), [v0.3.1 fix](https://github.com/cubrid-lab/cubrid-mcp-server/pull/138)) by @yeongseon.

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
