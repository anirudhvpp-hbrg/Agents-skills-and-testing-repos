---
name: dropbox-maintenance
description: Use when Dropbox clogs, conflicts, stops, or won't sync.
---

# Dropbox Maintenance and Optimization

This skill governs the diagnosis and resolution of sync performance issues and "clogging" within the Dropbox environment, specifically for high-volume agent data.

**Runtime first.** The `dbagent` skill and the runtime at `C:\Users\aniru\Documents\MitraHermes\dbagent` implement this procedure with measured counters, a policy gate, a hash-chained journal and move-only pruning into `C:\Users\aniru\Pruning` (it never deletes, and its guard refuses every path inside the active brain). Reach for raw `find`/`du` only when the runtime cannot answer the question.

## Diagnosis Procedure

The user asks a *performance* question ("why is Dropbox slow / why does a new device take days"). Answer from cheap counters FIRST, in one or two fast calls, then say the verdict before running anything heavy. File COUNT is almost always the answer at this estate's scale — not bandwidth, not total size.

Run `scripts/dropbox_inventory.py` for the whole picture in one bounded pass: **one walk, one JSON**. It returns per-top-folder counts and bytes, a size histogram, per-day and per-hour write volume, the cache-class counters (`.venv`, `node_modules`, `dist`, `build`, `.git`), conflicts, WAL/SHM inventory, placeholders and the largest files. Measured here, a full Python walk of a 482k-entry root takes **254–311 s** — the same order as the raw `find` pass below, not seconds — so start it with `background=true, notify=true` and stdout redirected to a file, then read the JSON. A foreground call returns the 180 s timeout with nothing usable. Never answer a whole-estate question by chaining several `find` passes — each is a full traversal and two of them in one foreground call blow the tool limit.

What each aggregate answers, how to attribute a spike day to a writer, and how to state the limits of a duplicate estimate: `references/storage-inventory-measurement.md`. When the ask is a written report rather than a quick verdict — "review all of this, do a detailed data analysis, publish it as a Markdown file" — the document's skeleton, evidence labelling and two-copy delivery are in `references/estate-report-shape.md`.

If doing it by hand, use this order:

1. **Total file count — the verdict number**
   `find "$HOME/Dropbox" -type f 2>/dev/null | wc -l`
   Over ~300k the client burns CPU constantly; a new device must copy and index the entire set before it feels "done". Report this number in the first sentence of the answer.

2. **Count per top-level folder — where the weight is**
   `for d in "$HOME/Dropbox"/*/; do printf "%8s  %s\n" "$(find "$d" -type f 2>/dev/null | wc -l)" "$d"; done | sort -rn | head -20`
   This is the probe that finishes at 500k files. Run it before any size probe. Order the answer by count, and translate each hit into "entries removed".

3. **Conflicted copies — classified, not just counted**
   `find "$HOME/Dropbox" -name "*conflicted copy*" -printf "%TY-%Tm-%Td  %10s  %p\n" | sort`
   Bucket them: `.git/` internals, `__pycache__/*.pyc`, `build/`, `*.db-wal`/`-shm`, append-only `*.jsonl`, and one-offs. A cluster in the first five buckets means a live writer loop that returns after you purge it — fix the cause, not just the files.

4. **Dropbox client RSS — the thrash signal**
   `tasklist | grep -i dropbox` (Windows) — read the *largest* `Dropbox.exe` entry, which is the main process; the rest are helpers.
   Hundreds of MB is normal. Multiple GB means the indexer's working set has outgrown RAM and the whole box is paging.

5. **Size, only per-folder and only if still needed**
   `du -sh "$HOME/Dropbox/<specific folder>"` — one folder at a time. Do NOT run `du -h --max-depth=1` over the repo root on a large estate: it re-stats every entry and will blow the tool timeout. If you truly need whole-tree sizes, run it with `background=true, notify=True` and answer the user from steps 1–4 while it runs.

## Is it actually syncing? Running is not working

The user says "Dropbox stopped" and the tray looks normal, the processes are alive, and Windows reports them
"Responding". A hung sync engine answers yes to all three: it is a live process with no session. Establish the
fact with measurements, then restart — do not start by reading logs, because a clean stop writes nothing.

1. **CPU delta, never CPU total.** Sample the largest `Dropbox.exe` twice, about 70 seconds apart. Identical to the
   decimal means the engine did no work in that window; a healthy client accumulates seconds constantly.
   `powershell -NoProfile -Command "(Get-Process Dropbox | Sort-Object CPU -Descending | Select-Object -First 1).CPU"`
2. **Connections, matched by owning process — never by an IP block.** The client's frontends move: measured here the
   established sockets sat on `3.92.129.183`, `20.207.73.x`, `172.64.148.235`, `35.190.80.1` (Azure and Cloudflare
   ranges) with **zero** `162.125.*`, so a `-like "162.125.*"` filter reports nothing on a healthy client and reads as
   "not connecting". Match on `OwningProcess` instead:
   `powershell -NoProfile -Command '$ids = (Get-Process Dropbox).Id; (Get-NetTCPConnection -State Established | Where-Object { $ids -contains $_.OwningProcess } | Measure-Object).Count'`
   A count above zero is the client talking. Only `Bound`/`CloseWait`/`TimeWait` entries, or a zero count, mean it is not.
   Single-quote the whole command: `terminal` runs bash, which expands `$_` inside double quotes before PowerShell
   ever sees the string, so the filter arrives as a mangled path and the answer is error noise. Past one `$_` or any
   control flow, write a `.ps1` to scratch and run it with `-File` rather than iterating on inline quoting
   (`mitra-tooling-standards` carries the full rule).
