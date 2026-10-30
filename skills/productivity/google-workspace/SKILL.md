---
name: google-workspace
description: "Use when working with Gmail, Calendar, Drive, Docs or Sheets via the gws CLI or Python."
version: 1.2.0
author: Nous Research
license: MIT
platforms: [linux, macos, windows]
required_credential_files:
  - path: google_token.json
    description: Google OAuth2 token (created by setup script)
  - path: google_client_secret.json
    description: Google OAuth2 client credentials (downloaded from Google Cloud Console)
metadata:
  hermes:
    tags: [Google, Gmail, Calendar, Drive, Sheets, Docs, Contacts, Email, OAuth]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [himalaya]
---

# Google Workspace

Routing: a request to "connect Google" / "Google MCP" lands here. `manage_connections` has no hosted Google connector and its MCP catalog has no Google entry (check `status`/`install` once, don't loop); offer this skill (or a custom MCP the user supplies) and run Step 0 `--check` first.

Gmail, Calendar, Drive, Contacts, Sheets, and Docs — through Hermes-managed OAuth and a thin CLI wrapper. When `gws` is installed, the skill uses it as the execution backend for broader Google Workspace coverage; otherwise it falls back to the bundled Python client implementation.

## References

- `references/gmail-search-syntax.md` — Gmail search operators (is:unread, from:, newer_than:, etc.)
- `references/daily-brief.md` — daily/morning brief procedure: schedule + conflicts + meeting prep + urgent mail from Gmail and Calendar. Load it when the user asks for a morning brief, meeting preparation, or "what's on my calendar and what email needs attention."

## Scripts

- `scripts/setup.py` — OAuth2 setup (run once to authorize)
- `scripts/google_api.py` — compatibility wrapper CLI. It prefers `gws` for operations when available, while preserving Hermes' existing JSON output contract.

## First-Time Setup

The setup is fully non-interactive — you drive it step by step so it works
on CLI, Telegram, Discord, or any platform.

Run the setup script with Python from the Hermes environment, not an unrelated
system Python. `--install-deps` syncs Hermes' declared Google extra through PM;
after syncing, restart Hermes and rerun the OAuth command. If Hermes is not
importable, use `hermes setup` first rather than installing packages with pip.

Define a shorthand first:

```bash
GSETUP="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/setup.py"
```

### Step 0: Check if already set up

```bash
$GSETUP --check
```

If it prints `AUTHENTICATED`, skip to Usage — setup is already done.

### Step 1: Triage — ask the user what they need

Before starting OAuth setup, ask the user TWO questions:

**Question 1: "What Google services do you need? Just email, or also
Calendar/Drive/Sheets/Docs?"**

- **Email only** → They don't need this skill at all. Use the `himalaya` skill
  instead — it works with a Gmail App Password (Settings → Security → App
  Passwords) and takes 2 minutes to set up. No Google Cloud project needed.
  Load the himalaya skill and follow its setup instructions.

- **Email + Calendar** → Continue with this skill, but use
  `--services email,calendar` during auth so the consent screen only asks for
  the scopes they actually need.

- **Calendar/Drive/Sheets/Docs only** → Continue with this skill and use a
  narrower `--services` set like `calendar,drive,sheets,docs`.

- **Full Workspace access** → Continue with this skill and use the default
  `all` service set.

**Question 2: "Does your Google account use Advanced Protection (hardware
security keys required to sign in)? If you're not sure, you probably don't
— it's something you would have explicitly enrolled in."**

- **No / Not sure** → Normal setup. Continue below.
- **Yes** → Their Workspace admin must add the OAuth client ID to the org's
  allowed apps list before Step 4 will work. Let them know upfront.

### Step 2: Create OAuth credentials (one-time, ~5 minutes)

Tell the user:

