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
