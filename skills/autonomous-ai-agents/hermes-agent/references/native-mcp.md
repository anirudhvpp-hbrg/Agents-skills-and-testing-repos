# Native MCP Client

Hermes Agent has a built-in MCP client that connects to MCP servers at startup, discovers their tools, and makes them available as first-class tools the agent can call directly. No bridge CLI needed -- tools from MCP servers appear alongside built-in tools like `terminal`, `read_file`, etc.

## When to Use

Use this whenever you want to:
- Connect to MCP servers and use their tools from within Hermes Agent
- Add external capabilities (filesystem access, GitHub, databases, APIs) via MCP
- Run local stdio-based MCP servers (npx, uvx, or any command)
- Connect to remote HTTP/StreamableHTTP MCP servers
- Have MCP tools auto-discovered and available in every conversation

For ad-hoc, one-off MCP tool calls from the terminal without configuring anything, see the `mcporter` skill instead.

## Prerequisites

- **MCP Python dependencies** — included in the standard PM install through the `all` extra. Use PM to add the `mcp` extra.
- **Node.js** -- required for `npx`-based MCP servers (most community servers)
- **uv** -- required for `uvx`-based MCP servers (Python-based servers)

Install the MCP SDK:

```bash
python -c "import pm; pm.sync_venv(['mcp'], explicit=True)"
```

## Quick Start

Add MCP servers to `~/.hermes/config.yaml` under the `mcp_servers` key:

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]
```

Restart Hermes Agent. On startup it will:
1. Connect to the server
2. Discover available tools
3. Register them with the prefix `mcp_time_*`
4. Inject them into all platform toolsets

You can then use the tools naturally -- just ask the agent to get the current time.

## Configuration Reference

Each entry under `mcp_servers` is a server name mapped to its config. There are two transport types: **stdio** (command-based) and **HTTP** (url-based).

### Stdio Transport (command + args)

```yaml
mcp_servers:
  server_name:
    command: "npx"             # (required) executable to run
    args: ["-y", "pkg-name"]   # (optional) command arguments, default: []
    env:                       # (optional) environment variables for the subprocess
      SOME_API_KEY: "value"
    timeout: 120               # (optional) per-tool-call timeout in seconds, default: 120
    connect_timeout: 60        # (optional) initial connection timeout in seconds, default: 60
```

### HTTP Transport (url)

```yaml
mcp_servers:
  server_name:
    url: "https://my-server.example.com/mcp"   # (required) server URL
    headers:                                     # (optional) HTTP headers
      Authorization: "Bearer sk-..."
    timeout: 180               # (optional) per-tool-call timeout in seconds, default: 120
    connect_timeout: 60        # (optional) initial connection timeout in seconds, default: 60
```

### All Config Options

| Option            | Type   | Default | Description                                       |
|-------------------|--------|---------|---------------------------------------------------|
| `command`         | string | --      | Executable to run (stdio transport, required)     |
| `args`            | list   | `[]`    | Arguments passed to the command                   |
| `env`             | dict   | `{}`    | Extra environment variables for the subprocess    |
| `url`             | string | --      | Server URL (HTTP transport, required)             |
| `headers`         | dict   | `{}`    | HTTP headers sent with every request              |
| `timeout`         | int    | `120`   | Per-tool-call timeout in seconds                  |
| `connect_timeout` | int    | `60`    | Timeout for initial connection and discovery      |

Note: A server config must have either `command` (stdio) or `url` (HTTP), not both.

## How It Works

### Startup Discovery

When Hermes Agent starts, `discover_mcp_tools()` is called during tool initialization:

1. Reads `mcp_servers` from `~/.hermes/config.yaml`
2. For each server, spawns a connection in a dedicated background event loop
3. Initializes the MCP session and calls `list_tools()` to discover available tools
4. Registers each tool in the Hermes tool registry

### Tool Naming Convention

MCP tools are registered with the naming pattern:

```
mcp__{server_name}__{tool_name}
```

Double underscores on both sides. (Older write-ups show the single-underscore `mcp_{server}_{tool}` form; the registered names you actually see are `mcp__github__list_issues`, so match that when filtering a tool list.) Hyphens and dots in names are replaced with underscores for LLM API compatibility.

Examples:
- Server `github`, tool `list_issues` → `mcp__github__list_issues`
- Server `my-api`, tool `fetch.data` → `mcp__my_api__fetch_data`

### Auto-Injection

After discovery, MCP tools are automatically injected into all `hermes-*` platform toolsets (CLI, Discord, Telegram, etc.). This means MCP tools are available in every conversation without any additional configuration.

### Connection Lifecycle

- Each server runs as a long-lived asyncio Task in a background daemon thread
- Connections persist for the lifetime of the agent process
- If a connection drops, automatic reconnection with exponential backoff kicks in (up to 5 retries, max 60s backoff)
- On agent shutdown, all connections are gracefully closed

### Idempotency

`discover_mcp_tools()` is idempotent -- calling it multiple times only connects to servers that aren't already connected. Failed servers are retried on subsequent calls.

## Transport Types

### Stdio Transport

The most common transport. Hermes launches the MCP server as a subprocess and communicates over stdin/stdout.

```yaml
mcp_servers:
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/home/user/projects"]
```

The subprocess inherits a **filtered** environment (see Security section below) plus any variables you specify in `env`.

### HTTP / StreamableHTTP Transport

For remote or shared MCP servers. Requires the `mcp` package to include HTTP client support (`mcp.client.streamable_http`).

```yaml
mcp_servers:
  remote_api:
    url: "https://mcp.example.com/mcp"
    headers:
      Authorization: "Bearer sk-..."