> You need a Google Cloud OAuth client. This is a one-time setup:
>
> 1. Create or select a project:
>    https://console.cloud.google.com/projectselector2/home/dashboard
> 2. Enable the required APIs from the API Library:
>    https://console.cloud.google.com/apis/library
>    Enable: Gmail API, Google Calendar API, Google Drive API,
>    Google Sheets API, Google Docs API, People API
> 3. Create the OAuth client here:
>    https://console.cloud.google.com/apis/credentials
>    Credentials → Create Credentials → OAuth 2.0 Client ID
> 4. Application type: "Desktop app" → Create
> 5. If the app is still in Testing, add the user's Google account as a test user here:
>    https://console.cloud.google.com/auth/audience
>    Audience → Test users → Add users
> 6. Download the JSON file and tell me the file path
>
> Important Hermes CLI note: if the file path starts with `/`, do NOT send only the bare path as its own message in the CLI, because it can be mistaken for a slash command. Send it in a sentence instead, like:
> `The JSON file path is: ~/Downloads/client_secret_....json`

Once they provide the path:

```bash
$GSETUP --client-secret /path/to/client_secret.json
```

If they paste the raw client ID / client secret values instead of a file path,
write a valid Desktop OAuth JSON file for them yourself, save it somewhere
explicit (for example `~/Downloads/hermes-google-client-secret.json`), then run
`--client-secret` against that file.

### Step 3: Get authorization URL

Use the service set chosen in Step 1. Examples:

```bash
$GSETUP --auth-url --services email,calendar --format json
$GSETUP --auth-url --services calendar,drive,sheets,docs --format json
$GSETUP --auth-url --services all --format json
```

This returns JSON with an `auth_url` field and also saves the exact URL to
`~/.hermes/google_oauth_last_url.txt`.

Fork caveat: run `$GSETUP -h` first. In the mitra-hermes fork, `setup.py` accepts only
`--check | --check-live | --client-secret | --auth-url | --auth-code | --revoke | --install-deps`;
`--services` and `--format` are rejected, and `--auth-url` prints the bare URL (full-scope: Gmail
read/send/modify, Calendar, Drive, Contacts read-only, Sheets, Docs). Drop those flags there, and
if the user wants narrower scopes, say so instead of promising them.

Agent rules for this step:
- Extract the `auth_url` field and send that exact URL to the user as a single line.
- Tell the user that the browser will likely fail on `http://localhost:1` after approval, and that this is expected.
- Tell them to copy the ENTIRE redirected URL from the browser address bar.
- If the user gets `Error 403: access_denied`, send them directly to `https://console.cloud.google.com/auth/audience` to add themselves as a test user.

### Step 4: Exchange the code

The user will paste back either a URL like `http://localhost:1/?code=4/0A...&scope=...`
or just the code string. Either works. The `--auth-url` step stores a temporary
pending OAuth session locally so `--auth-code` can complete the PKCE exchange
later, even on headless systems:

```bash
$GSETUP --auth-code "THE_URL_OR_CODE_THE_USER_PASTED"
```

(The mitra-hermes fork rejects `--format` here too. Which Google account got connected is decided by who signs in at consent, not by the client; after auth, run one Gmail search and tell the user which mailbox it is, e.g. an upGrad vs personal sender.)

If `--auth-code` fails because the code expired, was already used, or came from
an older browser tab, it now returns a fresh `fresh_auth_url`. In that case,
immediately send the new URL to the user and have them retry with the newest
browser redirect only.

### Step 5: Verify

```bash
$GSETUP --check
```

Should print `AUTHENTICATED`, but that only proves the token exists. Then smoke-test each service the user wants with one read-only call (`$GAPI gmail labels`, `$GAPI calendar list`, `$GAPI drive search "" --max 1`, plus Sheets/Docs/Contacts if needed). Run them without a `| head`/`| tail` pipe, because the pipe masks the exit code and tracebacks look like success. A 403 saying the API "has not been used in project N or it is disabled" means that service's API is not enabled on the project that owns the client in use. Tell the user to enable Calendar, Drive, Sheets, Docs and People in that project's API Library, wait a minute or two, and re-test. A working Gmail call does not imply the others work.

### Notes

