# The Pruning ledger

What every moved item leaves behind, so the owner can review the pile without
asking you what anything is. Three files at the pruning root: `LEDGER.jsonl`
(append-only, authoritative), `LEDGER.csv` (same rows for a spreadsheet), and
`README.md` (regenerated summary, code table, restore instructions). A copy of
the CSV is mirrored into `Dropbox/0. DBagent/PRUNING-LEDGER.csv` so the list is
visible from another device even though the files themselves are local.

## Columns

| column | meaning |
|---|---|
| `at` | ISO timestamp of the move |
| `run_id` | `<YYYYmmddTHHMMSS>-<op>`; also the folder name under the pruning root |
| `reason_code` | see the table below |
| `original_path` | where it came from — the path `restore` puts it back to |
| `pruning_path` | where it now sits |
| `kind` | `file` or `dir` |
| `entries`, `size_bytes` | files inside and bytes; directories carry a count |
| `sha256`, `dropbox_content_hash` | computed before the move; empty for online-only placeholders (never hydrated) |
| `evidence` | the fact that justifies the code: mtime, extension, whether the original path still exists |
| `stands_for_is`, `stands_for_is_not` | the two sentences — what the item is, and what it is not |

## Reason codes and their boundaries

| code | is | is not |
|---|---|---|
| `REGENERABLE_BYTECODE` | a compiled cache of Python source present elsewhere in the tree | source code, config, or anything written by hand |
| `TEMP_ARTIFACT` | a scratch file the writing application left behind | the saved document, or a version of it |
| `CONFLICT_DUPLICATE` | the second copy Dropbox wrote when two devices saved one path | the live file at that path, nor necessarily the newer content |
| `DUPLICATE_TREE` | a complete second copy of a tree still present in the sync root | unique work, or the only remaining copy |
| `EMPTY_FILE` | a file of zero bytes that something opened and never wrote | a deliberate placeholder, unless its name says so |
| `BROKEN_DOWNLOAD` | an unfinished transfer or an application lock file | the finished document; that one, if it arrived, has a different name |
| `EXACT_DUPLICATE` | a second copy whose SHA-256 equals the surviving file's | a newer version, a variant, or the only copy of anything |
| `STALE_BUILD_OUTPUT` | output a compiler regenerates from the source beside it | a handmade asset or a shipped artefact |
| `OWNER_REQUESTED` | an item the owner asked to move | assessed by the agent; his reason is in the manifest |

The `is not` sentence is the one that matters. A review that cannot tell a copy
from the original will either keep both forever or delete the wrong one.

## What qualifies for the sweep, and what is deliberately left

`prune_sweep` is the only operation that decides on its own what is junk. It
moves a file only when the evidence for one of the three codes is present at the
moment of the move; the prefilter (name shape) never authorises anything by
itself.

| test | code | condition that must also hold |
|---|---|---|
| suffix in `.crdownload .part .partial .download` | `BROKEN_DOWNLOAD` | nothing else — the transfer never completed |
| name starts `~$`, or is `.ds_store` / `thumbs.db` / `desktop.ini` | `BROKEN_DOWNLOAD` | nothing else — an application lock, not a document |
| zero bytes **and** suffix in `.tmp .log .jsonl .db-wal .db-shm` | `EMPTY_FILE` | zero-**byte** `.md`/`.txt`/`.json` are left alone: an empty marker file can be meaningful |
| name carries `copy` / ` - copy` / `(copy)` / ` (1)` **and** the stripped name exists **and** sizes are equal **and** `sha256` matches | `EXACT_DUPLICATE` | all four conditions. A same-named file with different content is a variant, and stays |

Refused regardless of the test: any path carrying a memory marker (`mitra memory`,
`memories`, `memory`, `banks`, `mnemopi`, `brain`, `sessions`, `skills`,
`skill-bundles`, `knowledge-graph`, `preimages`), anything under a protected
root, anything outside the sync root. Those appear in the plan under
`protected (skipped, N)` with their paths named, so the owner can see what was
spared.

A sweep reports per class (`moved N · failed N · MB · ledger rows N`) and a
total. A run that moved items but wrote zero ledger rows is a failed run even
when every `sha256` matched.

## Rebuilding after a lost ledger

`dbagent ledger --rebuild` derives rows from the audit journal. Intent records
carry `before`, result records carry `after`; read `before or after` or every
size comes back zero. It also stamps `evidence: recovered from journal`, which
is honest — a rebuilt row is a reconstruction, not the original observation.

## Restoring

`dbagent restore --run <run-id> [--only <path fragment>]` walks that run's folder
and moves each item back to `original_path`. It refuses to overwrite an existing
file, journals a `restore` result per item, and cannot reach a protected or
memory-like path because the same gate runs on the way back. Use it to undo a
wrong move instead of apologising; then confirm the file is back with its old
mtime.

**A restore does not rewrite the ledger.** The restore is journaled, but
`ledger --rebuild` skips restore rows by design, so `LEDGER.*` still shows the
item as pruned and the totals overstate the pile. When reviewing, count a row as
live only if its `pruning_path` still exists, and quote that number rather than
the ledger total.
