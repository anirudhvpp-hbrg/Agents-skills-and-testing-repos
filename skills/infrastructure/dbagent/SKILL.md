---
name: dbagent
description: Use when Dropbox clogs or conflicts. Move-only, journaled.
version: 2.1.0
author: MITRA
license: MIT
metadata:
  hermes:
    tags: [dropbox, sync, storage, integrity, pipeline]
    related_skills: [dropbox-maintenance, mitra-memory-store]
---

## When to Use

Use when Dropbox is slow, stuck, or producing conflicted copies; when a memory
or session file may be corrupt; when the sync root's entry count needs a
measured answer; or before any cleanup that touches the synced tree.

Not for: uploading or sharing files (use the Dropbox connector), or editing
memory content (use `mitra-memory-store`).

# DBAgent — Dropbox pipeline steward

Runtime: `C:\Users\aniru\Documents\MitraHermes\dbagent` (stdlib only, Python 3.13/3.14).
Launcher: `C:\Users\aniru\Documents\MitraHermes\dbagent\bin\dbagent.cmd`.
Config: `%USERPROFILE%\Documents\MitraData\MitraHermesAgent\dbagent\config.toml` (created on first run).
Agent card: `Dropbox/MITRA/40 MITRA/40 Agents/dbagent/AGENT.md`.
Spec: `Dropbox/MITRA/40 MITRA/50 Capabilities/DBAGENT-ENGINEERING-SPEC-v2.1.md`.
Ledger schema, reason codes and the restore procedure: `references/pruning-ledger.md`.

Deletion candidates route through `C:\MITRA\tools\to_delete.py <paths> --reason "..."` (owner default,
2026-10-21): zipped, verified entry by entry, moved to `Dropbox\1. All Important Docs\to delete` with a row
in `DELETION-LOG.csv`. One deliberate exception: DBAgent's own build-junk pruning (pycache, temp, `node_modules`, `.git`) stays in `C:\Users\aniru\Pruning` because that root must sit outside Dropbox — `config._validate` refuses to start otherwise, since moving junk into the sync root adds entries instead of removing them.
Moving the live SQLite brain out of the sync root: `references/brain-cutover.md`.

## Answer a performance question in two calls

1. `python -m dbagent status` — cached snapshot + live client check, one screen.
2. If the snapshot is stale: `python -m dbagent inspect --json <path>` — a fresh
   walk. 483k files took 13.5 s; over ~250k with a cold cache, run it with
   `background=true` because the 180 s foreground limit is real on this host.

Lead with the file count. File count, not bandwidth and not total size, is what
decides whether the client's indexer is the bottleneck.

exit codes: 0 ok/warning · 1 degraded · 2 critical.

## What each command is for

| Command | Use |
|---|---|
| `status [--fresh] [--sample 70]` | verdict + critical/degraded findings |
| `inspect [--json f]` | full measured report, top folders, client, sync history |
| `plan <op> [--path P]` | dry run: items, entries, bytes, authorisation preview |
| `apply <op> --role <r>` | bounded, journaled move; `--limit N` caps items |
| `sweep [--role r]` | one pass over every safe class: bytecode, temp, conflicts, blanks, broken downloads, byte-identical duplicates |
| `restore --run <id> [--only s]` | move pruned items back |
| `pruning` | what is waiting for the owner's review, grouped by reason code |
| `ledger [--rebuild]` | why each item is in Pruning; rebuild LEDGER.* from the audit journal |
| `journal verify [--tail N]` | tamper-evident audit chain |
| `guard` | proves protected roots resolve and the brain is refused |
| `hash <path>` / `api hash-check --path /p` | both hash conventions, settled against the server |
| `guest issue --pipeline X --ops a,b --ttl 900` | expiring scoped worker |
| `watch --quiet` | cron entry: silent when healthy, writes an incident file when not |
| `churn [--window 240]` | names the writer behind pointless syncing; exit 1 when it finds one |

Ops: `prune_pycache`, `prune_temp`, `quarantine_conflict`, `prune_sweep`
(administrator); `restart_client`, `structural_move` (need `--approve <token>`);
`restore`.

`sweep` is the default action when the owner says "take the call": it runs the
four safe classes without asking. Its evidence rules — what qualifies, what is
deliberately left alone — live in `references/pruning-ledger.md`. Do not widen
them by name matching alone: a filename says what a file looks like, not whether
it is junk.

## Rules that must not be relaxed

