# Live SQLite inside a synced folder

A file-sync daemon and a database want opposite things. Dropbox replicates whole files and
resolves divergence by inventing a second filename; SQLite expects one writer and a coherent
WAL. There is no configuration that makes them agree.

## The three files that matter

`.db`, `.db-wal`, `.db-shm` are one logical database split across three files, and Dropbox syncs
each independently, at different times, from every machine. A conflict on any one of them is not
a backup — it is a torn transaction. Finding `*.db-wal (SomeMachine's conflicted copy)` in the sync
root means corruption is already possible, not merely pending.

## Diagnose before advising

```bash
find "$HOME/Dropbox" -name "*conflicted copy*" -printf "%TY-%Tm-%Td  %10s  %p\n" | sort
```

Bucket by file type. `.db`/`-wal`/`-shm` triples plus `*.jsonl` plus `__pycache__` is a live writer
loop: every machine re-writes, every machine uploads, Dropbox arbitrates, repeat. Purging the
conflict files alone buys about a week.

## Choosing the fix — the user's device count decides it

Ask one question before proposing anything: **does the user need this data on more than one device?**
If yes, "move it to local disk" is not an answer they will accept, and presenting it as one
wastes a round trip. The real choice is how the synced view is produced.

| Shape | How it works | Lag | Cost | Use when |
|---|---|---|---|---|
| Local + periodic snapshot | Live DB on local disk; `VACUUM INTO` a complete copy on a timer, written to the sync root as a NEW timestamped file, never overwriting | minutes | one file per cycle | simplest thing that works; single writer; readers tolerate staleness |
| Replication | Litestream streams WAL frames to a replica store; other devices follow it and materialise a local `.db` | ~1 s | bytes per write | user wants a real local file on every device that is always current |
| Text as source of truth | Rows mirrored to plain text; SQLite rebuilt locally from the text | write interval | one small text file per write | user needs readable, merge-safe, git-able memory — see `mitra-memory-store` `references/markdown-mirror.md` |
| Primary + API | One host holds the DB; devices call an endpoint | network | none local | host is genuinely always-on and latency is acceptable |

Two rules hold for all four:

- **Immutable publishes only.** Every write to the sync root must land as a NEW file (timestamp or
  sequence in the name). A rewritten file is what creates conflicts; a new file cannot conflict with
  anything.
- **One writer.** Whichever shape you pick, exactly one process applies writes. A follower that can
  write upstream turns the design back into the problem it was solving.

## Replication tools: what is a fix and what is a second problem

The question "can we just use <sync tool> instead?" arrives as soon as the diagnosis lands. Judge a
candidate on three things, in this order: **does it run on every machine that writes** (Windows
included), **does it remove the file-sync daemon from the database path**, and **is it out of
prototype**. A tool that fails the first two renames the problem.

| Tool | What it actually is | Fits here? |
|---|---|---|
| Litestream | Background process streaming WAL frames to object storage; single writer, restore from object store | Only as backup/DR. It does not give a second machine a writable copy. |
| LiteFS | FUSE filesystem, one primary writer, replication to read replicas | No Windows support, and the single primary is the wrong shape for a laptop plus a desktop that are both online at different hours. |
| Syzy (`wjordan/syzy`) | Local-first multi-writer replication for SQLite and Postgres: standard local file, last-writer-wins per row with a `syzy_conflicts` table, durability in object storage | Technically the closest match to "several of my machines write one brain", but ships Linux and macOS only, is pre-1.0 by its own README, and wants an object-storage bucket — which also means client data leaves the estate. Revisit if a Windows build and a local-storage backend land. |
| SQLSync (`orbitinghail`) | Offline-first wrapper for web-app state, synced through its own coordinator | Wrong shape: browser/edge state, prototype-stage, and it replaces the sync daemon with a service you now have to run. |
| Turso / libSQL embedded replicas | Local replica of a primary, reads local, writes forwarded | Real option when a host is always available, but it adds a primary to operate and a network dependency to a store that currently works offline. |
| cr-sqlite | CRDT extension merged in-process, multi-writer | Merges correctly and runs locally, but every table has to be CRDT-friendly and schema changes get fragile. |