- On the Windows mitra fork a bare `python setup.py --check` stops with "Run this script in the Mitra Hermes environment". Set `HERMES_HOME` and run it with the managed gateway venv interpreter (`<MitraHermesAgent>/installs/<id>/environments/<id>/venv/Scripts/python.exe`); the same interpreter runs `google_api` imports for Gmail scripts.
- Token and client secret live under `$HERMES_HOME` (on the Windows mitra fork: `C:\Users\<user>\Documents\MitraData\MitraHermesAgent\google_token.json` / `google_client_secret.json`), not necessarily `~/.hermes`; `--check` prints the real path.
- Each `client_secret_*.json` belongs to its own Cloud project (the digits before the hyphen in the client ID are the project number). When the user hands over several files, summarise each by client ID prefix, project and type with the secret redacted, name which one is active, and ask which account will sign in before swapping. `--client-secret` replaces the active client and voids any consent URL already sent, so re-run `--auth-url` and tell the user to discard the old link.
- Never ask the user to paste the client secret in chat: a numeric-only value is not a client ID (a Desktop client ID ends `.apps.googleusercontent.com`) and the secret is needed too, so ask for the downloaded `client_secret_*.json` path and run `--client-secret` on it.
- A user who sends a `client_secret_*.json` while mail access is the goal may already have a live token: run `--check` first, and if it says AUTHENTICATED, run one Gmail search and use it. `--client-secret` replaces the active client and voids the stored consent, so swapping a working client for a new one costs a fresh browser login for no gain. Print only the client id prefix and project, never the secret.
- In terminal bash on the Windows fork, `$TMPDIR` resolves to `/tmp`, which native Python cannot open (`C:\tmp`). Write scratch files to an explicit `$HERMES_HOME/cache/scratch` path. Keep Python with apostrophes out of shell heredocs; write the script with write_file and run it.
- Token is stored at `~/.hermes/google_token.json` and auto-refreshes.
- Pending OAuth session state/verifier are stored temporarily at `~/.hermes/google_oauth_pending.json` until exchange completes.
- If `gws` is installed, `google_api.py` points it at the same `~/.hermes/google_token.json` credentials file. Users do not need to run a separate `gws auth login` flow.
- To revoke: `$GSETUP --revoke`

## Usage

All commands go through the API script. Set `GAPI` as a shorthand:

```bash
GAPI="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/google_api.py"
```

### Gmail

```bash
# Search (returns JSON array with id, from, subject, date, snippet)
$GAPI gmail search "is:unread" --max 10
$GAPI gmail search "from:boss@company.com newer_than:1d"
$GAPI gmail search "has:attachment filename:pdf newer_than:7d"

# Read full message (returns JSON with body text)
$GAPI gmail get MESSAGE_ID
# body is "" for HTML-only mails (common for PwC/Outlook): see "Gmail research across a thread" below

# Send
$GAPI gmail send --to user@example.com --subject "Hello" --body "Message text"
$GAPI gmail send --to user@example.com --subject "Report" --body "<h1>Q4</h1><p>Details...</p>" --html
$GAPI gmail send --to user@example.com --subject "Hello" --from '"Research Agent" <user@example.com>' --body "Message text"

# Reply (automatically threads and sets In-Reply-To)
$GAPI gmail reply MESSAGE_ID --body "Thanks, that works for me."
$GAPI gmail reply MESSAGE_ID --from '"Support Bot" <user@example.com>' --body "Thanks"

# Labels
$GAPI gmail labels
$GAPI gmail modify MESSAGE_ID --add-labels LABEL_ID
$GAPI gmail modify MESSAGE_ID --remove-labels UNREAD
```

#### Gmail research across a thread ("get the full context on X from mail")