- **Nothing is deleted.** Every removal is a rename into `C:\Users\aniru\Pruning\<run-id>\`.
  The owner reviews and deletes. Do not add a delete path to the runtime.
- **Pruning lives outside the sync root.** `config._validate` refuses to start
  if `pruning_root` is inside `dropbox_root`; moving files inside Dropbox adds
  entries, it does not remove them. Keep the pruning root on the same volume as
  Dropbox so every move is an `os.rename` — atomic, instant, and reversible —
  rather than a copy that can half-finish and hydrate placeholders.
- **The active brain is a protected root.** `Dropbox/0. AP Persistent AI Brain/**`,
  `MITRA Memory/Meeting Intelligence`, `40 MITRA/00 Identity`, `40 MITRA/10 Memory`
  and the HERMES_HOME junctions into them. The guard resolves junctions, so a
  second name for the same files is still refused. Run `guard` after editing
  the protected list.
- **Never move a live `.db-wal`.** A WAL under a running reader is data. Report
  it and move the database out of the sync root instead. A *conflicted copy* of a
  WAL is a duplicate, but quarantine it only when it sits outside every memory
  tree: a conflicted copy inside `MITRA Memory` or the brain is still memory, and
  its removal reads to the owner as losing memory. Report those, never move them.
- **Memory is refused by name, not only by configured root.** A configured list
  only protects trees somebody remembered to list; new ones appear under new
  names on other devices. Both the policy gate (S) and the executor
  (`paths.assert_mutable`) refuse any path whose segments contain `mitra memory`,
  `memories`, `memory`, `banks`, `mnemopi`, `brain`, `sessions`, `skills`,
  `skill-bundles`, `knowledge-graph` or `preimages`. Prove it with `plan <op>`:
  memory candidates appear under `protected (skipped, N)` with their paths named,
  never in the item list. A memory conflict is reported to the owner, never moved.
- **The agent moves; the owner never approves a move.** `autonomous = true` in
  config is the default and the intended state: junk goes to `Pruning` on the
  agent's own authority, with a ledger row, and the owner is told afterwards. The
  `--approve` token exists for `structural_move` and `restart_client` only —
  whole-tree moves and process control. Never ask the owner to delete anything,
  and never present a per-file approval queue: `Pruning` is his queue, the agent
  only fills it. Turning autonomy off by reflex is itself a failure — it moves the
  work back onto him, which is the thing this agent exists to remove.
- **Three failed repairs open the breaker.** Do not clear it to "try again";
  `circuit reset --op <op> --by <name>` is a human act.
- **Every row in Pruning carries a reason and a boundary.** `LEDGER.csv` /
  `LEDGER.jsonl` / `README.md` hold, per item: original path, pruning path,
  reason code, evidence, both hashes, and the two sentences the owner asked for —
  what the item **is** and what it **is not** (a conflicted copy is "the second
  copy Dropbox wrote", and is *not* "the live file, nor necessarily the newer
  content"). A run that moves something without a ledger row is a failed run,
  even if the sha256 matched.
- **Run `journal verify` after any apply.** A broken chain means the record of
  what happened is not trustworthy, which outranks the repair itself.

## Diagnosis order (cheap to expensive)

1. File count and per-folder breakdown (`status` / `inspect`).
2. Conflicted copies — classify before moving: `.git/`, `__pycache__`,
   `build/`, `*.db-wal`, append-only `*.jsonl`, one-offs.
3. Client liveness by CPU delta, not by the process list: `status --sample 70`.
   Identical CPU with no established `162.125.*` sockets is a hung engine.
4. `sync_history` tail (`inspect` prints it) — a rolling buffer of ~50 events;
   absence of an event proves nothing.
5. When the owner asks what the client's "syncing N files" is: Dropbox exposes no queue,
   so attribute it — `sync_history` gives the last events with their direction, and the files
   modified inside the same window are the candidates. Report the list as attribution, not
   as the client's own queue, and check whether the set is steady-state before calling it a
   backlog: a memory database's `.db-wal` pair plus a handful of counters will show the same
   small count forever. `sync_and_storage.db` has per-file rows but no pending flag — do not
   read the queue out of `last_modified`, it is not one.

## Pitfalls learned on this estate

- The scan skips `.git` interiors and `__pycache__` interiors deliberately: it
  counts the directory and moves on, because descending is where the time goes.
- Online-only placeholders are verified by size, never hashed, so a prune can
  never trigger a multi-GB hydration.
- The manifest copy lives in `Dropbox/0. DBagent/` so the review list is visible
  from another device even though the files themselves are local.
- **A move out of the sync root is a deletion as far as Dropbox is concerned.**
  The client records it as `delete / upload` in `sync_history` (there is no move
  event) and raises its own "these files will be removed from your account and
  every device" confirmation. Answering that is the agent's job, not the
  owner's: `apply` stops the client first (`quiesce_client = true`) and runs the
  `dialog` watcher, which matches only a Dropbox/Explorer window containing a
  move/remove phrase, journals what it saw, and clicks a confirm label from its
  allowlist. Never tell the owner to dismiss it, and never click Restore —
  Restore pulls the files back into the sync root and reverses the prune.
  Nothing is lost either way: the `Pruning` copy plus Dropbox's 30-day Deleted
  Files are the double net.
- **The dialog is not instant.** A move-out seen with the client running may not
  prompt for minutes, so a short observation window proves nothing either way;
  judge the fix by the journal's `quiesce_client` / `dropbox_dialog_*` records,
  not by having watched for six seconds.
- **`ledger --rebuild` reads the audit journal, where intent records carry
  `before` and result records carry `after`.** Reading only `before` yields zero
  sizes for every row and looks like a broken ledger; fall back
  `before or after`.
- **A filename pattern is not a scope.** `*conflicted copy*`, `*.tmp` and `*.pyc`
  say what a file *looks like*, not whether it is yours to move. A conflicted
  copy of `mnemopi.db-wal` matches the junk pattern and is memory; moving it
  makes the owner watch his memory leave Dropbox. Decide scope by where the file
  lives (memory marker), then by what it is.
- **Undo a wrong move with `restore`, not with an apology.** Every run is
  reversible by construction, so the repair is mechanical: find the run id in
  `LEDGER.jsonl`, `restore --run <id> --only "<path fragment>"`, confirm the
  original path exists again with its old mtime, then run `guard` and the two
  memory-refusal probes so the same class of move cannot happen twice.
- Report a pass only with the verification line beside it (`sha256 identical`,
  `chain intact`); otherwise say the check did not run.
- **`execute` silently moves nothing when the plan's `op` is not a registered
  op name.** `_execute_items` authorises every item against `policy.OPS`, so an
  invented label like `prune_duplicate_video` returns `moved: 0, failed: 0` with
  the items counted as skipped and no error raised. Reuse the op that already
  carries the capability you need (`prune_sweep` for duplicate-class moves) or
  add the op to `policy.OPS` first, then check `skipped` in the report — a
  zero-move report is a bug signal, never "nothing to do".
- **One plan item bigger than `max_bytes_per_run` is refused as blast radius.**
  A 4.6 GB tree fails the B term while each of its files passes. Split the tree
  into per-file items; the same run then stops at the byte budget and a second
  run finishes the rest. Read `policy.authorize(...).violations` to see the
  number instead of guessing why nothing moved.
- **Never hydrate a file just to remove it.** Getting content out of Dropbox
  needs no download: delete the path through the Dropbox API, which moves it to
  Deleted files for 30 days. Copying first downloads every byte through the
  cloud filter (4.9 GB took minutes and bought nothing the trash does not
  already provide) and the owner will call it out. Download only when the owner
  asks for a local copy, and say how many bytes that will cost before starting — then follow the copy →
  `scripts/verify_tree_copy.py` → remove order in `dropbox-maintenance`, because a cut the owner asked for is the one
  case where hydration is the point.
  Delete the folder in one API entry, not per file: read `get_file_metadata`
  first so you can quote the server's own size, then confirm the delete with a
  metadata call that returns `NOT_FOUND`, and tell the owner the restore path
  (Deleted files, 30 days).
- **Filter placeholders out of any plan before executing it.** A file whose
  attributes include `ReparsePoint` is Dropbox-managed and will not rename: the
  client stopped gives `WinError 404 cloud file provider exited`, the client
  running gives `sha256 differs after move` (it hydrates mid-read) and the
  executor rolls back. Check attributes first and leave them in place — they
  cost no local bytes and upload nothing.
- **Never construct a filename to stat a file.** Paths here carry en dashes and
  typographic apostrophes; a hand-typed `-` returns empty from `Get-Item`, which
  reads as `GONE` and makes a present file look deleted. Glob instead:
  `Get-ChildItem -LiteralPath <dir> -Recurse -File -Filter "*<fragment>*"`, and
  read `Attributes` and `Length` from the result.
- **`status` can report `placeholders 0` while most of the tree is dehydrated.**
  The counter is not evidence. On this estate a scan reported zero while 65,518
  files carried `RECALL_ON_DATA_ACCESS`/`OFFLINE`; the same run's `du -sh` on one
  tree returned 64 MB for a 2.62 GB logical tree, which is the tell. Before
  quoting hydration, measure it yourself: `os.stat(p).st_file_attributes` with
  `0x400000` (recall) or `0x1000` (offline) set. A zero from the tool plus a
  plausible `du` is the failure shape, not the healthy one.
- **`wal_shm` double-counts.** It reported 488 where a direct pass found 244 files
  (126 `.db-wal` + 118 `.db-shm`) — each file is matched by both pattern loops.
  Count the two suffixes separately and quote the split; a doubled number in a
  report is the kind of error the owner will spot first.
- **A sweep that fails on a handful of items is placeholders, not permissions.**
  The failed count sits in the low single digits while `moved` is zero or one,
  because the executor rolls back every rename of a cloud-managed file. Read the
  plan's failed list before re-running: a second identical run buys nothing, and
  widening the op is how a blast-radius refusal gets mistaken for a bug.


Estate notes relocated from MEMORY.md on 2026-10-21 (verbatim, may be stale): references/estate-notes.md