3. **Upload evidence.** `%LOCALAPPDATA%\Dropbox\instance1\sync_history.db` holds table
   `sync_history(timestamp, file_event_type, direction, local_path)`. Open it in place with `immutable=1`; never `cp`
   it — a copy taken without its `-wal`/`-shm` can come back with an empty schema (`select name from sqlite_master`
   returns no rows) and reads as "the client recorded no events".
   The neighbouring `host.db`, `host.dbx`, `icon.db` and `config.dbx` are the client's own encrypted stores and answer
   `file is not a database`; do not burn a probe on them, `sync_history.db` is the readable one.
   `select * from sync_history order by timestamp desc limit 8`
   `sqlite3.connect(f'file:{p}?immutable=1', uri=True)` works while the client holds the file and is the one to use;
   `mode=ro` can answer `database is locked`, and copying is the least reliable of the three, not the first.
4. **Probe, when the user's own file is the question.** Write a uniquely named file in the sync root, wait 60–90 s,
   and look for an `add / upload` row naming it. A row means the pipeline works; no row while other files are
   uploading means the indexer has not reached it yet, which is a different answer from "stopped".

### The client states its own backlog in the tray tooltip

When a restart settles nothing, stop inferring the queue from `sync_history` and read the client's own words. The
tray button exposes an accessible name that carries the current pass, and it costs one call:

```powershell
Add-Type -AssemblyName UIAutomationClient; Add-Type -AssemblyName UIAutomationTypes
$root=[System.Windows.Automation.AutomationElement]::RootElement
$cond=New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ClassNameProperty,'Shell_TrayWnd')
$tray=$root.FindFirst([System.Windows.Automation.TreeScope]::Children,$cond)
$tray.FindAll([System.Windows.Automation.TreeScope]::Descendants,[System.Windows.Automation.Condition]::TrueCondition) |
  ForEach-Object { if($_.Current.Name -match 'Dropbox'){ $_.Current.Name } }
```

Measured output on a busy client: `Dropbox 276.4.5266 | Indexing 30,112 files (39 mins) | Uploading 17,176 files... |
Downloading 445 files...`. Three readings follow that `sync_history` cannot give you: whether the client is in an
*index pass* (the state in which it commits nothing for tens of minutes while burning a core), how large the commit
queue is, and whether the numbers are falling between two samples. Two samples 90 s apart turn "pegged and stuck"
into "indexing 30k, queue 17.9k, moving" — or the reverse. `Indexing N files` with an unchanged count across several
minutes is the signature of a genuinely stalled index.

`sync_history` and this tooltip disagree while a client re-indexes: the buffer can sit on a 40-minute-old event while
the tray reports 17k uploads pending. Pending is not committed, so quote both — "17,176 queued, nothing committed
since 00:23, index pass running" — rather than picking whichever sounds healthier.

**Before stopping the client, find out who is reading the sync root.** A restart yanks the cloud-file provider out
from under every open placeholder, so a `highway` cut or any copy job reading from Dropbox fails mid-file with
`WinError 404 — the cloud file provider exited unexpectedly` and logs the file as `KEPT`. Nothing is corrupted (the
job keeps what it could not move) but that pass is wasted and has to be resumed. Grep the job logs for a fresh `.out`
mtime and check for live python processes carrying `highway.py` first; if one is mid-copy, either wait it out or say
that the restart costs it the in-flight files.

Restart, then re-measure all four:

```powershell
powershell -NoProfile -Command "Stop-Process -Name Dropbox -Force -ErrorAction SilentlyContinue; Start-Sleep -Seconds 5"
powershell -NoProfile -Command "Start-Process 'C:\Program Files (x86)\Dropbox\Client\Dropbox.exe'"
```

`taskkill //IM Dropbox.exe //F` fails here — MSYS mangles the switch into `Invalid argument '//IM'`. Use
`Stop-Process`. A restart is safe and resumable: it uploads the backlog, it does not lose local files. Report the
recovery with numbers (events per five minutes, probe uploaded at HH:MM), not with "it should be fine now".

### The client is not running at all: start it, then prove it

"Open Dropbox / make sure it is running" is a different job from a hang — there may be no process at all. Establish
which one you have before touching anything, because an empty *filtered* `tasklist` looks identical to a dead client.

1. **Is there a process?** `tasklist | grep -i dropbox` — zero rows means it is down, not hung; several rows (main
   process plus helpers) means it is up, and the open question is whether it is *working* (use the CPU-delta and
   connection checks above).
2. **When did it stop?** `ls -lat "$HOME/AppData/Local/Dropbox/instance1"` — the newest mtime on `config.dbx` /
   `icon.db` is the client's last moment of life; cross-check `max(timestamp)` in `sync_history`. Those two date the
   stop to the same minute, which is what makes "it was off for N hours" citable instead of guessed.
