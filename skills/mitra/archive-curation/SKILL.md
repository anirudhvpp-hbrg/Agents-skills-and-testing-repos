---
name: archive-curation
description: "Use when curating a large archive into a shelf."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [curation, dropbox, files, architecture]
---

# Archive curation

Trigger: "curate this folder", "move the important files out", "this archive is a mess", "to delete".

Target shape — `Dropbox\1. All Important Docs`, three primary folders and nothing else:

```
1. Files by Format/   Documents, Decks, Workbooks, Transcripts and Text, Markdown Notes,
                      Web and Exports, Data and Config, Code  ->  <Client or Domain>/
2. Notes and Knowledge/  INDEX.md, INTERNALIZATION-REPORT.md, CORPUS-MAP.md,
                         ARCHITECTURE-DECISIONS.md, CURATION-LOG.csv, Converted Markdown/
to delete/            MANIFEST.md + the junk, moved never deleted
```

## When to Use

- "Curate this folder", "move the important files out", "this archive is a mess", "set up a to-delete pile".
- A 10 GB+ archive must become something a person can browse, and the junk has to go somewhere safe.
- After an internalisation run, when the material needs a readable shelf beside the brain.

## Procedure

1. **Inventory before deciding.** Walk the tree once, record `path,size,mtime,ext`, and print per-top-folder
   size and extension histograms. You cannot tell junk from knowledge by memory.
2. **Internalise the text first** (skill `mitra-internalize`): text-native files straight in, binaries
   converted by any2md one file per subprocess. Memory is the durable output; the shelf is for reading.
3. **Copy, do not move, the keepers.** Doc/code extensions only; skip vendor trees, caches, `.pyc`,
   archives. Format bucket from the extension, domain from a fixed keyword table over path+filename,
   `General` when nothing matches. Skip byte-identical duplicates (md5), keep same-name-different-bytes
   variants: that difference is revision history.
4. **Move junk, never delete.** Vendor dumps, `temp_store` SQLite caches, byte-identical duplicate zips,
   Dropbox conflicted copies. Preserve the original folder name under `to delete` and log every move.
   Zip the batch first with `C:\MITRA\tools\to_delete.py <paths> --reason "..."` (owner default, 2026-10-21):
   one zip per action is the review unit, it verifies every entry by sha256 before removing a source, and it
   writes the row to `to delete\DELETION-LOG.csv` — so a batch is one glance and one decision, not forty files.
5. **Log everything to one CSV** (`action,source,destination,bytes,rule`), then verify that every logged
   destination exists and that no row is `failed`.
6. **Never bulk-move multi-GB machine artefacts** (fine-tuning corpora, migration zips). Moving them only
   relocates the Dropbox sync cost; list them in `MANIFEST.md` as "not moved, here is why" instead.
7. **Write the notes from live counts** (query the shards), never from numbers copied out of earlier output.

## Unpacking archive batches (export zips)

Trigger: "extract these zips", "make sure none of the notes are skipped", "pull the key folders out".

1. **Read the archives before writing anything.** Per zip: member count, the top two path levels with
   counts, and an extension histogram. An export block normally carries one named folder plus a
   `<folder> <32-hex-id>.md` page beside it — that page is itself a note, so extract it too, do not
   "clean" it away. Say which folder each block came from; that is the "key folder" the owner named.
2. **Extract with `scripts/extract_verified.py <dest> <archive-or-dir>...`.** It writes every member itself
   under a `\\?\` prefix, then re-reads each written file and compares size + CRC32 against the zip
   directory entry. `ZipFile.extract()` cannot: it assembles the target path internally, so one member
   deeper than 260 characters raises `FileNotFoundError` mid-batch and leaves a half-populated tree that
   looks finished.
3. **Reconcile three from disk: files on disk = unique member paths across all archives = sum of the
   per-archive member counts.** Zero shared relative paths means no silent overwrite; where two archives
   share a path, extract them to separate destinations rather than letting the second replace the first.
4. **Characterise the batch, do not just count it.** Zero-byte files; files under ~200 bytes (real stubs —
   `# Untitled`, register placeholders — report them as stubs, never as truncation); and duplicate-content
   groups by sha256, which is the evidence that nothing was lost when the same note rides in two blocks.
   Leave dedupe to a separate instruction; do not do it inside the extraction.