1. Search several ways and merge by `threadId`: `"<topic>" newer_than:120d`, `subject:(<topic>)`, and `from:`/`to:<person> newer_than:21d` for a named person's recent mail. Subject-only search surfaces threads whose body never says the topic.
2. Read the root and the latest reply of each thread, plus any message that carries a decision. A reply quotes everything below it, so the latest message holds the whole history; cut the quoted tail (`From:`/`Sent:` or `wrote:`) when you only need the new text.
3. If `body` is empty, or `gmail get` returns only a few hundred bytes, the wrapper dropped the HTML. Import the script and decode the parts yourself: `sys.path.insert(0, <skill>/scripts); import google_api as g; svc = g.build_service('gmail','v1'); m = svc.users().messages().get(userId='me', id=ID, format='full').execute()`, walk `payload.parts`, base64url-decode `text/plain` (else `text/html`, strip tags). Do not treat that short JSON as the message.
3b. **If the mail says the substance is attached, download the attachment before summarising the feedback.** `gmail get` does not return attachment bytes. Walk parts for `filename` plus `body.attachmentId`, then `attachments().get(userId='me', messageId=ID, id=attachmentId)`, urlsafe-base64-decode, and write the bytes to scratch. A persona workbook is the curriculum; the mail paragraph is the constraint (scope, what is not final, which personas are still coming). Stopping at the paragraph leaves the sheet unread.
4. Run the script with the same `python` the shell resolves; a nested `subprocess` that launches a different interpreter fails with `ModuleNotFoundError: googleapiclient`. Set `PYTHONUTF8=1` so Hindi or smart-quote bodies do not crash on Windows output.
5. Mail often carries plaintext logins and passwords (lab access, test IDs). Never copy them into a summary or artifact; say that they exist and in which message.
6. Distinguish what each sender stated from what the user replied, and say plainly when the user has sent nothing since a given date; that gap is usually the finding.
7. Image-only announcements and recognition broadcasts: Corporate recognition broadcasts (e.g. "Applause Alert", "Star Performers", "R&R", Townhalls) frequently embed award names, categories, and winners inside slide attachments or vertical infographic images rather than email body text. A text-only search or body extract misses these awardees entirely. When mining recognitions, quarterly honors, or all-hands announcements, inspect attached PNG/JPG slides and vertical infographics (slicing long graphics into segments if needed) with vision tools to surface visual-only awards and citations.

#### Audit-style search with logged counts

When a task demands "record each query and its result count", script it: loop the queries (quoted phrase, bare keyword, `filename:` variants, a date window via `after:YYYY/MM/DD before:YYYY/MM/DD`), page each to the end, store `{query, count, status}` per query (log an error string rather than dropping a failed query), then fetch metadata (`format='metadata'`, headers From/To/Cc/Subject/Date) once per unique id with a short sleep and retry, and sort by parsed date. Sent-versus-received comes from the `SENT` label. Broad keywords match most of a corporate thread, so narrow to the decision-carrying messages before reading bodies. To find dedicated threads for a program, group the metadata by normalised subject (strip Re:/Fwd:) and look at first/last date and sender role; the dedicated thread is rarely the one with the most hits. `Date` headers come in mixed zones (UTC on some messages, local offset on others), so convert before comparing days. Skip `.ics` invites when downloading attachments. Reuse one search script per run with the queries in a dict, and write hits to a JSON file in scratch so later steps (read a message, download its attachments) take id prefixes from it.

#### Bulk export of a mailbox folder ("mine my sent mail", corpus building)

For hundreds of messages, write a small script instead of looping `$GAPI gmail get`:

1. Import the wrapper (`sys.path.insert(0, <skill>/scripts); import google_api as g; svc = g.build_service('gmail','v1')`) and page `svc.users().messages().list(userId='me', q='in:sent after:YYYY/MM/DD', maxResults=500, pageToken=...)` until no `nextPageToken`. The MCP/CLI caps results per call; the raw API pages cleanly.
2. Fetch each id with `format='full'` and append one JSON line per message (id, threadId, date, from, to, cc, subject, labels, body) to a `.jsonl`; skip ids already in the file so a rerun resumes. Throttle batch reads with deliberate pacing (`time.sleep(0.2)` to `0.5` between items) and wrap requests with exponential backoff on `rateLimitExceeded` / `Quota exceeded` — rapid unthrottled calls trip Google Cloud's per-user per-minute query cost quota (`HttpError 403: Quota exceeded for quota metric 'Total Query Cost' and limit 'Units per minute per user'`). Log and skip a message that still fails after retries, and report the failure count from the log, not from memory.
3. Do not trust the wrapper's body extractor for bulk work: about half of Outlook-originated sent mail came back with an empty body. Walk every MIME part yourself, take `text/plain`, else strip tags from `text/html`, and re-fetch any row whose body is empty or still HTML.
4. Run it in the background with output to a file; ~950 messages take about 10 minutes.
5. Before analysing "his own words", cut the quoted tail (`On ... wrote:` spans line breaks, so match `[\s\S]`), signature blocks and disclaimers, and drop automated mail (daily briefs, calendar accept/decline, Drive "shared with you", Teams invites) and anything under ~15 words. The quoted tails you cut are a free comparison set of mail written TO the user.
6. Sort dates by parsed datetime (`email.utils.parsedate_to_datetime`), never as strings; the RFC date string starts with the weekday and gives a wrong earliest date.
7. The export holds client mail in clear text: keep it inside the user's artifact folder and say it is private.