3. **Find the launcher, never a remembered exe path.** `ls "/c/Program Files (x86)/Dropbox/Client"` holds the stable
   `Dropbox.exe` launcher beside a versioned folder (`Client/<version>/`); the account and sync root come from
   `%LOCALAPPDATA%\Dropbox\info.json`. Launch the launcher — it resolves the current version itself, so a pinned
   `Client/<version>/Dropbox.exe` breaks at the next auto-update.
4. **Start it hidden, then prove it came up.**
   `powershell -NoProfile -Command "Start-Process -FilePath 'C:\Program Files (x86)\Dropbox\Client\Dropbox.exe' -WindowStyle Hidden"`
   (`-WindowStyle Hidden` honours the standing no-console rule — the client is a GUI app and needs no console).
   Pass **no arguments**: the launcher resolves its own account and root, and an unverified flag starts the process
   anyway while it may raise a window the owner did not ask for.
   Within ~15 s confirm three or more `Dropbox.exe` rows, established `:443` sockets owned by those processes (match
   on `OwningProcess`, never on an IP block — the frontends move between Azure and Cloudflare ranges) and a fresh
   `config.dbx` mtime. The launch message is not evidence.
5. **A cold start is a backlog, not a probe result.** After hours offline the client pushes every local change made
   while it was down before it notices anything new, and the ≈50-row `sync_history` buffer fills with catch-up
   events. Events arriving every few seconds *is* the proof of health; say "catching up" rather than "stuck". Only
   a couple of minutes with no row at all means it is not syncing.
6. **Probe, then clean up after yourself.** Write a uniquely named file at the sync root, wait, confirm its
   `add / upload` row (behind a backlog this took about three minutes, not 60 s), then delete it and confirm the
   `delete / upload` row. A probe left behind is junk in the very tree you were asked to keep healthy.

Lead with the verdict — running or not, since when, and the one number that proves sync — and put the mechanism
behind it.

## What is pending when the owner pauses syncing

"I paused it — what exactly still has to go up?" is answered from three cheap facts, and the queue itself is not one
of them.

1. **Prove the pause.** CPU delta over 60–70 s inside one process lifetime of ≈0, plus no established `:443` socket
   owned by the client. A syncing client accumulates CPU-seconds every minute even when the tray looks quiet.
2. **Pending uploads = mtime after the last committed upload.** Take `max(timestamp) where direction='upload'` from
   `sync_history`, then `find "$HOME/Dropbox" -type f -newermt "YYYY-MM-DD HH:MM:SS" -not -path "./.dropbox*"`.
   Group by top folder and hand the owner a file, not a wall of text. mtime is the only local signal, so say that a
   file whose content changed while its mtime was preserved would be missed.
3. **Pending deletes carry no file.** They exist only in the move record: the pruning run's `LEDGER.csv`, a move
   manifest, or `dbagent pruning`. Enumerate them from there and label them as deletes, not uploads.

**Do not try to reconstruct per-file sync state from Dropbox's own queue** — `instance1/sync/nucleus.sqlite3` keeps
`local_tree`, `synced_tree`, `remote_tree` and `commit_intents` as protobuf key/value blobs (14 tables, ~600k rows
each), and `sync_and_storage.db` has one table, `storage_files(fq_path, filename, size, last_modified, …)`, with no
sync-state column at all. Two signals out of it are still usable, though, and both are cheap:

- **Is anything queued at all?** A plain read raises `database is locked` because the client holds it; open it
  read-only-immutable instead and count the commit queue:
  `sqlite3.connect(f'file:{p}?immutable=1', uri=True)` then `select count(*) from commit_intents`. **Zero means
  nothing is pending to commit** — that is the honest answer to "is it stuck", and it settles the question without
  parsing a single blob.
- **How many entries differ?** `count(*)` on `local_tree` vs `synced_tree` gives a file-level delta (equal-sized
  tables mean the tree is in step). Do not attempt to name the differing rows — the keys are opaque.

Beyond that, mtime plus the move record is the answer — say that instead of claiming the list is exact.

## Sync load with no visible cause: attribute it, do not scan for it

"The syncing nonsense is back" is an attribution question, not a size question. The client keeps its own event log;
read it, bucket it by path, and name the writer. Do not open with a walk of the tree — a walk cannot tell you who is
writing.

1. **Open the log in place, `immutable`.** `%LOCALAPPDATA%\Dropbox\instance1\sync_history.db` is live SQLite; open it
   with `sqlite3.connect(f'file:{p}?immutable=1', uri=True)`. Do not copy it first — a copy without its `-wal` can
   return an empty schema and read as an idle client.
   `select timestamp, file_event_type, direction, local_path from sync_history order by timestamp desc limit 60`
2. **Rate, then shape.** Compute events per minute over the buffer's own span (`max(ts) - min(ts)`), not over wall
   clock — the buffer rolls at ~50 rows. Then bucket `local_path` by its first two segments under Dropbox and flag
   any single path that repeats `add` then `delete`.
3. **A repeating add/delete pair is a writer, not a user.** Something is creating output inside the sync root and
   rotating it away on a schedule: an hourly backup job, a snapshot script, a tool that writes and replaces a lock.
   Name the job and stop the job. Moving its output is treating the symptom on a file the client keeps rewriting.