5. Report per-archive rows plus the total, and name the branch that needed the long-path prefix — that is
   why Explorer or a plain `unzip` failed on it.

## Empty and shell directory trees

When the question is "is this folder junk / empty / ghost?", the answer is a count, not an impression.

1. Measure the whole tree with hidden and system entries included. Bash: `find <root> -type f | wc -l` and
   `find <root> -type d | wc -l`. PowerShell: `Get-ChildItem <root> -Force -Recurse | ? {!$_.PSIsContainer}`
   for files, the same without the filter for directories, and `Measure-Object Length -Sum` for bytes. Report
   directories, files and bytes together — a tree of 6,000 folders holding 3 files and 451 bytes is a
   skeleton, and the numbers say so in one line.
2. Check whether the "folders" are real. `ls -la` shows a junction or symlink as an ordinary `drwxr-xr-x`
   directory, so count reparse points (`$_.Attributes -match 'ReparsePoint'`) before calling the tree real
   disk state rather than a pointer to it.
3. Read the directory timestamp spread. Every directory of a tree stamped inside a few seconds means one
   bulk operation recreated the folder structure and wrote no files — a copy or move that transferred the
   skeleton only. Deep, individually aged directories mean a real archive that was stripped of its files.
4. Look at a sibling with the same shape before declaring the layout lost. A parallel folder often keeps the
   real files; report what it holds and leave it for its own decision.

Disposing of one: `to_delete.py` zips FILES only (`iter_files` walks filenames), so a ghost tree yields a
~1 KB zip with no record of the structure it took with it. Write a directory-skeleton sidecar into the shelf
first — `<batch>-DIRS.txt`, the sorted relative paths (`find "<root>" -type d | LC_ALL=C sort`) under a
three-line header giving the directory count, the file count and byte total, and the timestamp span — then
name that sidecar in `--reason` so the ledger row points at it. Order: sidecar, `--dry`, real run with
`--batch <name>`, then verify the source is absent, `zipfile.testzip()` returns None, and the row in
`DELETION-LOG.csv` shows `verified=yes, removed=<items>`. Report planned against done item by item; the
empty directories count as removed items even though they contribute no bytes.

When the owner instead asks to keep the tree but split it — "move the files to a single folder, the empty
folders tree to another" — flatten the files into one dated folder inside the synced shelf (they are the
only copy, so a Desktop folder is not a home for them), keep the provenance map beside them, and rename the
emptied skeleton to a local `Desktop\<Name>_EmptyTree` rather than putting 4,000 empty directories into
Dropbox. Order: move and hash-verify every file, write `_FILE-MAP.csv`, confirm the source holds zero files,
then `os.rename` the skeleton. Recipe and its pitfalls: `references/shell-tree-retirement.md`.

## Is anything here the only copy?

A mixed shell tree — a folder called Backup holding a few real files inside thousands of empty
directories — is not decided by reading it. The decision is whether those files exist anywhere else.
Prove it with a name+size index, and state which roots the index actually finished.

1. Split the files by rule before proposing anything: byte-identical duplicates (sha256), git plumbing
   (`*.sample`, `HEAD`, `config`, `description`, `index`, `logs/`), installers (`*.exe`, `*.msi`) and
   sample configs (`*.env.example`) on one side; documents, notes, ledgers and specs on the other.
   Report the count and the bytes of each side — that pair of numbers is the whole recommendation.
2. Index the candidate homes in ONE pass, never one walk per filename:
   `find "1. All Important Docs" "0. AP Persistent AI Brain" MITRA -type f -printf '%s\t%f\t%p\n' > scratch/shelf-index.tsv`
   (53,753 files, about 3 minutes), then match on `(basename, size)` in Python. Extend to all of
   Dropbox and Documents only when the curated homes come back empty: that pass took ~20 minutes,
   is dominated by `Documents/<...>/vendor/repos`, and finishes Dropbox first — run it with
   `background=true` and report per-root counts rather than blocking the answer on it.
