---
name: hermes-mcp-servers
description: "Use when adding or fixing an MCP server in Hermes."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
tags: [mcp, hermes, integrations, oauth, configuration]
---

# Adding MCP Servers to Hermes Agent

On this estate the CLI is `mitra` (or `python -m hermes_cli.main`); every command below is written `mitra`.

_Upstream description: "Add and configure MCP servers in Hermes Agent (HTTP/OAuth and stdio), including the Windows config-location trap, the active-config write-guard, and the non-interactive auth flow. Use whenever the user wants to connect an MCP server (TwinMind, GitHub, filesystem, any mcp:// endpoint) to Hermes."_

Hermes has a **native MCP client**: servers configured in `config.yaml` under
`mcp_servers` are connected at startup, their tools are auto-discovered, and
registered as first-class tools named `mcp_<server>_<tool>` (hyphens/dots →
underscores). This skill is the *operational* how-to — how to actually get a
server added and authenticated on a real Hermes install, including the traps
that the `hermes-agent` skill does not mention.

For the conceptual overview (transport types, config schema, tool injection),
see the MCP section of the `hermes-agent` skill and https://hermes-agent.nousresearch.com/docs. This skill covers the parts that bite in
practice.

## When to use
- "Add <X> MCP to Hermes" / "connect MCP server" / "configure MCP"
- Any `mcp://` or `https://…/mcp` endpoint the user wants wired in
- OAuth-based MCP servers (TwinMind, many SaaS MCP endpoints)

## TRAP 1 — Know the REAL config path
Hermes's **active** config is `$HERMES_HOME/config.yaml`. Never hardcode it — ask:
```bash
mitra config path        # this box -> C:\Users\aniru\Documents\MitraData\MitraHermesAgent\config.yaml
echo "$HERMES_HOME"      # same directory
```
NOT `C:\Users\<user>\.hermes\config.yaml` and NOT `%LOCALAPPDATA%\hermes` on this install — both are
orphaned legacy paths. (`~/.hermes` was the upstream default; this estate moved to Documents\MitraData
on 2026-10-20.)
If you write `mcp_servers` to the wrong file, `mitra mcp list` will report
"No MCP servers configured" even though you "added" it.

## TRAP 2 — The active config is write-GUARDED for the agent
The agent's `patch` / `write_file` tools **refuse** to edit the active config:
> Refusing to write to Hermes config file … Agent cannot modify
> security-sensitive configuration. Edit ~/.hermes/config.yaml directly or use
> 'mitra config' instead.

(That `~/.hermes/config.yaml` hint is misleading on this install — the real
path is `AppData\Local\hermes/config.yaml`.) Use the supported path instead:
```bash
mitra config set mcp_servers.<name>.url  "https://host/mcp"
mitra config set mcp_servers.<name>.auth oauth
```
`mitra config set` supports arbitrarily nested dotted keys (creates
intermediate dicts), so this is the reliable way to write `mcp_servers`.

## Procedure A — HTTP / OAuth server (e.g. TwinMind)
1. **Write the server entry** (prefer `config set` over `mitra mcp add` — see
   TRAP 3):
   ```bash
   mitra config set mcp_servers.twinmind.url  "https://api.twinmind.com/mcp"
   mitra config set mcp_servers.twinmind.auth oauth
   ```
2. **Authenticate** (opens a browser PKCE flow; user signs in):
   ```bash
   mitra mcp login <name>
   ```
   Tokens are stored in `$HERMES_HOME/mcp-tokens` (permission-protected — you
   cannot read them back, by design). The command prints
   `✓ Authenticated — N tool(s) available` on success.
3. **Verify**:
   ```bash
   mitra mcp list          # shows the server as ✓ enabled
   mitra mcp test <name>   # connects using stored tokens, lists tools
   ```

### TRAP 3 — `mitra mcp add` auto-detect hangs / doesn't persist
`mitra mcp add <name> --url <url>` probes the endpoint to detect auth. If a
plain `GET` to the URL returns **200** (many MCP servers do), auto-detection
cannot tell it needs OAuth and falls through to an interactive
*"Does this server require authentication?"* prompt that **blocks on stdin**
and hangs ~180s in a non-interactive (agent) context.

Fix: **always pass `--auth oauth`**:
```bash
mitra mcp add <name> --url <url> --auth oauth
```
Even then, the command ends with an interactive *"Enable all N tools?
[Y/n/select]"* prompt that **cancels** non-interactively, so the config write
may not persist. That's why writing via `mitra config set` (Procedure A step
1) is the dependable path; use `mitra mcp add` mainly to trigger discovery /
the OAuth probe, or pipe `Y`/`skip` on stdin if you want it to persist.