4. **Find the scheduler, not just the script.** `Get-ScheduledTask` shows the task; a Hermes cron job lives in
   `%USERPROFILE%\Documents\MitraData\MitraHermesAgent\cron\jobs.json` with `id`, `schedule`, `script` and `enabled`. Pause the entry and
   confirm `enabled: false` — do not delete it, so the reason stays auditable and the job can be resumed once fixed.
5. `python -m dbagent churn --window 240` performs steps 1–3 in one call and exits 1 when it finds churn.
6. **A repeating badge is not a liveness question.** "It keeps showing syncing 9 files when there is nothing to
   sync" asks *which files, written by whom* — not whether the client is alive. Answering with a sync-alive proof
   (probe upload, CPU delta) misses the question and reads as not listening. Attribute the burst first, then state
   liveness in one line.
7. **A changed mtime is not an upload, and a downloaded file is another device's writer.** Before blaming a file,
   ask Dropbox what the server holds: `get_file_metadata` gives `server_modified`, `size` and `last_modifier`, and
   `dbagent api hash-check --path /<server path>` compares the server's `content_hash` with the local file
   (`double_hash_matches: true` = byte-identical). Two readings follow, and they point at different owners:
   `server_modified` equal to the local mtime means the change **arrived by download** — the writer is another
   device (often named in the bank or folder, e.g. a `banks/<Device>-<id>/` directory), and fixing it means fixing
   that machine; an mtime newer than any server revision with a matching hash means a local touch that will upload
   nothing. Only a differing hash and a newer server revision is genuinely queued from here.

Three writers dominate this estate and all are structural: a scheduled job that snapshots a data store into
`<root>/_backups/<stamp>/` and prunes old stamps (a kilobyte of payload, endless events, and pointless when the store
it snapshots is empty); the live memory SQLite with its multi-MB WAL; and the agent's own telemetry. Look for the job
first, the WAL second, the telemetry third — and on a box running several agent sessions, check for a live transfer
*before* any of them.

The WAL writer is one line of config, so it regresses silently. Read `MITRA_BRAIN_ROOT` in
`%USERPROFILE%\Documents\MitraData\MitraHermesAgent\.env` in the same call as the `sync_history` tail, and diff it
against any `.env.bak-*` sibling: when it points into `Dropbox\0. AP Persistent AI Brain\Memory SQLite+Vec DB`, every
memory write re-uploads a 1–4 MB WAL and nothing else about the client looks wrong. The local store is
`C:\MITRA\brain`; the procedure to move it back, copying all 21 shards rather than rebuilding the three the mirror
covers, is the `brain-cutover` reference inside the `dbagent` skill.

**Fourth writer: another session's job.** A `highway` cut out of the sync root arrives in this same buffer as one
`delete / upload` row per source file and looks exactly like a mysterious delete storm. Attribute it before naming a
writer: `ls -lat C:/MITRA/logs/highway/` (a `<name>.out` with a fresh mtime is a job writing progress right now),
`Get-CimInstance Win32_Process | ? { $_.CommandLine -like '*highway*' }`, and the live-session list in
`Documents\MitraData\MitraHermesAgent\state.db` —
`select id, title, datetime(last_activity_at,'unixepoch','localtime') from sessions order by last_activity_at desc limit 6`
(opened read-only; the file is large and busy). Never adopt or re-launch work another live session is driving: a second
process on the same job dir duplicates the transfer or fights for the same source.

The telemetry one is what makes the tray twitch with the machine idle: `.usage.json` is rewritten whole on every
skill view/use, every skill mutation re-uploads the whole `.curator_ledger.jsonl`, a curator pass patches `SKILL.md`
files, and the brain mirror rewrites `MANIFEST.md` on a 15-minute timer even when it produced nothing — four to nine
files per burst, forever, because the counters live in Dropbox since skills were junctioned into the brain. The fix
is to move the mutable files out of the sync root (local `HERMES_HOME`), never to touch the skill content. Naming each
writer with its trigger and its code path: `references/sync-churn-triage.md`.

**That fix is implemented here (2026-10-21) — reproduce it, do not improvise it.** `tools/skill_usage.py:
skill_state_dir()` resolves `$HERMES_HOME/skill-state` (override `MITRA_SKILL_STATE_DIR`) and
`relocate_legacy()` moves the old in-tree file on first use; `_usage_file()`, `skill_ledger.ledger_path()`, `skills_sync._manifest_file()`,
the per-skill locks (`skill_manager_tool._skill_lock_path`), the curator run claim and `learning_graph`'s usage reader
all resolve through it. Skill *content* stays in `skills/`; only state moves. Two traps: (1) a **live gateway keeps
the module it imported at startup**, so viewing one skill recreates `<skills>/.usage.json` in Dropbox (measured: a 496-byte
file three minutes after the migration) until the process restarts — verify after a restart, never before; (2) the
manifest skip must compare only the `|` table rows, because a "files written / unchanged" counter line differs on
every run and defeats a whole-body comparison.

Queries, thresholds and how to read each signature: `references/sync-churn-triage.md`.

## Is it wired correctly? The agent ↔ Dropbox topology

"Connectivity with Dropbox" is a different question from "why is Dropbox slow": it asks whether the agent's
memory, sessions and skills are really one copy inside Dropbox rather than a stale duplicate sitting beside them.
Answer it from four cheap facts, in one or two calls, and lead with the verdict.

