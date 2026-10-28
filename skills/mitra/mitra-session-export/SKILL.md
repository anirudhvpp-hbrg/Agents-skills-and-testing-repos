---
name: mitra-session-export
description: "Use when exporting, finding or reopening MITRA sessions, or decoding omp HTML."
version: 1.5.0
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [sessions, export, markdown, dropbox, brain, verification]
---

# MITRA session export

One command produces the canonical export. Never hand-roll the loop and never claim success
without the verification JSON.

## Canonical target

`C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\Memory SQLite+Vec DB\sessions`

Holds: one `.md` per session, `manifest.jsonl`, and the consolidated `MITRA-Sessions-Export.md`.
`HERMES_HOME\session-exports` is a directory junction to that folder, so a default
`sessions export` also lands there.

This export covers **transcripts** (state.db → readable conversation files). It does not cover the
memory rows. Facts, decisions and stored turns are mirrored separately into `sessions/md/` by
`C:\MITRA\tools\brain_md.py` (`memories-pNNNN.md`, `decisions-pNNNN.md`, `turns-pNNNN.md`) — see the
`markdown-mirror` reference in `mitra-memory-store`. Both write under `sessions/`, so confirm which
artefact the user means before running either: re-exporting transcripts does not refresh memory, and
`mirror` does not produce per-session transcripts.

## Run it

Preferred — the slash command (CLI, TUI, Telegram):

```
/session-export          # export what changed + verify
/session-export full     # rewrite every session, then verify
/session-export check    # verify only, no writes
/session-export help
```

It is a user plugin at `$HERMES_HOME/plugins/session-export/` (enabled in `plugins.enabled`),
which shells out to the same canonical script and prints the verification dict. Plugin changes
are picked up live in the gateway (`hermes plugins enable/disable` reloads them); a CLI session
needs a new session.

### Keeping it in the slash-command surfaces

Plugin commands reach the CLI, prompt completion, the TUI and the platform menus through
`get_plugin_commands()`. Two things that are easy to get wrong:

- **Telegram menu cap.** The `/` menu caps at 60 and plugin commands sort last, so a new one is
  silently hidden. Pin it in config:
  `platforms.telegram.extra.command_menu.priority: [session-export]` with `priority_mode: prepend`.
- **A pushed menu stays stale until the adapter reconnects.** After changing the priority, call
  `setMyCommands` yourself with `telegram_menu_commands()` output, or restart the gateway, then
  confirm with GET `getMyCommands` that `session_export` is present.
- `/help` text (`gateway_help_lines`) lists only built-in CommandDefs — plugin commands appear in
  completion and the menu but not in that text. Do not report "/help shows it" without checking.

Fallback — call the script directly:

```bash
python "<Dropbox>/0. AP Persistent AI Brain/tools/export_sessions.py"          # changed sessions
python "<Dropbox>/0. AP Persistent AI Brain/tools/export_sessions.py" --full   # rewrite all
python "<Dropbox>/0. AP Persistent AI Brain/tools/export_sessions.py" --check  # verify only
```

Direct single-session export (Python in-process, avoids Dropbox manifest.jsonl file locks):

```python
from hermes_state import SessionDB
from hermes_cli.session_export_md import write_session_markdown

db = SessionDB()
data = db.export_session(session_id, include_compacted=True)
path = write_session_markdown(data, output_dir, fmt="md", force=True)
```
Import note: `SessionDB` lives in `hermes_state`, NOT `hermes_cli.sessions_db`.

The script lives in the synced brain at `0. AP Persistent AI Brain/tools/export_sessions.py`.
On another device set `HERMES_HOME` and `MITRA_INSTALL` env vars first (script reads both).

## What it guarantees

1. Every session in `state.db` that stores messages gets its own `.md`.
2. `MITRA-Sessions-Export.md` is rebuilt only when a per-session file changed: header, session
   count, index table, then every session under `[n/total]`, ordered by session start time.
3. The verification JSON asserts that every session with messages has a file (`sessions_missing:
   0`), counts `sessions_empty` (rows that store nothing — 20 of 286 on 2026-10-26), names any
   failure with the child's own error text, and prints the consolidated sha256 so runs can be
   diffed.
4. Any failure exits non-zero and names the interpreter and the failed session ids.

## How it stays correct (2026-10-26 rewrite)