3. Filter false positives before reporting. Git plumbing and boilerplate files are byte-identical to
   vendored repos in other trees (`third_party/*/.git/hooks/*.sample` matched 17 of 24 junk files),
   so a "copy already exists" claim built on those names is wrong. Exclude git-plumbing names from
   the match set rather than explaining them away afterwards.
4. Hash only the pairs that change the decision — a match that turns "unique, must be filed" into
   "duplicate, may be dropped". Name+size is a proxy; the sha256 is the proof.
5. State coverage inside the answer: which roots were scanned, how many files each, and which were
   partial or out of scope. "No copy anywhere" without that sentence is a claim the user can test.
6. Then propose the batch by number: file the unique files with their relative paths, junk to the
   to-delete shelf, collapse the empty directories, write the `-DIRS.txt` sidecar, remove the shell.

## Scripts

- `references/estate-dedupe-index.md` — the index-and-match recipe with timings, filters and stopping a run.
- `references/shell-tree-retirement.md` — flatten-to-one-folder plus empty-skeleton retirement: naming
  collisions, the provenance map, rename-not-copy, and the five verification checks.
- `scripts/curate.py` — inventory-driven copy/move with domain rules and CSV log. Edit SKIP_DIRS,
  REPO_DIRS, BUCKET, DOMAIN_RULES and the `moves` list at the top; the logic is generic.
- `scripts/convert_robust.py` — any2md one-file-per-subprocess converter with retries and a state file.
- `scripts/extract_verified.py` — extract one or more zips into a destination, long-path safe, and verify
  every member by size + CRC32; exits 1 on any failure and prints a JSON report to quote in the reply.

## Rules learned the hard way

- any2md corrupts its heap and silently abandons the rest of a batch; isolate one file per call.
- Domain regexes need word boundaries: `uge` matches "huge", `mit` matches "submit".
- Windows path length bites in deep Dropbox trees and in export archives: neither let it raise nor truncate a
  name. Build a `\\?\` prefix inside a saved `.py` (a shell `-c` eats the backslashes) and use it for
  `open`, `makedirs`, `getsize` and `rmtree` alike. `ZipFile.extract()` and `shutil.unpack_archive()` are no
  help here — they build the target path themselves and die at >260 characters, so write members one by one
  with `z.open(member)` into the prefixed path.
- A transcript set often exists in five `CORRECTED`/`DECODED`/`FIXED`/`FINAL` variants. Hash-dedupe the
  identical ones so search does not return the same paragraph five times.
- Empty folders do not survive a `to_delete.py` run: the zip records files, so the directory skeleton is
  gone once the source is removed. Save the `-DIRS.txt` sidecar in the same batch before removing anything.
- Pass native `C:/...` paths to `to_delete.py` (and to any native python). MSYS paths are not translated for
  native executables, so `/c/MITRA/tools/...` reaches the interpreter as `C:\c\MITRA\tools\...` and fails.
- A batch name for `to_delete.py` is alphanumeric with `-` or `_` only; a date-prefixed slug such as
  `20261023-desktop-ani-ghostfolders` keeps the zip, the sidecar and the ledger row together.
- A shelf move is not the last event: a later sort or restore can put a byte-identical copy of the same folder
  back on the drive. When one resurfaces, hash it against the surviving copy before proposing anything — 5 of 5
  sha256 matches, never a name match — then re-shelve under a distinct batch name (`<name>-2`) so two zips over
  two copies stay separable in the log, and say that the estate copy count and any note describing it is stale.
- Empty directories inside a set you are about to count as copies: a mirror path can hold 0 files and still show
  as a directory in every listing. Count copies by files and hashes, so a provenance or coverage count does not
  claim one copy more than the estate holds.
- "Junk" is a measurement, not a folder name: a folder called Backup or To Sort may hold the only surviving
  real files in the layout, so count before it is proposed for the shelf and say plainly what stays.


Estate notes relocated from MEMORY.md on 2026-10-21 (verbatim, may be stale): references/estate-notes.md