1. **The links.** `ls -la "$HERMES_HOME"` and read the `->` arrows. Entries such as `memories`, `sessions`,
   `skills`, `skill-bundles` should be symlinks whose targets sit under the brain root. A plain directory plus a
   sibling like `skills.pre-<something>` means a migration left a second copy behind — that is the failure this
   check exists to catch. Read the targets off the live directory; never quote a remembered path.
2. **One size, one folder.** `du -sh "<brain root>"` — the brain, not the Dropbox root. This finishes in a second
   on a several-hundred-MB tree and exceeds the timeout on a multi-hundred-thousand-entry estate.
3. **Conflicted copies: the health number.** `find "<brain root>" -iname "*conflicted*" | wc -l`. Zero means the
   junctions are not fighting the daemon. Non-zero points at a live writer — go to the classification procedure
   above instead of deleting them.
4. **The client is up.** `tasklist | grep -i dropbox` — several `Dropbox.exe` rows is normal (a main process plus
   helpers), and their presence is not proof of sync. A fresh mtime on a file under the brain root is the cheap
   proof that sync is actually moving.

State the boundary with the same clarity: the filesystem view is not the Dropbox API. No account-wide search, no
share links, no version history — only what is on disk under that folder. Say that before the user discovers it.

## Resolution Workflow

Work in this order — it is ranked by entries removed per minute of effort, and it is also the order that survives the user interrupting you.

1. **Kill redundant dated backups still inside the sync root.** A folder like `*.bak-<date>/` is a copy of something already archived. Verify the archive exists (a `.tar.gz` of it elsewhere in the tree), then **move the folder to the pruning root and ledger it** — the owner deletes it himself. One such folder can be 25k+ entries for zero unique content.
2. **Unsync caches and app bundles.** `Downloads/`, application directories, `LLMS History/`, tool caches, `node_modules/`, `bin/`, `obj/`. These are often a third of the estate and matter to no other device. Use folder-level selective sync, or move them to a local-only path. Confirm folder-by-folder with the user — only they know which of `Downloads/` is still a source of truth.
3. **Move `__pycache__`/`.pyc` and build output to the pruning root**, then add an ignore rule so they do not return.
4. **Get `.git/` out of the sync root.** A repo with worktrees multiplies this: every worktree writes `logs/HEAD`, `index`, and lock files that change without a human touching them. Keep the working copy outside Dropbox and sync a bare bundle, never `.git/`.
5. **Get live SQLite out of the live sync path — as a shape, not a move.** Ask how many devices need this data before proposing anything: when the answer is "all of them", "move it to local disk" is rejected and costs you a round trip. Offer local-plus-snapshot, replication, or text-as-source-of-truth instead. Never leave an open `.db` + `.db-wal` + `.db-shm` in a synced folder. Decision table and recipes: `references/sqlite-in-sync-folders.md`; the text-as-truth implementation is the `markdown-mirror` reference in the `mitra-memory-store` skill.
6. **Pack small-file explosions.** Thousands of 2–3 KB fragments is the worst case for the indexer. Tar/zip cold corpora into a handful of archives — 100k entries become ~10.
7. **On every OTHER device, use selective sync, not full sync**, then set cold folders online-only. Pull the document folders the user actually works from, not the whole tree.
8. **Enable LAN sync** on every device (Preferences → Bandwidth). Same-network peers copy from each other instead of re-downloading from Dropbox servers — usually the largest single win when bringing up a second machine, and it costs nothing.
9. **Set bandwidth to "Don't limit"** and turn Dropbox Backup OFF on secondary machines, or they push their own Desktop/Documents in and double the count.

State the arithmetic to the user: "these steps take you from 497k to ~310k entries", not "this should help".

## Moving a tree out of the sync root to another drive (an owner-directed cut)

"Cut this folder and paste it on E:" is the one case that legitimately hydrates: he wants the bytes locally, outside
Dropbox. The order is copy -> verify -> remove, never move -> hope.

1. **Resolve the destination literally before writing anything.** List the drive root (`ls "E:/"`): the path he names
   can be an abbreviation of a folder that already exists (`E:\MITRA` for `E:\MITRA and Old Monarch`). Land the tree
   in the existing folder and print the resolved path in the report; do not create a near-duplicate directory beside it.
2. **Copy with robocopy, never `mv`.**
   `robocopy "$SRC" "$DST" /E /COPY:DAT /DCOPY:DAT /R:1 /W:1 /NFL /NDL /NP`
   Exit 1 means "files copied" (0 = nothing to do, >=8 = a real failure), so read the summary table rather than the
   exit code. Quote the table's byte total: `du` on the source reports allocated blocks, so a placeholder tree reads at
   under half its content (65 MB for 132 MB of real bytes) and looks like data loss that is not there.
3. **Prove equality before removing anything.** `scripts/verify_tree_copy.py <src> <dst>` compares the relative-path
   set, every size and every sha256, and prints `VERDICT OK` only at 0/0/0/0. Hashing reads every file, which hydrates
   the placeholders — that is the copy he asked for, so it is the one place where reading is the point.