Two questions decide most of these conversations:

- **Where does the data sleep?** Object storage satisfies durability and fails a local-only
  governance rule in the same sentence. Check the rule before proposing the bucket.
- **Who is online?** Multi-writer replication buys concurrent edits across machines that are up at
  the same time. If the machines are rarely on together, text-as-truth plus a rebuild costs nothing
  and removes the whole class of conflict.

State the platform support and the maturity line explicitly — "Linux and macOS only" and "pre-1.0,
APIs may change" are the two facts that end the discussion honestly.

## Snapshot recipe

```python
import sqlite3, pathlib, datetime
src = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
dst_path = out / f"{db.stem}-{datetime.datetime.now():%Y%m%d-%H%M%S}.db"
src.backup(sqlite3.connect(dst_path))          # atomic against a live writer
```

`Connection.backup()` does not need the source closed and is safe while the gateway holds it open.
`VACUUM INTO` also works against a live file — measured on a read-only URI connection to a WAL
shard the gateway held open: sub-second, and the copy folded a 4 MB WAL into one clean file. Use
`.backup()` when writers are active (it steps page by page and tolerates a busy source); use
`VACUUM INTO` when you also want the output compacted. Either way, write the copy outside the sync
root first and publish it there as a new file.

Keep the last N snapshots and delete older ones in the same job, or the sync root grows without
bound and you have recreated the index problem you were fixing.

## Transport without the sync daemon

When the answer is "stop folder-mirroring this path", the file still has to arrive. Send one chosen
file over the HTTP API instead of letting the daemon watch a directory:

- **Scope the app to a folder, not the account.** Dropbox app with App Folder access and only
  `files.content.write` / `files.content.read`; a leaked token then reaches snapshots, not client
  documents. Keep the refresh token in the harness `.env`, never in a synced folder.
- **Size the call.** `/files/upload` takes one file up to 150 MiB; larger files need an upload
  session. One snapshot a night is nowhere near a rate limit; 21 shards every 15 minutes is the
  usage that gets an app throttled.
- **Pick rclone as the default client** — maintained, native Windows binary, Dropbox backend,
  resumable chunked uploads, `--checksum` verification. `dropbox_uploader.sh`
  (`andreafabrizi/Dropbox-Uploader`) is a single bash script on API v2 with refresh-token support:
  fine from Git Bash when no new binary is wanted, but its last commit is 2021, it has no releases
  and no resumable uploads.
- **Never point the API at a folder the desktop client also mirrors.** Two writers on one path
  produce conflicted copies, which is the fault being removed. Either the folder is API-only or it
  is client-synced.
- **The API is transport, not consistency.** It moves the bytes you hand it; it does not checkpoint,
  lock or merge. Snapshot first (above), publish second.

## Pitfalls

- **Do not sync the directory, sync the artefact.** Excluding `*.db-wal` from the sync tool is not a
  fix, and it fails more quietly than people expect: in WAL mode the main `.db` is a *valid*
  database at its last checkpoint, so it opens fine and `integrity_check` passes — it has simply
  lost every transaction committed since that checkpoint. Measured on a live shard: `index.db` was
  20 KB on disk while `index.db-wal` held 4 MB, so a copy of the file alone discarded roughly 99% of
  that shard's committed data with nothing to notice. Lead with that number: silent loss is the
  argument, not corruption.
- **`Device or resource busy` on move.** A live SQLite file cannot be relocated while the owning
  process runs. Snapshot to the new location, restart the process, then delete the original.
- **Verify the copy reads back**: `PRAGMA integrity_check` plus a row count per table, on the
  destination, before deleting the source. A file that copies at the right size can still be torn.
- **A backup inside the sync root is not a backup.** A `*.bak-<date>/` folder sitting in Dropbox is
  a second copy of the same bytes competing for the same index. Confirm the archive exists elsewhere,
  then remove the folder from the synced tree.
