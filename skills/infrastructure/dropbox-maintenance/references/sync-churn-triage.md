# Sync churn triage

Use when the owner reports syncing that has no visible cause, or when a cleanup run did not stop it. This answers
*who* is writing, not *how much* exists.

## The log

`%LOCALAPPDATA%\Dropbox\instance1\sync_history.db`, table
`sync_history(timestamp, file_event_type, direction, local_path)`. Unix seconds, rolling buffer of ~50 rows.
Read it **in place** with `immutable=1`. Do not copy it: a `cp` that does not bring the `-wal`/`-shm` with it can
return a database with no tables at all, which reads as "the client recorded nothing" when it is busy.

```python
import sqlite3, os
p = os.path.join(os.environ["LOCALAPPDATA"], "Dropbox", "instance1", "sync_history.db")
con = sqlite3.connect(f"file:{p}?immutable=1", uri=True)
rows = con.execute("select timestamp,file_event_type,direction,local_path from sync_history").fetchall()
```

## Signatures

| Pattern in the buffer | What it means | Right action |
|---|---|---|
| Same path repeats `add` then `delete`, on a clock | A writer creates output inside the root and rotates it away | Find the job (`Get-ScheduledTask`, `cron/jobs.json`), pause it |
| One folder carries most events, all `edit / upload` | A live data file is being rewritten | Move the live store out; publish snapshots in |
| A 2–5 file burst of `edit`/`add / upload` on dotfiles and `SKILL.md`, repeating every few minutes | Agent telemetry rewritten whole (usage counter, skill ledger, curator patch) | Move the counter files out of the sync root, not the skills |
| `edit / download` on another device's `mnemopi.db` under `banks/` | A second device is writing live SQLite into the sync root | Stop that writer; the store belongs outside Dropbox |
| `delete / upload` in bulk across the tree | A prune, a selective-sync change or a **cut in progress** is draining | Wait; it is a queue, not a fault |
| `delete / upload` on one subtree, seconds apart, while a transfer is running | Another session's `highway --move` removing sources after the copy | Name the job and session; do not touch the source |
| `edit / download` on large media | Something is reading placeholders and hydrating them | Stop reading; mark online-only |
| Events stop entirely for many minutes | Client restart or a hung engine | CPU delta over ~70 s within one process lifetime |

## Thresholds that mattered here

- `dbagent churn` flags churn when events/min ≥ 1 with a contributor over the minimum, **or** when any single path
  repeats add/delete twice or more. The second condition is the useful one: a rotating backup is far below any
  rate limit (a handful of events per hour) yet never stops.
- Bucket by the first two path segments under Dropbox. A bucket of 40 events in 45 minutes with no repeats is noise;
  a bucket of 8 that repeats hourly forever is the answer.
- A quiet verdict after a fix, measured over a window long enough to cover the schedule period (≥ 2 hours for an
  hourly job), is the proof. One hour of quiet proves nothing about a 60-minute job.

## The structural writers on this estate

1. **Rotating snapshot job.** A cron/scheduled job whose script still points at a retired store finds zero tables,
   writes an empty manifest into `<root>/_backups/<stamp>/manifest.json`, and deletes the previous stamp. Twelve
   create/delete cycles a day, a kilobyte of payload, and a permanently busy client. Fix the root or pause the job;
   do not chase the folder.
2. **Live SQLite plus WAL inside the sync root.** Every memory write rewrites a multi-MB `-wal` that then uploads.
   The fix is the storage shape, not the file: the database moves local, the Markdown mirror stays in Dropbox and
   rebuilds it. See `references/sqlite-in-sync-folders.md`.
3. **The agent's own bookkeeping.** Counters and ledgers written on every tool call, inside a tree that was
   junctioned into Dropbox. Measured causes, in order of volume: `.usage.json` is rewritten **whole** (not appended)
   on every skill view/use (`tools/skill_usage.py: bump_view`/`bump_use` → `_mutate` → `save_usage`); every skill
   mutation re-uploads the whole `.curator_ledger.jsonl`, which grows past 250 KB; a curator pass patches `SKILL.md`
   files; the brain mirror rewrites `sessions/md/MANIFEST.md` every 15 minutes even when it wrote nothing. Four to
   nine files per burst, indefinitely, with no user activity at all. Move the mutable files (usage, ledger, bundled
   manifest) to local `HERMES_HOME` and leave skill *content* in Dropbox; disabling the ledger (`skills.ledger=false`)
   stops one of them and none of the rest.
4. **Another session's in-flight job.** When several agent sessions run at once, one of them is usually moving a tree
   out of the sync root, and the client books every removed source file as `delete / upload`. Check before attributing
   anything to a script: `ls -lat C:/MITRA/logs/highway/` (fresh `<name>.out` = a job writing progress now),
   `Get-CimInstance Win32_Process | ? { $_.CommandLine -like '*highway*' }` (note the parent pid — two processes per job
   dir is normal, two *owners* is not), and the live-session list:
   `select id, title, datetime(last_activity_at,'unixepoch','localtime') from sessions order by last_activity_at desc limit 6`
   from `Documents\MitraData\MitraHermesAgent\state.db` opened read-only. A job that stopped hours ago and is still
   `status: planned` in its `job.json` is dead, not running — its journal's last `t` is when it died.

A quiet-but-alive verdict is not the same as an idle one: check the buffer's own span before calling a low rate
"stopped", because a 50-row buffer that took two days to fill is the signature of a client doing almost nothing —
while the same client may still be uploading on a 15-minute timer.

## Reading the engine's own database, to settle "is anything queued"

`instance1/sync/nucleus.sqlite3` is held open exclusively by the client, so a normal `mode=ro` open gives
`database is locked`. It opens with `file:<path>?immutable=1` and then answers one useful question:
`select count(*) from commit_intents` — `0` proves nothing is stuck in the upload queue, which kills the "is it hung"
theory without a restart. What it cannot give you is attribution: `local_tree`/`synced_tree`/`remote_tree` hold ~600k
rows of protobuf key/value blobs with no readable path, so never promise a file list from it. `storage_files` in
`sync_and_storage.db` has paths but no sync-state column, and its `last_modified` is the file's own mtime, not a
pending flag — reading a backlog out of it is wrong.

## Reporting

Give the owner the attribution, not the investigation: the named job or path, the event count over a stated window,
and the one action taken. A verdict of "quiet" needs the window beside it.