4. **Remove the source, then check with `find`, not with `rm`'s silence.** `rm -rf "$SRC"`, then
   `find "$SRC" -type f | wc -l` must print 0 and `ls -d "$SRC"` must answer "No such file".
5. **Report itemised against the plan**: resolved destination, files/dirs/bytes, the verification line, what was left
   untouched beside it, and the net the removal leaves — the client books it as a delete and Deleted Files holds a
   30-day copy.

This order is the approval discipline, not a second approval: he asked for a cut, so executing it with a verified copy
in between needs no further question, but the counts are reconciled line by line afterwards.

## Pruning without taking the decision back to the owner

Cleanup on a synced tree is a move, never a delete, and the owner reviews the pile himself. Three rules make that work in practice.

1. **Move-only, into a pruning root outside the sync root.** The only mutator is a rename into `<pruning root>/<run-id>/<original path>`; no `os.remove`, `rmtree` or delete-API call belongs anywhere in the tooling. A pruning folder *inside* Dropbox is not pruning — the entries are still synced and the count does not fall.
2. **Ledger every item with a reason and a boundary.** Each row carries the original path, the new path, a reason code (conflict duplicate, temp artefact, regenerable bytecode, duplicate tree, empty file, broken download, exact duplicate), the evidence for it, both hashes, and two sentences: what the item **is** and what it **is not** ("the second copy Dropbox wrote when two devices saved the same path" / "not the live file, and not necessarily the newer content"). The is-not sentence is what stops a review mistaking a copy for the original.
3. **Answer the client's own confirmation yourself.** Moving a file out of the sync root makes the client ask whether to remove it from the account and every device. The owner must never see that question. Quit the client before the moves (`Stop-Process -Name Dropbox -Force`, restart in a `finally` so a crash leaves it coming back up), and run a watcher that matches only a Dropbox/Explorer window containing a move/remove phrase, journals what it saw, and clicks a button in a confirm allowlist. Any other dialog: log it and leave it alone.
4. **Memory is out of scope, decided by where the file lives, not by what it looks like.** A conflicted copy, a `.tmp` or a `.pyc` inside `MITRA Memory`, `0. AP Persistent AI Brain`, a `banks/`, `memories/`, `sessions/` or `skills/` tree is memory, however junky its name. Refuse those by path marker at both the policy gate and the executor, list them as skipped so the owner can see what was spared, and never let a pattern match alone authorise a move. The agent moves junk on its own authority; it never hands the owner a delete or an approval queue.
5. **Qualify junk by evidence, never by filename.** Only four things earn an automatic move: a failed transfer (`.crdownload`/`.part`/`.partial`), an application lock (`~$…`, `.DS_Store`, `thumbs.db`), a zero-byte artefact with a junk suffix (never an empty `.md`/`.txt`, which can be a deliberate marker), and a copy whose name carries `copy`/`(1)` **and** whose surviving sibling is the same size with an equal `sha256`. Everything else stays, even when it looks tired — the cost of leaving one redundant file is a few kilobytes; the cost of moving a variant is a lost version.

## Verification

- Re-run the count probe after cleanup and quote before/after.
- `du -sh` the folder you emptied to confirm the space actually left the synced tree.
- After moving a backup folder, confirm the archive copy still exists before declaring the folder redundant.

## Pitfalls & Rules

- **A liveness check is a two-minute answer, so give it in two minutes.** A silent stretch of evidence gathering on
  a status question reads as a stalled session and earns a bare interrupt; the user's follow-ups then have to
  re-state what he already told you. Lead with the verdict — a probe upload's timestamp, the last upload and
  download times, the churn rate — and put the mechanism after it. The first reply on a status question carries a
  verdict line even when the diagnosis is unfinished: "no commits since HH:MM, index pass running, still digging"
  costs one sentence and buys the rest of the investigation. An unbroken run of six or more diagnostic calls before
  the first sentence of state is how a bare `??` arrives.
  - **A forensic sequence is not an answer.** Walking 476k entries, opening the client's opaque stores and diffing
    two brains are multi-minute jobs; announce what is running and what it will settle before starting it, and send
    the cheap counters first.
  - **"It is running" is half an answer; name the load it is running under.** Alive and keeping up are two claims, and
    the owner holds you to the second: quote the event rate over a stated window, the newest event's timestamp, the
    writer (a cut, a scheduler, a live WAL) and the backlog it implies. A verdict given without the load gets a
    follow-up within minutes when a 30k-file operation is in flight.
- **`tasklist //FI "IMAGENAME eq Dropbox.exe"` returns nothing on this host.** MSYS hands the filter through in a form
  the tool ignores, and the empty list reads exactly like "the client is not running". Use `tasklist | grep -i dropbox`
  (several `Dropbox.exe` rows plus `DbxSvc.exe` is the healthy shape) and treat an empty *filtered* result as an
  unproven negative, not as evidence.
- **Launch the launcher, not the versioned exe.** `Client/Dropbox.exe` is a stable entry point that resolves
  `Client/<version>/` at run time; hard-coding the version folder means the start command dies the next time the
  client auto-updates. Locate it by listing `Client/`, and read the account plus sync root from
  `%LOCALAPPDATA%\Dropbox\info.json` rather than quoting a remembered path.