```

If HTTP support is not available in your installed `mcp` version, the server will fail with an ImportError and other servers will continue normally.

## Security

### Environment Variable Filtering

For stdio servers, Hermes does NOT pass your full shell environment to MCP subprocesses. Only safe baseline variables are inherited:

- `PATH`, `HOME`, `USER`, `LANG`, `LC_ALL`, `TERM`, `SHELL`, `TMPDIR`
- Any `XDG_*` variables
- **Windows only, and load-bearing:** `SystemRoot`, `WINDIR`, `SystemDrive`, `TEMP`, `TMP`, `COMSPEC`, `PATHEXT`, `USERPROFILE`, `APPDATA`, `LOCALAPPDATA`, `PROGRAMFILES*`, `COMPUTERNAME`, `USERNAME`, `USERDOMAIN` and similar OS/location vars (`_SAFE_ENV_KEYS_CASE_INSENSITIVE` in `tools/mcp_tool_config.py`).

`SystemRoot` decides whether a Go-based server can reach the network at all on Windows: without it Go's resolver fails every lookup with `getaddrinfow: A non-recoverable error occurred during a database lookup`, which looks like an auth or firewall fault but is neither. When you hand-probe a stdio server instead of going through Hermes, build the child env with `_build_safe_env()` (see `scripts/mcp_stdio_probe.py`) rather than a pasted `{"PATH": ...}` that silently omits these.

All other environment variables (API keys, tokens, secrets) are excluded unless you explicitly add them via the `env` config key. This prevents accidental credential leakage to untrusted MCP servers.

```yaml
mcp_servers:
  some_server:
    command: "npx"
    args: ["-y", "some-mcp-server"]
    env:
      # Only this token is passed to the subprocess. The VALUE lives in
      # $HERMES_HOME/.env under the same name; config.yaml keeps the reference.
      SOME_API_KEY: "${SOME_API_KEY}"
```

### Credential Stripping in Error Messages

If an MCP tool call fails, any credential-like patterns in the error message are automatically redacted before being shown to the LLM. This covers:

- GitHub PATs (`ghp_...`)
- OpenAI-style keys (`sk-...`)
- Bearer tokens
- Generic `token=`, `key=`, `API_KEY=`, `password=`, `secret=` patterns

## Troubleshooting

### "MCP SDK not available -- skipping MCP tool discovery"

The `mcp` Python package is not installed. Install it:

```bash
python -c "import pm; pm.sync_venv(['mcp'], explicit=True)"
```

### "No MCP servers configured"

No `mcp_servers` key in `~/.hermes/config.yaml`, or it's empty. Add at least one server.

### "Failed to connect to MCP server 'X'"

Common causes:
- **Command not found**: The `command` binary isn't on PATH. Ensure `npx`, `uvx`, or the relevant command is installed.
- **Package not found**: For npx servers, the npm package may not exist or may need `-y` in args to auto-install.
- **Timeout**: The server took too long to start. Increase `connect_timeout`.
- **Port conflict**: For HTTP servers, the URL may be unreachable.

### "MCP server 'X' requires HTTP transport but mcp.client.streamable_http is not available"

If the MCP dependencies are damaged, rebuild the recorded environment through PM:

```bash
hermes pm repair
```

### Tools not appearing

- Check that the server is listed under `mcp_servers` (not `mcp` or `servers`)
- Ensure the YAML indentation is correct
- Look at Hermes Agent startup logs for connection messages
- Tool names are prefixed with `mcp__{server}__{tool}` (double underscores) -- look for that pattern

### Connection keeps dropping

The client retries up to 5 times with exponential backoff (1s, 2s, 4s, 8s, 16s, capped at 60s). If the server is fundamentally unreachable, it gives up after 5 attempts. Check the server process and network connectivity.

## Examples

### Time Server (uvx)

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]
```