#### Exporting emails and attachments to PDF / print artifacts

- To convert formatted email threads, certificates, or attachments into standalone PDFs without third-party Python PDF packages, use headless Chrome or Edge: `chrome.exe --headless --disable-gpu --no-pdf-header-footer --print-to-pdf=<out.pdf> <in.html>`. Use `@page { size: A4 portrait; margin: 14mm; }` for email threads and `@page { size: 297mm 210mm; margin: 0; }` (A4 landscape) for awards and certificates.
- On Windows, never embed multi-megabyte base64 images inside bash heredoc execution scripts (`python - << 'EOF' ... base64 ... EOF`) — Windows command-line/pipe buffers exceed limits and fail with `FileNotFoundError: [WinError 206] The filename or extension is too long`. Save the HTML file directly to disk and reference local asset paths (`<img src="attachment.png">`), which headless Chrome resolves and embeds cleanly.

### Calendar

```bash
# List events (defaults to next 7 days)
$GAPI calendar list
$GAPI calendar list --start 2026-03-01T00:00:00Z --end 2026-03-07T23:59:59Z

# Create event (ISO 8601 with timezone required)
$GAPI calendar create --summary "Team Standup" --start 2026-03-01T10:00:00-06:00 --end 2026-03-01T10:30:00-06:00
$GAPI calendar create --summary "Lunch" --start 2026-03-01T12:00:00Z --end 2026-03-01T13:00:00Z --location "Cafe"
$GAPI calendar create --summary "Review" --start 2026-03-01T14:00:00Z --end 2026-03-01T15:00:00Z --attendees "alice@co.com,bob@co.com"

# Delete event
$GAPI calendar delete EVENT_ID
```

### Drive

```bash
# Search existing files
$GAPI drive search "quarterly report" --max 10
$GAPI drive search "mimeType='application/pdf'" --raw-query --max 5

# Get metadata for a single file
$GAPI drive get FILE_ID

# Upload a local file (auto-detects MIME type)
$GAPI drive upload /path/to/report.pdf
$GAPI drive upload /path/to/image.png --name "Logo.png" --parent FOLDER_ID

# Download (binary files download as-is; Google-native files export to a
# sensible default — Docs→pdf, Sheets→csv, Slides→pdf, Drawings→png)
$GAPI drive download FILE_ID
$GAPI drive download DOC_ID --output ~/doc.pdf
$GAPI drive download DOC_ID --export-mime text/plain --output ~/doc.txt

# Create a folder
$GAPI drive create-folder "Reports"
$GAPI drive create-folder "Q4" --parent FOLDER_ID

# Share
$GAPI drive share FILE_ID --email alice@example.com --role reader
$GAPI drive share FILE_ID --email alice@example.com --role writer --notify
$GAPI drive share FILE_ID --type anyone --role reader        # anyone with link
$GAPI drive share FILE_ID --type domain --domain example.com --role reader

# Delete — defaults to trash (reversible). Use --permanent to skip the trash.
$GAPI drive delete FILE_ID
$GAPI drive delete FILE_ID --permanent
```

### Contacts

```bash
$GAPI contacts list --max 20
```

### Sheets

```bash
# Create a new spreadsheet
$GAPI sheets create --title "Q4 Budget"
$GAPI sheets create --title "Inventory" --sheet-name "Stock"

# Read
$GAPI sheets get SHEET_ID "Sheet1!A1:D10"

# Write
$GAPI sheets update SHEET_ID "Sheet1!A1:B2" --values '[["Name","Score"],["Alice","95"]]'

# Append rows
$GAPI sheets append SHEET_ID "Sheet1!A:C" --values '[["new","row","data"]]'
```

### Docs