- **A client that is down writes no error.** A clean stop leaves nothing in any log, so "why did it stop" is
  answered only by timestamps — the last `config.dbx` / `icon.db` mtime and the newest `sync_history` row. Report
  the stop time as the last sign of life and say plainly that the cause is unknown unless a crash report exists.
- **Count before size, and never trust `du` for the number.** `du` and `find -exec du` re-stat every entry; at 500k files over a synced, partly-placeholder tree they exceed the terminal timeout and return nothing usable. File counts finish in a fraction of the time and answer the actual question. When you do need bytes, take them from `os.stat().st_size` in a Python walk, not from `du`: `du` reports **allocated** blocks, so an online-only tree reads as tens of megabytes while its logical size is gigabytes (`du -sh` gave 64 MB for a 2.62 GB tree). Report logical size and hydration separately — "174 GB logical, 96 GB hydrated, 77 GB online-only" — because the second number is what the disk and the first-sync cost actually is.
- **One traversal per call, backgrounded.** A raw `find` over a 500k-entry tree costs ~2.5 minutes here, and every extra question (per-folder counts, conflicts, `.git`, `node_modules`) is another full pass. Chaining two of them in one foreground call blows the  tool limit at 420 s and returns nothing. Write each count into a scratch file with `background=true, notify=true` and read the file; or use `dbagent inspect`, which answers the whole set in seconds.
- **Guard the walk's date bucketing.** `datetime.date.fromtimestamp(st.st_mtime)` raises `OSError [Errno 22]` on
  placeholder mtimes, which kills a whole walk after ~60k entries and reads as a crash rather than a bad timestamp.
  Wrap the conversion per file and count the failures in a `(bad-mtime)` bucket so the histogram still totals.
- **`node_modules` is the largest single cache class, and it must be counted with `-prune`.** `find . -type d -name node_modules | wc -l` counts every nested copy (325 on this estate) while the trees that hold the files are `find . -mindepth 2 -type d -name node_modules -prune` (45). Those 45 trees were 79,097 files — 16% of a 490k root — and moving them out is regenerable by `npm install`, so it is the cheapest large win after dated backups. Skip anything that fails with `Permission denied` (a running app holds it), log it, and finish the rest.
- **No Pycache in Sync:** Never sync `__pycache__` or `.pyc` files. Because these change on every execution, they create an infinite loop of conflict copies.
- **No Large Text Corpora:** Avoid syncing multi-gigabyte `.jsonl` files. Since they are text, Dropbox often re-syncs the entire file upon small appends, creating "Sync Storms".
- **SQLite has one writer; Dropbox has none.** Syncing a live `.db` lets every machine be a writer and lets Dropbox arbitrate, which it cannot do. `.db-wal`/`.db-shm` conflicts mean corruption is already possible, not just noisy. Relocate the live DB, publish immutable snapshots or replicas instead — full recipe in `references/sqlite-in-sync-folders.md`.
- **A multi-device estate is a requirement, not an objection.** When the user says they need the data on every device "always", the deliverable is a synced *view* (snapshot, replica, or rebuilt-from-text) with one writer — not a debate about whether syncing is safe. Answer the constraint they actually have, and state the lag each shape costs.
- **Classify conflicts before moving.** Systematic conflicts (same directory, same file type, recurring dates) are a live writer loop; moving them buys a week. One-offs are safe to move.
- **`.git/` never belongs in a sync root.** Git's own lockfiles and per-worktree `logs/HEAD` change constantly and conflict across machines.
- **Compile outside the sync root.** The sync filter driver adds latency to every open, and placeholder hydration stalls compilers. Build from a local path; sync sources only.
- **Moves inside Dropbox break absolute paths stored elsewhere.** Reorganising a folder (renaming, or nesting it under a new parent) silently kills every absolute path that pointed into it: desktop wallpaper, shortcuts, IDE project lists, app config. Before moving a top-level folder, ask what points at it; after moving one, check `HKCU:\Control Panel\Desktop\Wallpaper` and `Test-Path` on any path the user's software remembers. Machine-referenced assets belong in `%LOCALAPPDATA%`, with Dropbox holding only the source copy.
- **A responsive process is not a working client.** Windows `Responding=True` tests the message pump, not the sync
  session. Judge by CPU delta and established connections; a hung engine and a healthy one look identical in the
  process list.
- **A move out of the sync root is a deletion server-side.** `sync_history` records it as `delete / upload` — there is no move event — and the account's own copy sits in Deleted Files for 30 days. State both nets out loud (the pruning copy and Deleted Files) whenever you claim nothing was lost, or "nothing was deleted" reads as "the server copy is untouched".
- **A Restore click silently reverses the whole pass.** Move files out with the client running and Dropbox raises its
  removal prompt; if anything — the owner, an automated clicker, a stale watcher — answers *Restore* instead of the
  confirm label, the entire tree comes back and the entry count you just removed reappears. Re-count after every
  pass and treat a returning tree as a Restore, not a sync bug: check the journal for a `restore` row and the
  folder's mtime before re-running anything. This is the reason the executor quits the client and answers the