- **One worker process, not one CLI spawn per session.** The old version ran
  `sessions export --session-id` 285 times at ~3-5 s each; the 900 s command ceiling cut every run
  off around 85 files and the folder sat four days stale. The worker imports `SessionDB` and
  `write_session_markdown` directly, so a full export takes ~3 minutes and a no-change run takes
  ~3 seconds.
- **Incremental.** A session is skipped when its file exists and the manifest's `exported_at` is
  newer than its `last_activity_at`. `--full` rewrites everything.
- **Resumable.** Nothing is deleted before it is written, so a timeout mid-run leaves a valid
  partial export and the next run continues from it.
- **mtime is not trusted** for either decision — sync clients and indexers touch it. Staleness
  comes from `manifest.jsonl`; the rebuild decision comes from a `.export-index.json`
  fingerprint of (file name, size).
- `.export-empty.json` records sessions that store no messages, so `ok` means "everything that
  can be exported has been exported" rather than failing forever on empty rows.
- `manifest.jsonl` is deduped to one row per session each run (683 rows → 266 on the first run).

## Reading omp / external session HTML exports

This is the inbound direction: a third-party export (`omp-session-*.html`, omp or any host that ships the same
shape) has to become readable markdown before anything can be learned from it.

An `omp-session-*.html` stores the transcript as **base64 JSON inside a `<script>` tag**. The visible HTML is UI
chrome. Text-scraping the page yields lines like `Session Export Auto Light Dark Default No-tools` and nothing
else, and a corpus ingested that way is worthless — an omp corpus built by scraping was 887 chunks of chrome.

`scripts/decode_omp_session.py <file-or-dir> [--out DIR]` does the whole job (stdlib only, no deps). Shape of the
decoded object:

- `header` — `id`, `timestamp`, `cwd`, `title`, `titleSource`
- `entries[]` — the transcript, by `type`:
  - `message` — `.message.role` and `.message.content[]` blocks of `text` / `thinking` / `tool_use` / `tool_result`
  - `custom` with `customType: tool_execution_start` — the real tool calls (`data.toolName`, `data.args`). Message
    blocks carry no `tool_use`, so counting tools from `message` entries returns zero and looks like a session
    with no tool use.
  - `model_usage` — per-call usage. `stopReason: "error"` plus `errorMessage` is where silent provider failures
    live; a session can look empty while every retention call 429'd.
  - `model_change` — routing history, including a fallback to a local model
  - `custom_message` (`mid-run-todo-nudge`, `advisor`) — reminders injected into the run
  - `memory_recall` — what the host's own memory injected at session start (judge memory quality here)
- `systemPrompt`, `tools` — the run's configuration

Report per session: title, start time, model(s) actually used, user turns, and the error count by model+purpose.
Read `model_usage` errors before concluding "the session produced nothing" — rate-limited memory calls explain
missing retention, not missing work.

## Finding and reopening one past session

When the user asks to "open the conversation on X", first confirm which one with a single clarify. Several kinds of thing can match: meeting transcripts in Meeting Intelligence, past MITRA chat sessions, or a deliverable file. Then find the session in `HERMES_HOME/state.db`:

```sql
select s.id, s.title, s.started_at, count(m.id)
from sessions s join messages m on m.session_id = s.id
where m.content like '%<topic>%' and m.role = 'user'
group by s.id order by s.started_at desc;
```

- Filter on `role='user'` to drop subagent and recall noise.
- The newest hit is usually the current session.
- Topic words often sit in user prompts rather than titles. Try product and file names as well as the client name.

When the user remembers a day rather than a topic ("yesterday I tried to…"), sweep the day instead of guessing keywords:

```sql
select id, title, started_at, last_activity_at, message_count, source
from sessions order by last_activity_at desc limit 30;
```

Print `last_activity_at` as local time next to the title and read down to the target date. Bump the limit and
filter on `source` when subagent rows crowd the top. Then confirm a candidate by its user turns before quoting it.

- The timestamp column is `last_activity_at`; `last_active` does not exist and the query fails outright.
- `message_count` in single digits plus `end_reason` null is an interrupted run, not finished work — check for its
  deliverables on disk before reporting what was done.

## Which session is live, and which one owns an operation

Several sessions often run at once on this box (Anirudh opens a new window per thread), so before adopting, resuming
or re-running half-finished work, ask two questions of `state.db` before touching anything else. A second session
already driving the same job is the normal explanation for files changing that you did not change.