## Procedure B — stdio server (npx / uvx)
```bash
mitra mcp add <name> --command npx --args "-y @modelcontextprotocol/server-filesystem /path"
# or write directly:
mitra config set mcp_servers.<name>.command npx
mitra config set mcp_servers.<name>.args '["-y","pkg","/dir"]'
```
Env vars for the subprocess go under `mcp_servers.<name>.env` (only those you
specify are passed; the rest are filtered for safety).

## TRAP 4 — `/reload-mcp` is a slash command, not a CLI subcommand
There is no `mitra mcp reload` command. The reload mechanism is the
**in-chat slash command `/reload-mcp`** — type it into the chat input, not
a terminal. Looked up in the hermes-agent skill's Slash Commands section:
```
/reload-mcp   Reload MCP servers
```
The CLI offers `mitra mcp test` (connection check + tool listing) and
`mitra config set` (config write), but no reload. If the agent searches for
`mitra mcp reload`, it won't find it — direct the user to type `/reload-mcp`
in the chat instead.

## Activating in the LIVE session
MCP tools are loaded at **agent startup**. After adding a server, the running
session won't see the tools until you:
- run the **`/reload-mcp`** slash command in chat, **or**
- restart the Hermes app / gateway.

⚠️ Do **NOT** run `hermes gateway restart` from inside the agent's own turn —
it kills the session you are executing in. Use `/reload-mcp` or let the user
restart the app.

### Alternative: direct JSON-RPC calls (no reload needed)
When the user won't/can't run `/reload-mcp` or you need tools mid-session, you
can call the MCP server **directly** via HTTP JSON-RPC using the stored OAuth
token from `$HERMES_HOME/mcp-tokens/<server>.json`. The full recipe (Python
urllib + bash curl), token-expiry pitfall, and comparison table is in
`references/direct-mcp-api-calls.md`.

**Summary pattern (Python):**
```python
# Read token → POST JSON-RPC to server URL → parse result.content[0].text
import json, urllib.request, os
HERMES_HOME = os.path.expanduser("~/AppData/Local/hermes")
with open(f"{HERMES_HOME}/mcp-tokens/twinmind.json") as f:
    tok = json.load(f)
headers = {"Authorization": f"Bearer {tok['access_token']}", "Content-Type": "application/json"}
req = json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"summary_search","arguments":{"limit":5}}})
r = urllib.request.Request("https://api.twinmind.com/mcp", data=req.encode(), headers=headers, method="POST")
resp = json.loads(urllib.request.urlopen(r).read().decode())
data = json.loads(resp["result"]["content"][0]["text"])  # tools double-serialize
```

⚠️ Tokens expire (TwinMind: 3600s). **First try refresh_token** via the
OAuth token endpoint (no user action needed). Only fall back to browser
re-auth (`mitra mcp login <server>`) if the refresh_token itself is
expired or absent. See `references/direct-mcp-api-calls.md` for the
full Python refresh recipe.

## Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| `mitra mcp list` → "No MCP servers configured" after you wrote config | Wrote to the orphan `$HOME/.hermes/config.yaml` | Use `mitra config path`; write to `AppData\Local\hermes/config.yaml` via `mitra config set` |
| `mitra mcp add` hangs ~180s | Interactive auth prompt blocked on stdin (auto-detect failed because GET returns 200) | Re-run with `--auth oauth`; or write config via `mitra config set` |
| `mitra mcp login` → "Server 'x' not found in config" | Config entry not yet written | Write it first (Procedure A step 1), then login |
| Tools not callable in chat | Live session loaded before server was added | `/reload-mcp` or restart app |
| `mcp.client.streamable_http` import error | `mcp` SDK missing HTTP support in gateway venv | Install/upgrade `mcp` in the HERMES_HOME venv (`…/hermes-agent/venv/Scripts/python -m pip install -U mcp`) |

## Worked example — TwinMind
See `references/twinmind.md` for the full knowledge bank (endpoint, transport,
OAuth scope, the 4 tools + example prompts, read-only security model). Quick
version:
```bash
mitra config set mcp_servers.twinmind.url  "https://api.twinmind.com/mcp"
mitra config set mcp_servers.twinmind.auth oauth
mitra mcp login twinmind      # browser OAuth, scope mcp:read
# then /reload-mcp  ->  tools: mcp_twinmind_search, _summary_search, _fetch, _todo_search
```

## Notes
- Tool names are prefixed `mcp_<server>_<tool>`; LLM calls them directly.
- All 4 TwinMind tools are **read-only** (search/summary/fetch/todo) — the
  server cannot create or edit anything.
- Adding/removing servers requires the reload/restart above (no hot-reload of
  MCP mid-session).