dialog itself rather than leaving the prompt for a human.
- **Do not reproduce the interruption in order to study it.** Moving one test file out while the client is running shows the owner the exact prompt he asked you to remove, and the dialog's timing is not instant — a six-second observation window misses it and teaches nothing. Probe with the client stopped, or not at all.
- **`sync_history` is a rolling buffer of roughly fifty events.** A missing event is not proof the client is dead —
  older rows are evicted. Use it to confirm success, never alone to confirm failure. After a mass move the buffer is
  *saturated* with `delete / upload` rows (50 of 50 observed), so an upload probe written during or just after the
  prune cannot appear until the delete queue drains — read that as "busy", not "broken".
- **A restarted client resets its CPU counter.** The client can restart itself while grinding a large delete queue;
  CPU then reads near zero and every process id changes. Read `StartTime` before comparing any two CPU samples: a
  low total after a mass move is a restart, not an idle engine. Judge liveness within one process lifetime
  (delta over ~70 s), and expect the tray to show a long deleting pass while the pruned entries leave the server.
- **`rules.dropboxignore` is per device and does not sync.** Write the same rules on every machine, and write them
  *before* pointing a new tree into Dropbox: the rules apply only to items created after they exist, so a live
  `.db-wal`/`.db-shm` already present keeps uploading until its local copy is checkpointed away.
- **A connectivity question is not a scan request.** Asked "how are you connected to Dropbox", the answer is the link targets, the brain size, the conflicted-copy count and the daemon state — four cheap facts. Reaching for a whole-tree `du` first burns the tool timeout and leaves the user watching silence until they interrupt. Measure the smallest thing that settles the question, answer, then go deeper only if asked.
- **An online-only placeholder cannot be relocated by rename, whatever you do with the client.** Three signatures,
  all verified on this estate: client stopped gives `WinError 404 — the cloud file provider exited unexpectedly`;
  client running gives a post-move `sha256 differs` because the file hydrates while it is being read, so a correct
  executor rolls back; a fully hydrated file the client holds gives `WinError 5 — access denied`. Check
  `Attributes` for `ReparsePoint` and leave those files where they are — a placeholder holds no local bytes and
  uploads nothing, so removing it buys no sync relief. The lever is client-side: mark the folder online-only or
  exclude it from selective sync.
- **Detect dehydration by attribute mask, not by a reparse tag.** `os.stat(p).st_file_attributes` carries
  `RECALL_ON_DATA_ACCESS` (`0x400000`) and `OFFLINE` (`0x1000`); a dehydrated cloud file on this estate reads
  `5248544` (`Archive|Sparse|ReparsePoint|Offline|Recall|Unpinned`). A check that only looks for `ReparsePoint`, or
  only for the `Offline` flag, can report **zero** placeholders while tens of thousands exist — so reconcile any
  tool's placeholder count against a direct mask pass before quoting it. Test the union
  `0x400000 | 0x40000 | 0x1000` as well, because `RECALL_ON_OPEN` (`0x40000`) also marks files that are not locally
  resident: on one measured 482k root the strict mask gave **65,518 files / 77.63 GB** while the union gave
  **173,665 / 80.90 GB**. The strict number answers "dehydrated on data access"; the union answers "not on this
  disk". Quote which mask you used — publishing the strict count alone undercounts the estate by a factor of 2.6.
- **A conflicted copy's mtime is not the conflict date.** The date lives in the filename
  (`<name> (<device>'s conflicted copy YYYY-MM-DD).ext`); the mtime can be days earlier because the file was copied
  with its original timestamps. Order incidents by the filename date, and treat the device name in the filename as
  the only device inventory a personal account gives you: Dropbox exposes the device list only through the Business
  API, so conflict filenames plus per-device folders are the evidence. The account display name (`<Full Name>'s
  conflicted copy`) names the account, not the machine.
- **Say what a duplicate estimate is.** Grouping files by `(basename.lower(), size)` finds redundant copies cheaply and
  is a **floor**, not a total: it misses same-content-different-name and over-counts same-name-different-content. Label
  it "name+size, hash-unverified" and offer `content_hash` confirmation per group only when the owner asks for the
  exact figure.
- **Account usage above the local tree is expected, not a bug.** When quota shows far more bytes than the sync root
  holds, the gap is other devices' files, version history and 30-day deleted files. State it as inference, not
  measurement — the personal API has no endpoint that attributes usage per device.
- **Reading to verify is not free: it hydrates.** Stat before read. Hashing or opening a 1.4 GB placeholder to
  "check integrity" downloads the whole file, and the download is then the sync activity the owner reports back to
  you. Verify placeholders by `Length` from metadata, or by the server's own `size`/`content_hash` via the API.
- **Index Limits:** Be mindful of total file counts. Crossing 500k files significantly increases CPU/RAM usage of the Dropbox client — expect the main `Dropbox.exe` to hold multiple GB resident.
- **`rm -rf` reports `Device or resource busy` while every file is already gone.** The client keeps a handle on a
  directory it is indexing, so the last empty folder refuses to disappear and the command exits 1 — which reads as a
  failed delete sitting next to a destination copy that is in fact complete. Check what remains first
  (`find "$SRC" -type f | wc -l`): at zero files, sleep a few seconds and retry the `rm` once. Escalating, forcing, or
  re-copying a several-hundred-file tree costs minutes and adds nothing.


Estate notes relocated from MEMORY.md on 2026-10-21 (verbatim, may be stale): references/estate-notes.md