```sql
-- live now: no ended_at, most recent activity first
select id, title, source, datetime(last_activity_at,'unixepoch','localtime') as t, message_count, ended_at
from sessions order by last_activity_at desc limit 6;

-- who owns an operation: match the tool call, not the prose
select session_id, id, substr(tool_calls,1,200)
from messages where tool_calls like '%<job id, path or command fragment>%'
order by timestamp desc limit 5;
```

- **Match `tool_calls`, not `content`.** A path or job id a session *acted on* lives only in the tool-call JSON;
  searching message text finds it only when someone pasted it into prose.
- **Open `state.db` read-only.** It is hundreds of MB and every live session writes to it:
  `sqlite3.connect(f"file:{p}?mode=ro", uri=True)`.
- **Never rebuild a session id from a truncated command line.** `Get-CimInstance` clips the command at whatever width
  you asked for, so `--resume local-20c9dcc2…` is a fragment; `session_search(session_id=…)` validates ids against the
  store and answers "not found in this profile" for a fragment, which sends you hunting a profile problem that does
  not exist. Take the full id from `sessions.id`.
- **Two processes per session or per job is normal** (a parent and its child share the arguments). Two different
  parents for one job dir, or one job dir moving while its `job.json` still says `planned`, is the signal to look
  further — see skill `file-highway`.

To summarise where the session stopped, print the user turns (first 400 chars each) and the last non-empty assistant message.

A session cannot be resumed from inside another one. Give the user `mitra --resume <id>`, or `mitra -c "<title>"`, to run in a new terminal. Then summarise: the file and its last save, what was done, what was verified, and the questions still open. Offer to continue in the current session.

## Resuming from a truncated request

A message that ends mid-phrase ("resume the skills review for", "pick up the deck with") was cut,
not abbreviated. The trailing word is a search key, not the task: search it rather than asking what
was meant.

1. `session_search(query="<the fragment as typed>", sort="newest")`. The session *title* is
   usually the same truncated phrase, and its `bookend_start` carries the original full user
   request. That is the real task definition; take it from there.
2. **Do not resume from the previous session's last message.** A closing report states what was
   intended and what was believed, and by the time the user says "resume" the disk may disagree.
   Re-derive state in one batched call: does the deliverable exist and what does its own status
   section say, is the tool installed (`--version`), is the package present (`npm ls -g`), how many
   items are in the tree now.
3. Resume by naming done and left, then continue the open item. Put the work on the table before
   asking the one narrowing question — a fragment like "for" may also mean the review needs a
   purpose (decks, learning design, security), and that is worth one sentence at the end while the
   real finding is already delivered.

A previous session's summary saying "done" and an on-disk folder of zero files are both possible at
once; the folder wins.

### The resume phrase is the predecessor's title, and the title generator reuses it

When the user types `resume <words>`, those words are the *title* of the session they want continued, so
query `sessions.title`, not message content:

```sql
select id, title, datetime(started_at,'unixepoch','localtime') as started, message_count, last_activity_at
from sessions where lower(title) like '%<words>%' order by last_activity_at desc;
```

- **Your own row is the newest hit and must be excluded.** The title of the new session is generated from
the words just typed, so it lands at the top with a title almost identical to the target and only a few
messages. Identify your own `session_id` first, drop it, then take the row with the closest exact title.
  The target is usually `started` hours earlier and `message_count` in the hundreds; its `parent_session_id`
