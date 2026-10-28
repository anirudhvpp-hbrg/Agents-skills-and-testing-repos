# Direct MCP API Calls (No Session Reload)

When MCP tools aren't wired into the agent's toolset — user hasn't run
`/reload-mcp`, or the session started before the server was added — you can
**still call the MCP server directly** by making JSON-RPC HTTP requests using
the stored OAuth token. This works for any HTTP-based MCP server with a token
in `$HERMES_HOME/mcp-tokens/`.

## How it works

MCP uses JSON-RPC 2.0 over HTTP Streamable Transport. The schema:

```json
{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
  "name": "<tool_name>",
  "arguments": { ... }
}}
```

The token is stored as a JSON file with `access_token` at
`$HERMES_HOME/mcp-tokens/<server>.json`.

## Python recipe

```python
import json, urllib.request, os

HERMES_HOME = os.path.expanduser("~/AppData/Local/hermes")
token_path = os.path.join(HERMES_HOME, "mcp-tokens", "<server>.json")
with open(token_path) as f:
    tok = json.load(f)

headers = {
    "Authorization": f"Bearer {tok['access_token']}",
    "Content-Type": "application/json"
}
url = "<https://api.example.com/mcp>"

# List available tools
req = json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}})
r = urllib.request.Request(url, data=req.encode(), headers=headers, method="POST")
resp = json.loads(urllib.request.urlopen(r).read().decode())
print(resp["result"]["tools"])  # list of tool schemas

# Call a tool
req2 = json.dumps({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{
    "name":"<tool_name>","arguments":{"key":"value"}
}})
r2 = urllib.request.Request(url, data=req2.encode(), headers=headers, method="POST")
resp2 = json.loads(urllib.request.urlopen(r2).read().decode())
result_text = json.loads(resp2["result"]["content"][0]["text"])
```

## Bash/curl recipe

```bash
TOKEN=$(python3 -c "import json; print(json.load(open('$HERMES_HOME/mcp-tokens/<server>.json'))['access_token'])")

# List tools
curl -s "$URL" -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'

# Call a tool
curl -s "$URL" -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"summary_search","arguments":{"limit":5}}}'
```

## Token refresh (OAuth refresh_token)

When a 401 or expired-token error occurs, you can **refresh the token**
without requiring the user to re-auth in the browser. Steps:

1. Read the stored token JSON (contains `access_token`, `refresh_token`, `expires_at`)
2. Find the token endpoint from the server's OAuth metadata (`$HERMES_HOME/mcp-tokens/<server>.meta.json` → `token_endpoint`)
3. POST `grant_type=refresh_token` + `refresh_token=<value>` + `scope=<original_scope>` to the token endpoint
4. Write back the new `access_token` and update `expires_at`

```python
import requests, time

with open(f"{HERMES_HOME}/mcp-tokens/<server>.json") as f:
    tok = json.load(f)
with open(f"{HERMES_HOME}/mcp-tokens/<server>.meta.json") as f:
    meta = json.load(f)

resp = requests.post(meta["token_endpoint"], data={
    "grant_type": "refresh_token",
    "refresh_token": tok["refresh_token"],
    "scope": "mcp:read",  # use original scope
})
new_tok = resp.json()
tok["access_token"] = new_tok["access_token"]
tok["expires_at"] = time.time() + new_tok.get("expires_in", 3600)
if "refresh_token" in new_tok:
    tok["refresh_token"] = new_tok["refresh_token"]
with open(f"{HERMES_HOME}/mcp-tokens/<server>.json", "w") as f:
    json.dump(tok, f, indent=2)
```

## Pitfalls

- **Token expiry.** OAuth tokens may have short lifetimes (e.g. TwinMind:
  3600s / 1 hour). When the token expires, the server returns a 401 or
  JSON-RPC error. **Prefer refresh_token approach** over re-auth when possible.
  The error from an expired token looks like:
  `{"detail":"The access token has expired"}` (TwinMind specific).
- **Token permission.** Files in `$HERMES_HOME/mcp-tokens/` are permission-
  protected — you can read them (agent has filesystem access) but cannot
  `chmod` or `stat` mode bits reliably cross-platform.
- **No `tools/list` in some servers.** TwinMind's Streamable HTTP endpoint
  returns 405 for `tools/list`. Use `hermes mcp test` via terminal to discover
  tools, or hardcode from the server's docs.
- **Result format varies — triple encoding trap.** MCP servers return
  `result.content[0].text` as a JSON string. The inner text is itself a
  serialized JSON object (most servers double-serialize). You'll need **two**
  `json.loads()` calls:
  ```python
  resp = json.loads(response_text)
  outer = resp["result"]["content"][0]["text"]  # JSON string
  data = json.loads(outer)                      # actual TwinMind data
  ```
  **Worse:** individual result fields (`.content` inside `results[]`) can be
  100K+ chars of raw markdown with embedded control characters. Parsing every
  field with `json.loads()` will hit `"Unterminated string"` errors. Use
  `strict=False` or extract desired results by string matching / partial
  parsing rather than forcing full JSON decode of every entry.
- **Path resolution on Windows.** `$HERMES_HOME/mcp-tokens/<server>.json`
  resolves to `C:\\Users\\<user>\\AppData\\Local\\hermes\\mcp-tokens\\<server>.json`
  under the active profile. Verify with `echo $HERMES_HOME` in terminal.

## When to use this vs `/reload-mcp`

| Approach | When |
|----------|------|
| `/reload-mcp` | User is present and can type it — tools become native, cleaner UX |
| Direct API calls | User won't/can't reload; mid-session need; testing; automation |
| `hermes mcp test` | Discovery only (lists tools, doesn't allow invocation) |