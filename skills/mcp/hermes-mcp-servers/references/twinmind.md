# TwinMind MCP — Reference

Condensed from https://twinmind.com/blogs/twinmind-mcp (published Apr 2, 2026,
"generally available"). This is the knowledge bank for the TwinMind worked
example in the `hermes-mcp-servers` skill. Verified live on this install:
`hermes mcp test twinmind` → `✓ Connected` + 4 tools.

## Endpoint & transport
- **MCP Server URL:** `https://api.twinmind.com/mcp`
- **Token endpoint:** `https://api.twinmind.com/oauth/token`
- **Authorize endpoint:** `https://api.twinmind.com/oauth/authorize`
- **Transport:** Streamable HTTP (MCP spec 2025-03-26)
- **Auth:** OAuth 2.1 PKCE, browser-based. **No API key, no service-account method.** Each user authenticates individually via the browser OAuth flow.

## Tools (4, all read-only)
| Tool | What it does | Notes |
|------|--------------|-------|
| `search` | Search across meeting notes + tasks by keyword/topic. Returns IDs + result summaries. | Most useful — returns actual summaries. Works reliably. Response is double-JSON-encoded (see Quirks). |
| `summary_search` | Browse meeting summaries with keyword/topic/date filters. | ⚠️ **Keywords ignored in practice** — always returns the same 20 most recent results regardless of query. Prefer `search` for targeted queries. |
| `fetch` | Get full details of a specific meeting by meeting_id (from search). | ⚠️ **Returns 500 error** — `{"detail":"error"}`. This method appears broken on the TwinMind server side. Do not rely on it. |
| `todo_search` | View tasks/action items with deadlines, priorities, status. | Not tested this session. |

In Hermes these appear as:
`mcp_twinmind_search`, `mcp_twinmind_summary_search`, `mcp_twinmind_fetch`,
`mcp_twinmind_todo_search`.

## OAuth scope
`scope=mcp:read` — TwinMind grants **read-only** access. The MCP server cannot
create, edit, or delete anything in your TwinMind account.

## Quirks & traps (from live use)

### 1. Token expiry + refresh
Access tokens expire after **3600s (1 hour)**. Stored in `$HERMES_HOME/mcp-tokens/twinmind.json` with both `access_token` and `refresh_token`. You can refresh without user re-auth:

```python
import requests
# Read stored tokens
with open(f"{HERMES_HOME}/mcp-tokens/twinmind.json") as f:
    tok = json.load(f)
# Refresh
resp = requests.post("https://api.twinmind.com/oauth/token", data={
    "grant_type": "refresh_token",
    "refresh_token": tok["refresh_token"],
    "scope": "mcp:read",
})
new_tok = resp.json()
# Write back (update access_token + expires_at)
tok["access_token"] = new_tok["access_token"]
tok["expires_at"] = time.time() + new_tok.get("expires_in", 3600)
if "refresh_token" in new_tok:
    tok["refresh_token"] = new_tok["refresh_token"]
with open(f"{HERMES_HOME}/mcp-tokens/twinmind.json", "w") as f:
    json.dump(tok, f, indent=2)
```

**Wall-clock vs expires_at:** The `expires_at` field is absolute epoch time, written by Hermes at initial auth time. Compare with `time.time()` to know if expiry is imminent.

### 2. Response format — triple encoding
TwinMind's MCP server double-serializes its responses. The JSON-RPC result looks like:

```json
{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"<JSON string>"}]}}
```

The `<JSON string>` itself is a JSON object/array string. You need **two** `json.loads()` calls to get the actual data:
```python
resp = requests.post(mcp_url, json=payload, headers=headers).json()
outer_text = resp["result"]["content"][0]["text"]        # step 1: MCP envelope
actual_data = json.loads(outer_text)                      # step 2: TwinMind data
```

For `search`, `actual_data` is `{"ids": [...], "results": [{"id": "...", "title": "...", "content": "..."}]}`.

⚠️ **Individual result `.content` fields contain raw markdown with embedded control characters and can be 100K+ chars.** Parsing the outer JSON with `strict=False` helps, but individual `content` strings have embedded `\n`, escaped quotes, and special characters that cause `"Unterminated string"` or `"Invalid control character"` errors on full parsing. **Strategy:** extract the raw outer text and search/regex-match for the result you need rather than forcing full JSON parsing of every content field.

### 3. `search` is the only reliable data tool
| Tool | Status |
|------|--------|
| `search(query=...)` | ✅ Works — returns usable summaries with titles and content snippets |
| `summary_search(keyword=...)` | ⚠️ Returns same 20 results regardless of keyword. Not filterable in practice |
| `fetch(meeting_id=...)` | ❌ Returns `{"detail":"error"}` (500) — broken |

If you need details of a specific meeting, use `search` with a targeted query that includes names, date codes (`260708` for July 8), or topic keywords to narrow results.

### 4. Date coding in meeting titles
Some TwinMind titles use date codes like `260710- Dhruv on General areas` where `260710` = July 10, 2026. Format appears to be `YYMMDD`. This is used inconsistently — many meetings are titled `DATE UNKNOWN` or `Untitled Meeting`.

## Example prompts (pass to Hermes after `/reload-mcp`)
- "What did we discuss in last week's product planning meeting?"
- "Find all my meetings with Sarah from January."
- "Pull the full transcript from my engineering sync on Monday."
- "What action items came out of our investor pitch prep?"
- "Show me all my pending tasks and their deadlines."
- "Summarize everything we've discussed about the Q3 roadmap."
- "Give me a summary of all past conversations with Acme Corp before my call tomorrow."

## Hermes-specific setup (the working commands)
```bash
hermes config set mcp_servers.twinmind.url  "https://api.twinmind.com/mcp"
hermes config set mcp_servers.twinmind.auth oauth
hermes mcp login twinmind        # opens browser; sign in to TwinMind
hermes mcp test twinmind         # ✓ Connected + 4 tools
# then /reload-mcp in chat to expose mcp_twinmind_* tools
```
Tokens land in `$HERMES_HOME/mcp-tokens` (permission-protected). Re-auth any
time with `hermes mcp login twinmind`.