is null, so it is not a handoff and its whole history is in `messages`.
- **Read its tail, not its head.** The last user turn names the folder or artefact and the last long
assistant turn states what it believed was finished; the two together are the real task definition.
- **Six windows started in the same minute is normal here** (one "resume …" per thread). Before adopting
any work, list the concurrent sessions and read the scripts they drop in `cache\scratch\` — those files are
not yours, and a second session may be driving the same folder.

## Pitfalls

- On Windows, `export_sessions.py` may fail with `PermissionError: [WinError 5] Access is denied: ... manifest.jsonl.tmp -> manifest.jsonl` when Dropbox holds an opportunistic lock on the file. Export targeted sessions directly in-process using the `SessionDB` + `write_session_markdown` snippet above to bypass the manifest rewrite lock.
- `hermes sessions export` has **no** `--output` flag; the destination is a positional OUTPUT arg.
- `sessions export --format md` **without** `--session-id` refuses outright ("Refusing bulk export
  without a filter"); with a filter it exports only prune candidates. Never try to get the full
  set from one CLI call — the script calls `SessionDB.export_session` +
  `write_session_markdown` in-process instead. If you must use the CLI, loop per session id with
  `--force`; without `--force` existing files are skipped and the count lies.
- The plugin used to hard-code the staging venv python as its child interpreter, which Smart App
  Control blocked on `import ctypes`, so every /session-export died before the export began. It now
  uses `sys.executable` — the interpreter already running the CLI. SAC has been OFF since
  2026-10-27, but four python.exe files still carry an icacls deny-execute (`python.blocked.txt`),
  so the script's `import ctypes` probe stays: it is the check, not a SAC workaround.
- `MITRA_INSTALL` defaulted to `C:\Users\aniru\mitra-hermes-staging\...`, which does not exist;
  the tree is under `Documents\`. A `cwd=` on a missing directory raises before the first session
  is read, which is what produced the empty `failed_session_ids` runs. Since v1.4.0 the script
  tries `Documents\MitraHermes\hermes-fork` first (the live product tree) and keeps the staging
  trees only as a fallback; the JSON's `install_root` shows which one ran.
- The consolidated file is ~100 MB for 286 sessions (it was 21 MB for 85). It is rebuilt only when
  a session file changed; do not force it on a timer.
- Spawn the export child with the recorded interpreter (`C:\MITRA\tools\python.selected.json`, `python_select.recorded_path()`), never with the staging venv python. Under Smart App Control that venv died on `import ctypes`; SAC is off now (2026-10-27), but the staging venv is still unguarded and may lack packages, so the rule stands. If the probe reports "Smart App Control is blocking", read it as "this interpreter cannot load ctypes" — check icacls first.
- `MITRA_INSTALL` is the product tree (cwd and `PYTHONPATH`), not an interpreter path. Pointing it at `python.exe` makes every export fail for a reason that looks like a missing module.
- Exit 1 plus a long `failed_session_ids` list is not evidence those sessions are bad. If the JSON has no `error` field, the child died before any session was read and the script hid stderr. Reproduce one id with the recorded interpreter and read stderr before treating any id as a session-level failure. `local-*` ids are oneshot rows; they export like any other id once the CLI starts.
- Do not use `hermes` / `bin/hermes.exe` / `./hermes` from a stale tree for the export child. Use the recorded interpreter only after `import ctypes` succeeds in it.
- The consolidated file is derived from the per-session `.md` files, sorted by filename, so a rerun
  with unchanged sessions reproduces the same sha256.

## Reconstructing one session as a ledger (portcon)

When the user asks to save, port or reconstruct a conversation, the deliverable is a capability
ledger, not a summary and not the raw export. The portcon skill (retired copy under the SPEC
tree, `skills/portcon`) carries the contract: capability-ledger v10, sections in its fixed order,
mechanical gates M1–M7, filename `YYMMDD — <title>.md` dated from the conversation start.

- **Read `state.db`, not your own context.** Context compaction replaces early turns with a
  summary, so a ledger written from memory silently drops the first half of the work. Open the
  database read-only (`file:<path>?mode=ro`) and take every message for the session id.
- **Exclude system notices from the user chronicle.** Rows whose content starts
  `[IMPORTANT: Background process` are completion notices, not user turns; count them, do not
  narrate them as requests.
- **A repeated identical request is an approval of the option you just offered**, not a new
  task — act on the offer and say so.
- **Clip, and say where the full text lives.** Assistant bodies run to tens of kilobytes; cap
  each and point at `messages.id` in state.db. Watch for the cap cutting through a compaction
  summary that then re-introduces sections you already wrote — check the written file for a
  duplicated heading before reporting.
- **Output folder:** `Dropbox\0. AP Persistent AI Brain\Sessions History`, plus the Mitra
  Artifacts copy. Report path, byte size, gate results and the recall number.

## Rust tools: not used here

The export is bound by SQLite reads in `state.db` and markdown writes (~3 s incremental, ~3 min
full), so `mitra_rs`, `mitra-ingest` and `mitra-watch` would not speed it up. Do not wire
`mitra-watch` to `state.db` to trigger exports: every live session writes to it constantly.
Revisit only if a full run measurably exceeds the 900 s command ceiling again.

## Verify before reporting

Quote the JSON: `ok`, `sessions_in_store`, `sessions_present`, `sessions_empty`,
`sessions_missing`, `consolidated_bytes`, `consolidated_sha256`. `ok: true` with
`sessions_missing: 0` is the only acceptable success; `per_session_files` on its own proves
nothing, because it counts files that may belong to sessions no longer in the store.


Estate notes relocated from MEMORY.md on 2026-10-21 (verbatim, may be stale): references/estate-notes.md