Registers tools like `mcp_time_get_current_time`.

### Filesystem Server (npx)

```yaml
mcp_servers:
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/home/user/documents"]
    timeout: 30
```

Registers tools like `mcp_filesystem_read_file`, `mcp_filesystem_write_file`, `mcp_filesystem_list_directory`.

### GitHub Server (official `github/github-mcp-server`)

Take the release binary for the platform from `github/github-mcp-server` — on Windows `github-mcp-server_Windows_x86_64.zip` unpacks to one `.exe`, so neither Docker nor Node is needed. Then:

```yaml
mcp_servers:
  github:
    command: C:/path/to/github-mcp-server.exe
    args:
      - stdio
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: ${GITHUB_MCP_TOKEN}   # value in .env
    enabled: true
```

Registers ~50 tools named `mcp__github__<tool>` (`get_me`, `list_issues`, `issue_write`, `pull_request_read`, `create_or_update_file`, `search_code`, `search_repositories`, …). A fine-grained PAT with the repo/org scopes you need is the durable credential; an existing Git Credential Manager OAuth token works as the bearer token as a stopgap — read it without printing it via `printf 'protocol=https\nhost=github.com\n\n' | git credential fill`, whose scopes are typically `gist, repo, workflow` (no `read:org`, no projects) and which expires.

Do not configure `@modelcontextprotocol/server-github` from npx: that package is archived and lags the GitHub API.

### Remote HTTP Server

```yaml
mcp_servers:
  company_api:
    url: "https://mcp.mycompany.com/v1/mcp"
    headers:
      Authorization: "Bearer sk-xxxxxxxxxxxxxxxxxxxx"
      X-Team-Id: "engineering"
    timeout: 180
    connect_timeout: 30
```

### Multiple Servers

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]

  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed/dir"]

  other_api:
    command: "npx"
    args: ["-y", "some-mcp-server"]
    env:
      SOME_API_KEY: "${SOME_API_KEY}"

  company_api:
    url: "https://mcp.internal.company.com/mcp"
    headers:
      Authorization: "Bearer sk-xxxxxxxxxxxxxxxxxxxx"
    timeout: 300
```

All tools from all servers are registered and available simultaneously. Each server's tools are prefixed with its name to avoid collisions.

## Adding a Server to a Live Install

Two front doors; pick by whether the server is in the Nous catalog.

1. **Catalog server — always check this first, for any commercial vendor.** `hermes mcp catalog` prints the whole list with status, then `hermes mcp install <slug>`. Grep it before you type a URL: the manifest already carries the endpoint, the transport, the auth type, the tool exclude list and the post-install notes, so installing from the catalog is one command with nothing hand-typed. `manage_connections(action="install", connectors=[{"name": "<slug>", "mcp": true}])` is the same thing when a card is available. **Do not check an MCP server with `action="status"`** — that action enumerates *hosted connectors* only, so an MCP name comes back as `'<name>' is not a connector slug; use box`, which reads like a wrong server name when the real fault is the wrong API. Read MCP state from `mcp list` (configured + enabled) and `mcp test <name>` (connect + discover + real tool list), and leave `status`/`connect` to hosted accounts. A refused slug comes back with the entire catalog list, so a refusal doubles as catalog enumeration.

   `mcp install` is **not** discovery-first — it writes config and returns without a TTY prompt. Only `mcp add` needs piped input (see below). Do not pipe `Y` into `install` out of habit; it is ignored harmlessly but signals the wrong expectation.

   **`tools.exclude` is matched case-sensitively against the server's own tool names, so a manifest written in CamelCase excludes nothing.** A catalog entry listing `GetUsageAndQuota` never matches a server that reports `get_usage_and_quota`, and both reports lie about it: `mcp install` prints "Applied manifest exclude list (4 entries)" and `mcp list` prints "-4 excluded", because both report the config's intent, not the filter's effect. Entries are exact names or fnmatch globs (`matches_name_filter` in `tools/mcp_tool_schema.py`), and the glob form is case-sensitive too. After installing any catalog server, take the real count from `scripts/mcp_remote_probe.py <name>` (it prints `tools: N` plus every name) and compare with total-minus-excluded; when they disagree, rewrite the list in the server's own spelling through the CLI — `mitra config set mcp_servers.<name>.tools.exclude '["get_usage_and_quota", "list_file_requests"]'` accepts a JSON array — then read it back with `mitra config get`. Filtering happens at registration, so it takes effect in the next session. The manifest is an upstream file: override in your own config and report the spelling bug rather than leaving a claimed exclusion unapplied.
2. **Not in the catalog — most bespoke/self-hosted servers, and GitHub** — configure the native client directly. Do it through the CLI, never by hand-editing `config.yaml`:

```bash
# Resolve the live interpreter first; do not assume a remembered install path.
PY="$(dirname "$(command -v mitra)")/python"      # or "$(dirname "$(command -v hermes)")/python"

