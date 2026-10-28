# Installing an app connector or an MCP server

Two catalogues, two mechanisms. Decide which one the app lives in before promising anything.

| | Hosted connector | MCP server |
|---|---|---|
| Where | the platform, via the `manage_connections` tool | `<install>/optional-mcps/<name>/manifest.yaml` |
| Read the entry with | `manage_connections(action='status')` / `connect` | `cat manifest.yaml` |
| Auth | the vendor's own account linking | `oauth` (remote, PKCE + DCR) or a local `command` with env tokens |
| Proof it works | `connected: true` | `hermes mcp test <name>` printing `Connected` and a tool count |

The lists overlap only partially. An unknown slug there answers "'<name>' is not a connector slug"; that is the
hosted catalogue refusing, not the app being unsupported. A remote MCP entry (a vendor-hosted HTTP endpoint with
OAuth) has no hosted slug at all.

## Procedure

1. **Read the manifest first.** It declares `transport` (`type: http` + `url`, or a stdio `command`), `auth`, `tools.default_excluded`, and a `post_install` note that often already names the browser step and the
   restart. Skipping this is how a remote server gets debugged as if it were a local process.
2. **Make the SDK present in the tree that will run it.** A missing or pre-2.0 `mcp` package surfaces as
   `requires HTTP transport but mcp.client.streamable_http is not available` — the same message for "not
   installed" and "installed in the wrong venv". `mcp[cli]` 2.x provides `streamable_http_client`. Confirm which
   site-packages actually wins (a launcher that imports `hermes_cli.main` re-points `sys.path`), then
   `uv pip install --python <that python> "mcp[cli]"` and re-test the *command*.
3. **Install.** `hermes mcp install <name>`, or the tool form `manage_connections(action='install',
   connectors=[{"name": "<name>", "mcp": true}])`. The write lands in `$HERMES_HOME/config.yaml` under
   `mcp_servers.<name>` with `enabled: true`. Presence in config is not evidence of a working connection.
4. **Authenticate.** Tokens sit in `$HERMES_HOME/mcp-tokens/<name>.json` (plus `<name>.client.json` for dynamic
   client registration). If they exist from an earlier session, there is no browser step. If not,
   `hermes mcp login <name>` opens a browser — hand the URL to the user and let them approve; never type their
   credentials.
5. **Verify with `hermes mcp test <name>`.** Expect transport, auth mode, `✓ Connected (<n> ms)`,
   `✓ Tools discovered: <n>` and the tool list. That output is the deliverable-grade proof; quote the counts.
6. **State the restart before doing it.** Discovered tools enter the agent's toolset only when the gateway
   restarts, and a restart kills in-flight turns in every session — not just this one. Say both, then let the
   user choose the moment.

## Pitfalls

- **Exclude at config, not at call time.** Trim a noisy server with `tools.exclude` (or the manifest's
  `default_excluded`) so the toolset stays small; the server still advertises everything.
- **A remote MCP cannot be tested from a bare interpreter** that lacks the runtime's packages — the failure
  message is about transport support, not about the server.
- **`manage_connections status` with no argument lists hosted connectors only.** It will happily return a list
  that contains no entry for the app you just installed as an MCP server.
- **Do not describe the connection as done when only the handshake is done.** "Connected, N tools discovered,
  needs a gateway restart to appear" is the honest sentence.
- **Upgrading a package in a venv whose live process holds its DLLs half-uninstalls it.** uv deletes the old
  distribution's files, hits a locked DLL (pywin32's `pywintypes3xx.dll` is mapped by any process that imported
  it), aborts the transaction, and leaves the package directories in place with the `.pth` and `dist-info` gone —
  so `import mcp` now dies on `No module named 'pywintypes'` and every consumer of that venv breaks with it.
  Confirm with `python -c "import pywintypes"`, then repair in place instead of reinstalling: rewrite
  `pywin32.pth` with `win32`, `win32\lib`, `Pythonwin` (one per line) and re-create a minimal
  `pywin32-<ver>.dist-info` (METADATA with Name+Version, INSTALLER, empty RECORD, WHEEL) so uv sees it installed
  again. Verify all three imports — `pywintypes`, `win32api`, and the module you were upgrading.
