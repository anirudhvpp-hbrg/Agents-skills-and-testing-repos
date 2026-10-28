# Taking the live SQLite brain out of the sync root

Why it matters: a SQLite database plus its write-ahead log inside the sync root rewrites a
multi-megabyte WAL on every memory write, so Dropbox uploads continuously and the client shows a
small, permanent "syncing N files". The Markdown mirror is what belongs in Dropbox; the database
does not.

## Check the pointer before diagnosing anything else

When the churn returns, read `MITRA_BRAIN_ROOT` in
`%USERPROFILE%\Documents\MitraData\MitraHermesAgent\.env` **first**, in the same call as the
`sync_history` tail. The cutover is one line of config, so it regresses one edit later: a later session
that "restores" the old Dropbox path puts every agent's memory writes back into the sync root and
nothing else about the client looks wrong. Compare against any `.env.bak-*` sibling — the backup
carries the value the cutover wrote, so a diff tells you the pointer moved and when.

Live signature: `sessions/<year>.db-wal`, `index.db-wal` and `core/memories.db-wal` under the Dropbox
brain folder with mtimes from minutes ago, while `C:\MITRA\brain` sits hours behind. Both trees can
look alive at once because sessions started before the edit keep the path they imported at startup.

## The shape that works

`C:\MITRA\tools\cutover.ps1` is idempotent and does five steps:

1. `brain_md.py mirror` — the Markdown in Dropbox is the keeper and must be current first.
2. `brain_md.py rebuild --out-root C:\MITRA\brain` — fresh SQLite from the Markdown, with a hard
   guard: fewer than 1,000 rebuilt rows and it refuses to cut over.
3. Set `MITRA_BRAIN_ROOT=C:\MITRA\brain` in `%USERPROFILE%\Documents\MitraData\MitraHermesAgent\.env`.
4. Move `*.db`, `*.db-wal`, `*.db-shm` out of the Dropbox brain folder into
   `_archive\sqlite-in-dropbox-<stamp>` (a move, never a delete).
5. Restart the gateway.

A rebuild of ~70k rows finishes in well under a minute and reports rows and vectors per table; quote
those numbers as the proof the new store is whole.

**The rebuild is not a full copy, so do not use it when the shards matter.** `brain_md.py` streams
only three tables — memories, decisions and conversation turns. The chunk shards (all of
`chunks/<corpus>.db`, hundreds of thousands of rows), `graph/{entities,relations}.db` and
`enterprise/<client>.db` are **not** in the Markdown, so a rebuild-only cutover silently drops corpus
recall, the knowledge graph and client walls. Compare the shard registry (`select count(*) from
shards` in `index.db`) on both roots: a live Dropbox registry registering 21 shards against 9 on the
local root is the tell that a rebuild would come up light.

## Copy every shard instead: snapshot, verify, swap

When the Dropbox root is the live one, copy it forward rather than rebuilding:

1. Stop the client (`Stop-Process -Name Dropbox -Force`) so a multi-hundred-MB copy is not racing the
   filter driver.
2. Walk the Dropbox root, skipping `_archive`, and for every `*.db`: `sqlite3.connect(f'file:{src}?mode=ro', uri=True)`
   then `src_conn.backup(dst_conn)` into `C:\MITRA\brain.new\<same relative path>`. The backup API is
   consistent against a live writer and carries WAL content, which `copy2` does not.
3. Verify per shard before trusting any of it: `pragma integrity_check` on the destination, plus the
   row count of its primary table on **both** sides. Require equality; write the report to
   `_snapshot-report.json` so the numbers are quotable afterwards.
4. Swap directories — rename the old local tree aside (`brain.pre-<stamp>`) and move `brain.new` into
   place — so the previous store survives the cutover.
5. Flip `.env` and `C:\MITRA\tools\mirror.cmd` (it sets `MITRA_BRAIN_ROOT` itself and falls back to
   the retired Dropbox tree when unset, mirroring 0 entries into a fresh MANIFEST).

## Keep the text home in Dropbox with a junction

The mirror writes to `<brain root>\sessions\md`, so pointing the root at local disk moves the text
out of Dropbox too and breaks every other device. Fix it without code: create a directory junction
`C:\MITRA\brain\sessions\md` → `Dropbox\0. AP Persistent AI Brain\Memory SQLite+Vec DB\sessions\md`
(`New-Item -ItemType Junction -Path <link> -Target <target>`; `cmd //c mklink /J` inside bash mangles
and silently fails). Then run `brain_md.py mirror` once with the local root and confirm `MANIFEST.md`
in the Dropbox folder carries the new mtime — that is the proof the junction, the mirror and the text
home are all in step.

## Live sessions keep the old files open

`os.replace` of a shard answers `WinError 32 — being used by another process` while any session that
imported the old root still runs, and the graph shards move while the rest refuse because nothing had
them open. So archiving is a wait, not a step: loop the rename over the whole set, log how many remain
held and retry on a timer, and finish when the set empties. Do not kill deep sessions to free a
handle without saying so — their writes between snapshot and death land only in the archived copy.

## Run the finisher outside the gateway's tree

Anything that must survive the session (the archiver, a restart) has to be started by Task Scheduler,
not from inside the session: children of the gateway die with it.

```
schtasks /Create /TN "<name>" /TR "\"<pythonw.exe>\" \"<script.py>\"" /SC ONCE /ST 23:59 /F
schtasks /Run /TN "<name>"
```

Omit `/RL HIGHEST` — without elevation it answers `ERROR: Access is denied` and then `/Run` reports
the task does not exist, which reads as a broken scheduler rather than a privilege problem. Registering
with `pythonw.exe` also honours the standing no-console rule.

## The failure mode that costs a second pass

Step 4 aborts with `Move-Item … IOException` while the gateway still holds the database open, and
because the script runs with `$ErrorActionPreference = "Stop"` it dies **before** step 5. The result is
a half-done cutover that looks finished: `.env` already points at `C:\MITRA\brain`, while the running
process keeps writing the Dropbox copy.

So: put the gateway down before step 4, and run the whole thing **detached** — see the Task Scheduler
form above — because the gateway stopping takes the session that launched it with it. A completion pass
that stops, moves, and starts again in one detached script is the reliable form; skip the locked file,
log it, and let the next run take it.

## Verify before claiming it

- Every shard exists locally and its row count matches the source it was copied from.
- `.env` carries `MITRA_BRAIN_ROOT` and the path exists; `mirror.cmd` carries the same root.
- `dbagent status` / `inspect` shows no `.db-wal` left in the sync root, and the Markdown mirror is
  still there — through the junction, with a fresh `MANIFEST.md`.
- The client's event stream stops carrying those large WAL writes, and a new session's memory write
  lands under `C:\MITRA\brain` instead.