"$PY" -m hermes_cli.main mcp add github \
  --command "C:/path/to/github-mcp-server.exe" \
  --env GITHUB_PERSONAL_ACCESS_TOKEN='${GITHUB_MCP_TOKEN}' \
  --args stdio
```

- `--args` must be LAST on the line; `--command`, `--env`, `--connect-timeout` are order-free.
- `mcp add` is discovery-first: it connects, prints the discovered tool list, then asks `Enable all N tools? [Y/n/select]:`. With no TTY it cancels and saves nothing — pipe the answer, `printf 'Y\n' | "$PY" -m hermes_cli.main mcp add ...`. Success prints `✓ Saved '<name>' to <config.yaml> (N/N tools enabled)`.
- Keep the credential out of `config.yaml`: append it to `$HERMES_HOME/.env` (back the file up first) and pass the reference `'${VAR}'` single-quoted so the shell does not expand it. The CLI stores the placeholder; both the discovery probe and runtime resolve it from `.env`.
- Prefer the vendor's own stdio binary or hosted HTTP endpoint over an old npx community package.

The `mcp` SDK is an extra, not a default in every install — if `import mcp` fails in the live venv, add it to that interpreter (`uv pip install --python "$PY" mcp`) before assuming anything else is wrong.

**Resolve the live interpreter before installing, and prove it is the right one.** Importing `hermes_cli.main` swaps `sys.path` to the *managed* environment (on Windows `%LOCALAPPDATA%/…/installs/<id>/environments/<id>/venv/Lib/site-packages`), so a package installed into the bootstrap tree (`vendor/<product>/.venv`, a stale fork checkout) is invisible to the CLI and to the gateway. The tell is a split verdict between two probes run in the same venv: `python -c "import tools.mcp_tool as t; t._ensure_mcp_sdk(); print(t._MCP_HTTP_AVAILABLE)"` prints `True`, while `python -c "import hermes_cli.main, tools.mcp_tool as t; print(t._MCP_HTTP_AVAILABLE)"` prints `False`. Trust the second — it reproduces the order the CLI runs in — and install into the managed venv with `uv pip install --python <managed venv python> 'mcp[cli]'`. Availability also needs `mcp.client.streamable_http` to expose `streamable_http_client` (mcp ≥ 1.24) or the legacy `streamablehttp_client`; `_ensure_mcp_sdk()` decides that at import and caches it for the process, so a stale half-install shows up as "requires HTTP transport" even after the module is repaired.

**Do not upgrade a package whose DLL is loaded by the running gateway.** uv uninstalls before it installs, so `pywin32` stops at `pywintypes314.dll: Access is denied` and aborts mid-transaction, leaving an empty `.dist-info` and a package whose modules no longer import (`ModuleNotFoundError: No module named 'pywintypes'`) — which then presents as an MCP SDK fault. Repair in place rather than stopping the gateway: rewrite `site-packages/pywin32.pth` with the lines `win32`, `win32\lib`, `Pythonwin`, recreate `pywin32-311.dist-info/{METADATA,WHEEL,INSTALLER,RECORD}`, and verify with `import pywintypes, win32api`. Install a *new* package while the gateway is live; defer *upgrades* of already-loaded packages.

### OAuth remote servers (browser or device flow)

A catalog entry declaring `auth: {type: oauth}` (Dropbox, Figma, Notion, Linear, …) is only *configured* after `mcp install`. The token is acquired separately, and `mcp test` / `mcp list` will not fetch it:

```bash
"$PY" -m hermes_cli.main mcp login <name> --flow browser   # or --flow device
```

- Run it as a background process with output redirected to a file, then poll that file. The browser flow prints an authorize URL, opens a browser, and waits for the local callback. It can finish in seconds when that browser already holds a signed-in session, so poll before concluding it is waiting on the user, and never block a foreground call on it. **A fast completion is not self-approval.** A client that dynamic registration created seconds earlier cannot have been pre-authorized, so a consent form was submitted in that browser — by the user, or by autofill/an extension acting for them. Report it as "you approved it in <browser> at HH:MM", never as "no auth needed" or "it authorized itself".
- If it does stall, the run is still live: hand the printed URL to the user, or let them paste the `?code=...&state=...` redirect back (the prompt also accepts `skip`). Do not kill the process before the callback lands — a half-finished flow leaves client registration behind.
- Artifacts land in `$HERMES_HOME/mcp-tokens/`: `<name>.json` (access token, `refresh_token`, granted `scope`, `expires_at`), `<name>.client.json` (dynamic client registration), `<name>.meta.json` (authorization-server metadata). Access tokens are short-lived (Dropbox: 4 h) and Hermes refreshes them at runtime, so a past `expires_at` is not a broken install — a hand probe must read the token file fresh rather than reuse a remembered value.
- **Name the account that got bound.** An OAuth flow silently adopts whatever identity the browser session already holds, so a personal account gets connected where a work account was meant. Call an identity tool (`who_am_i`, `get_me`, `current_user`) as part of the connect and state the account/email in the reply, not just "connected".
- **Report the granted scope, not just success.** `mcp-tokens/<name>.json` carries `scope`. A server granted `files.content.write` / `sharing.write` can move, delete and share — say that in one line, because the user consented to it without reading the consent screen, and it changes how safe it is to point the server at client material.

#### When the user asks how it connected ("how did you connect with no auth?")

A genuine OAuth grant has a two-sided paper trail; reconstruct both before answering, and quote timestamps:

- **Client side — `$HERMES_HOME/logs/agent.log`**, one httpx line per call: `POST <url> → 401 Unauthorized` (no token yet), the `.well-known/oauth-protected-resource` and `.well-known/oauth-authorization-server` discovery GETs, `POST .../oauth2/register → 201 Created` (dynamic client registration, i.e. the client is brand new and cannot be pre-approved), `POST <token_endpoint> → 200` (the authorization code was exchanged), then an authenticated `POST <url>` with the tool count. A token file whose mtime falls in that window completes the picture.
- **Human side — browser history.** Copy `…/User Data/Default/History` first (the live SQLite file is locked) and join `visits` to `urls` for the authorize URL and the `127.0.0.1:<port>/callback?code=...` URL. Chrome's transition core tells you how each page was reached: `START_PAGE` (transition & 0xFF == 6) means the CLI launched the page; `FORM_SUBMIT` (7) on the callback means a consent button was pressed; a `LINK` core on the callback would instead mean a server redirect and no human involvement. All times land in the same second as the token exchange.

Then state the limit of the evidence: it proves a consent form was submitted, not whose hand submitted it. Ask before writing "you clicked". The failure this prevents is answering a fair question with reassurance — "it just worked" — when the logs show a grant you did not obtain yourself.

### Verify without restarting the gateway

Tools only register at agent startup, but the connection is provable in place, and only a real tool call proves credentials (discovery succeeds even when the token is rejected):

```bash
"$PY" -m hermes_cli.main mcp list                        # configured + enabled
"$PY" -m hermes_cli.main mcp test <name>                 # connect + discover, real code path
"$PY" scripts/mcp_stdio_probe.py <name> --tool <tool> --args '{...}'   # a real, authenticated call
```

`mcp_stdio_probe.py` is stdio only. For a `url` server — which is every OAuth one — use `scripts/mcp_remote_probe.py <name> --tool <tool> --args '{...}'`: it reads the endpoint from config and the bearer token from `$HERMES_HOME/mcp-tokens/<name>.json`, then speaks raw JSON-RPC over streamable HTTP (`initialize` → `notifications/initialized` → `tools/list` → `tools/call`). It is stdlib-only by design.

Do not hand-write an `mcp.client.streamable_http` client to check a server. The symbol and its signature move between SDK releases — older builds expose `streamablehttp_client(url, headers=...)`, mcp 2.x exposes `streamable_http_client(url, http_client=...)` which takes a pre-built httpx client and rejects a `headers` kwarg — so the probe ends up debugging the SDK instead of the server. Raw JSON-RPC over `urllib`, as in the script, is version-proof.

A `tools/list` that returns the catalog already proves the token was accepted (an unauthenticated request is refused at the HTTP layer); a named tool call then proves the right *account*. Both, not one.

For registration proof (not just reachability), call `discover_mcp_tools()` and `get_mcp_status()` from a short script: the first returns the registered names (count the `mcp__<server>__` prefix) and the second reports `connected: True`.

Close by telling the user where the tools appear: the **next** session, or `/reload-mcp` in an open one.

When the user answers that with "restart it", do not hand-roll a detached restart script. A gateway restart kills the session you are replying from, and on Windows a restart launched from inside that session dies at its own spawn step — the replacement inherits the dying session's Job Object, so `gateway_windows.restart()` raises `Gateway restart did not produce a running gateway process`. What actually recovers the estate: the client reconnects and starts a fresh gateway, and the gateway's own profile reconcile adds the new `mcp_servers` entries without being asked (`MCP servers reconciled with config (<profile>): removed=[] added=['<name>']` in `$HERMES_HOME/logs/gateway.log`).

So after any restart, report only what three checks show: `hermes gateway status` names a live PID, `$HERMES_HOME/gateway.pid` agrees, and the new `mcp__<server>__*` tools are searchable in the new session. A failed scripted restart is not evidence of a dead gateway — re-check before telling the user anything is broken.

### Reading MCP tool errors

An `isError: true` result names its own layer — read the text before touching config:

- `validating "arguments": validating /properties/<field>: enum: ALL does not equal any of: [OPEN CLOSED]` → your argument, not the connection. Fix the enum and retry; the server never saw a network request.
- `lookup <host>: getaddrinfow: A non-recoverable error occurred during a database lookup` → the child process has no name resolution; on Windows that is the missing OS environment described under Security above.
- `401` / `403` → the token arrived and was rejected: scope or expiry, not wiring.

## Sampling (Server-Initiated LLM Requests)

Hermes supports MCP's `sampling/createMessage` capability — MCP servers can request LLM completions through the agent during tool execution. This enables agent-in-the-loop workflows (data analysis, content generation, decision-making).

Sampling is **enabled by default**. Configure per server:

```yaml
mcp_servers:
  my_server:
    command: "npx"
    args: ["-y", "my-mcp-server"]
    sampling:
      enabled: true           # default: true
      model: "gemini-3-flash" # model override (optional)
      max_tokens_cap: 4096    # max tokens per request
      timeout: 30             # LLM call timeout (seconds)
      max_rpm: 10             # max requests per minute
      allowed_models: []      # model whitelist (empty = all)
      max_tool_rounds: 5      # tool loop limit (0 = disable)
      expose_client_tools: false # advertise extended sampling.tools capability
      log_level: "info"       # audit verbosity
```

Servers can also include `tools` in sampling requests for multi-turn tool-augmented workflows. The `max_tool_rounds` config prevents infinite tool loops. Hermes does not advertise the extended `sampling.tools` client capability unless `expose_client_tools: true` is set, because some strict MCP servers reject unknown sampling sub-capabilities during initialization. Most servers only need normal sampling; enable `expose_client_tools` only for servers that explicitly support sampling tool callbacks. Per-server audit metrics (requests, errors, tokens, tool use count) are tracked via `get_mcp_status()`.

Disable sampling for untrusted servers with `sampling: { enabled: false }`.

## Notes

- MCP tools are called synchronously from the agent's perspective but run asynchronously on a dedicated background event loop
- Tool results are returned as JSON with either `{"result": "..."}` or `{"error": "..."}`
- The native MCP client is independent of `mcporter` -- you can use both simultaneously
- Server connections are persistent and shared across all conversations in the same agent process
- Adding or removing servers requires a new agent process: start a new session, or run `/reload-mcp` in an open one. A gateway restart also loads them but kills the session you are replying from — see "Verify without restarting the gateway" for what to check afterwards