```bash
# Read (a tabbed Doc returns a "tabs" array; single-tab and legacy Docs also return "body")
$GAPI docs get DOC_ID
$GAPI docs get DOC_ID --tab TAB_ID     # read one tab of a tabbed Doc

# Create a new Doc (optionally seeded with body text)
$GAPI docs create --title "Meeting Notes"
$GAPI docs create --title "Draft" --body "First paragraph..."

# Append text to the end of an existing Doc
$GAPI docs append DOC_ID --text "Additional content to append"
$GAPI docs append DOC_ID --tab TAB_ID --text "..."   # --tab required when the Doc has multiple tabs
```

## Output Format

All commands return JSON. Parse with `jq` or read directly. Key fields:

- **Gmail search**: `[{id, threadId, from, to, subject, date, snippet, labels}]`
- **Gmail get**: `{id, threadId, from, to, subject, date, labels, body}`
- **Gmail send/reply**: `{status: "sent", id, threadId}`
- **Calendar list**: `[{id, summary, start, end, location, description, htmlLink}]`
- **Calendar create**: `{status: "created", id, summary, htmlLink}`
- **Drive search**: `[{id, name, mimeType, modifiedTime, webViewLink}]`
- **Drive get**: `{id, name, mimeType, modifiedTime, size, webViewLink, parents, owners}`
- **Drive upload**: `{status: "uploaded", id, name, mimeType, webViewLink}`
- **Drive download**: `{status: "downloaded", id, name, path, mimeType}`
- **Drive create-folder**: `{status: "created", id, name, webViewLink}`
- **Drive share**: `{status: "shared", permissionId, fileId, role, type}`
- **Drive delete**: `{status: "trashed" | "deleted", fileId, permanent}`
- **Contacts list**: `[{name, emails: [...], phones: [...]}]`
- **Sheets get**: `[[cell, cell, ...], ...]`
- **Sheets create**: `{status: "created", spreadsheetId, title, spreadsheetUrl}`
- **Docs create**: `{status: "created", documentId, title, url}`
- **Docs append**: `{status: "appended", documentId, inserted_at, characters}`

## Rules

1. **Never send email, create/delete calendar events, delete Drive files, share files, or modify Docs/Sheets without confirming with the user first.** Show what will be done (recipients, file IDs, content, share role) and ask for approval. For `drive delete`, prefer the default trash (reversible) over `--permanent`.
2. **Check auth before first use** — run `setup.py --check`. If it fails, guide the user through setup.
3. **Use the Gmail search syntax reference** for complex queries — load it with `skill_view("google-workspace", file_path="references/gmail-search-syntax.md")`.
4. **Calendar times must include timezone** — always use ISO 8601 with offset (e.g., `2026-03-01T10:00:00-06:00`) or UTC (`Z`).
5. **Respect rate limits** — avoid rapid-fire sequential API calls. Batch reads when possible.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `NOT_AUTHENTICATED` | Run setup Steps 2-5 above |
| `REFRESH_FAILED` | Token revoked or expired — redo Steps 3-5 |
| `HttpError 403: Insufficient Permission` | Missing API scope — `$GSETUP --revoke` then redo Steps 3-5 |
| `AUTHENTICATED (partial)` or "Token missing scopes" | New write capabilities (Drive write/delete, Docs create/edit) require re-authorization. `$GSETUP --revoke` then redo Steps 3-5 to grant the upgraded scopes. |
| `HttpError 403: Access Not Configured` | API not enabled — user needs to enable it in Google Cloud Console |
| `ModuleNotFoundError` (`googleapiclient`, `google_auth_oauthlib`) | Run `$GSETUP --install-deps` first. If PM is unavailable or refuses ("lazy installs are disabled" / process is not the owner of the dependency environment), install the three libraries directly into the venv the gateway actually runs from: `uv pip install --python <venv>/Scripts/python.exe google-api-python-client google-auth-oauthlib google-auth-httplib2`, then confirm with `python -c "import googleapiclient, google.auth, google_auth_oauthlib"` before running setup. Always target that interpreter with `--python` — a bare `pip` on a host with mismatched system Pythons installs where the skill will never see it. |
| Advanced Protection blocks auth | Workspace admin must allowlist the OAuth client ID |

## Revoking Access

```bash
$GSETUP --revoke
```
