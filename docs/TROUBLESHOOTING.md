# Troubleshooting

> 한국어: [문제 해결](ko/TROUBLESHOOTING.md)

Symptom → cause → fix for the most common problems.

## Find your error message

Tool results name only the kind of error, so that database details do not reach the model; the cause is in the server's error output (stderr). Look up the literal message you see:

| Message | Where it appears | Section |
|---|---|---|
| `configuration error: missing required environment variable: CUBRID_HOST` (or another `CUBRID_*` name) | Server's error output at startup; the client shows the server as failed | [The client cannot connect to the server](#the-client-cannot-connect-to-the-server) |
| `failed to connect to CUBRID (details are in the server's stderr log; see https://cubrid-lab.github.io/cubrid-mcp-server/TROUBLESHOOTING/)` | Result of any tool call, and the `error` of a `health_check` result | [CUBRID connection refused](#cubrid-connection-refused) |
| `health_check` → `{"ok":false,"error":"OperationalError"}` (or another exception class name) | `health_check` result when a connection that was already open stops answering | [CUBRID connection refused](#cubrid-connection-refused) |
| `query failed: ProgrammingError` | `execute_query` result | [Permission denied on queries](#permission-denied-on-queries) |
| `query failed: OperationalError` | `execute_query` result | [CUBRID connection refused](#cubrid-connection-refused) |
| `query exceeded timeout of 30s (CUBRID_MCP_QUERY_TIMEOUT)` | `execute_query` result | [Query timeout semantics](#query-timeout-semantics) |
| `DELETE is not permitted in read-only mode; allowed statements: ...` (or another keyword) | `execute_query` result | [Read-only rejection](#read-only-rejection) |
| No message: the server shows as connected, but every tool fails | MCP client | [Server shows as connected, but every tool fails](#server-shows-as-connected-but-every-tool-fails) |

Releases that predate the stderr-log hint show only `failed to connect to CUBRID`, and their `health_check` returns `{"ok":false,"error":"DatabaseError"}` for the same failure.

The [Quick Start's failure table](quickstart.md#if-something-fails) lists the same messages with the causes printed in the server's error output.


## Confirming the install without a database

**Symptom:** you want to know whether `uvx`/`pipx` installed the server and which version it is, before configuring CUBRID.

Run `cubrid-mcp-server --help` or `cubrid-mcp-server --version`. Both exit 0, print to stderr, and never open a database connection. If instead you see `configuration error: missing required environment variable: …`, an older build is on your `PATH` — upgrade the package or point the client at the new console script.

## The client cannot connect to the server

**Symptom:** the MCP client shows the server as failed or unavailable.

- **`uvx` not found.** The client launches `uvx cubrid-mcp-server` — install [uv](https://docs.astral.sh/uv/) so `uvx` is on the client's `PATH`, or use an absolute path in the client config (`"command": "/home/you/.local/bin/uvx"`).
- **Environment variables missing.** `CUBRID_HOST`, `CUBRID_USER`, `CUBRID_PASSWORD`, and `CUBRID_DATABASE` must be present in the client's `env` block — a plain terminal export is not visible to GUI apps like Claude Desktop.
- **Config file location.** Claude Desktop reads `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS and `%APPDATA%\Claude\claude_desktop_config.json` on Windows (Settings → Developer → Edit Config opens it); Claude Code reads `.mcp.json` at the project root; Cursor reads `.cursor/mcp.json`. After editing, restart the client.

## Server shows as connected, but every tool fails

**Symptom:** the MCP client lists the server and its tools, but every tool call fails (for example with `failed to connect to CUBRID (details are in the server's stderr log; …)`).

The server starts without contacting the database: it opens the CUBRID connection on the first tool call, as the `configured connections: …` line it writes to its error output at startup says. A running server therefore proves only that the configuration was read, not that CUBRID is reachable or the credentials are valid. Call `health_check` and read the server's error output, then work through [CUBRID connection refused](#cubrid-connection-refused).

## CUBRID connection refused

**Symptom:** tools fail with connection or operational errors.

- **Wrong port.** The server connects to the CUBRID **broker** on port 33000 (`CUBRID_PORT`), not the manager port 1523.
- **Database does not exist.** Create it first (`cubrid createdb`) or point `CUBRID_DATABASE` at an existing database.
- **CUBRID still starting.** A fresh CUBRID container takes a while to accept connections — the broker accepts TCP slightly after the engine is up. Wait for readiness (e.g. the docker-compose healthcheck) before starting queries. `health_check` verifies connectivity on demand.
- **Credentials.** `CUBRID_USER`/`CUBRID_PASSWORD` must be valid for the server's dedicated read-only account. In a local docker lab, `dba` with an empty password is the image's administrator account: use it only to create that account (Quick Start [Step 3](quickstart.md#step-3-prepare-the-sample-table-and-the-read-only-account)), never as the server's `CUBRID_USER`.
- **Slow or distant broker.** Opening a connection gives up after `CUBRID_MCP_CONNECT_TIMEOUT` seconds (default 10). Raise it for a broker reached over a slow link (per connection: `CUBRID_<NAME>_MCP_CONNECT_TIMEOUT`).

## Permission denied on queries

**Symptom:** authorization errors on `SELECT` statements.

The CUBRID user lacks grants. CUBRID grants privileges **per table** — there is no schema-wide `db.*` grant. Create a user and grant `SELECT` on each table the model may read; see the [Security Model](SECURITY_MODEL.md#layer-1).

## Read-only rejection

**Symptom:** `execute_query` rejects a statement.

By design. Do not fix a rejection by using `dba`, granting more privileges or setting `CUBRID_MCP_READONLY=0`. The whitelist allows only `SELECT`, `SHOW`, `DESC`, `DESCRIBE`, and `WITH`; multi-statement input is always rejected. CUBRID has no `EXPLAIN` statement; use the `explain_query` tool for execution plans. For writes, use [opt-in write mode](SECURITY_MODEL.md#layer-2b) instead of disabling the whitelist. `CUBRID_MCP_READONLY=0` is only for the narrow case the [Security Model](SECURITY_MODEL.md#layer-2) describes: the DB user is already read-only and you need a result-set statement the parser misclassifies.

## Output looks cut off

**Symptom:** `execute_query` results end abruptly or report truncation.

Row and character caps protect the model's context window. Raise `CUBRID_MCP_MAX_ROWS` (default 1000) or `CUBRID_MCP_MAX_CHARS` (default 4000) if you need more, or narrow the query.

## Query timeout semantics

**Symptom:** long-running queries abort after ~30s.

`CUBRID_MCP_QUERY_TIMEOUT` (default 30) is a **socket read timeout**, not a true server-side statement timeout: if the server sends no data within the window, the query is aborted and the connection reset. Tune it per workload (and per connection via `CUBRID_<NAME>_MCP_QUERY_TIMEOUT`).

<a id="no-logs-anywhere"></a>

## No logs anywhere / server output looks like JSON garbage

The server speaks MCP stdio: `stdout` carries the protocol stream, and **all logging goes to stderr**. Look at the client's MCP log pane (or launch the server manually and redirect `2>server.log`). Never add `print()` to stdout in customizations — it corrupts the protocol stream and breaks the connection.

**Claude Desktop** has no terminal: it writes each stdio server's stderr to a file named `mcp-server-SERVERNAME.log`, so with the `cubrid` key used in the README the file is `mcp-server-cubrid.log` in:

- macOS: `~/Library/Logs/Claude`
- Windows: `%APPDATA%\Claude\logs`
- Linux: `~/.config/Claude/logs`

These locations come from the MCP guide [Connect to local MCP servers](https://modelcontextprotocol.io/docs/develop/connect-local-servers). The log can include SQL text, so do not paste it into public issues.

## Audit log not appearing

Set `CUBRID_MCP_AUDIT_LOG=1` (opt-in, off by default). With multiple connections, enable it per connection via `CUBRID_<NAME>_MCP_AUDIT_LOG`. Records are JSON lines on **stderr** — they never appear on stdout. See the [Security Model](SECURITY_MODEL.md#layer-4).
