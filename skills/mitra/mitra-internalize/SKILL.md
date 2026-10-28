---
name: mitra-internalize
description: "Use when internalizing docs or building the memory graph."
version: 1.1.0
author: Mitra Hermes
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [memory, ingest, knowledge-graph, enterprise]
---

# Internalize

Internalize = turn a directory or file of old material into brain memory: chunks for retrieval, atomic
and individual memories for recall, graph nodes and edges for the mental map. The word is the trigger;
this skill is the procedure it maps to. Triggers: "internalize", "absorb this", "connect this to memory".

## Command

```bash
cd C:/Users/aniru/Documents/MitraHermes/hermes-fork/plugins/mitra

python internalize.py --list                       # known sources, last run, counts
python internalize.py --source meetings            # a registered source
python internalize.py --all                        # every registered source
python internalize.py "<path>" --corpus <name>     # an arbitrary path
python internalize.py "<path>" --corpus pwc-2026 --client "PwC"   # client work
```

Flags: `--dry-run` counts first, `--limit N` caps files, `--embed` adds vectors (slow, ~10 ms/row).

## What it writes

| Layer | Shard | Detail |
|---|---|---|
| chunks | `chunks/<corpus>.db` | ~1200-char passages, 150-char overlap, `class=semantic` |
| atomic | `core/memories.db` or `enterprise/<client>.db` | one-claim sentences with a date, number or named subject |
| individual | same | sentences of the form "X is/leads/owns/works for …" |
| entities | `graph/entities.db` | people, organisations, concepts that recur in a document |
| edges | `graph/relations.db` | `<entity> mentioned_in <client|corpus>`, with evidence |

Then it classifies any unclassified rows, runs graph hygiene, and regenerates `MANIFEST.md`.

## Rules

1. **Dry-run first on anything over ~50 MB.** The counters tell you whether the corpus is textual or
template noise before you write 50k rows.
2. **Idempotent by design.** Every row is keyed by `sha256(text)[:32]`; a rerun inserts nothing. Never
delete a shard to "start clean" — fix the row.
3. **Client work always takes `--client`.** Otherwise the claims land in `core/memories.db` and the
enterprise shard stays empty.
4. **Unembedded is the default for bulk.** FTS5 recall is good enough for archives; embed the small
high-value classes later.
5. **PDFs and decks are converted first.** Ingest reads text (`md txt rst csv json jsonl html`), not
binary. Convert with the `pdf`/`any2md` path, then internalize the markdown.
6. **Typed edges are not automatic.** `mentioned_in` is what a regex can honestly claim. `delivered`,
`approved`, `escalated_to` are asserted by the agent after reading evidence, via `memory_graph {"action":"relate"}`.
7. **Absorb does not move files.** Learning writes memory only. A bulk relocation still needs explicit approval. If the request also names a folder to move and the destination is cut off, ask once; the default for anything retired is the shelf via `C:/MITRA/tools/to_delete.py --reason <why> --batch <name> <path>` (zips, sha256-verifies, logs, then removes the source; `--dry` previews).
8. **A mention card is not knowledge.** `knowledge.py build` writes a count, a clipped quote, a filename, and co-mention links. Do not present that output as understanding, and do not pad extraction-noise entities into traits. A knowledge page states the occurrence, the situation that produced it, and what that shows about the person or parameter, including when it does not hold. The standard is in skill `internalize-cognitive-protocol` ("Knowledge pages are not mention cards"). Set `sustaining: true` in frontmatter; `build()` skips those files so a later run cannot put the card back.

## Already ingested, not reachable

Do this before re-walking a folder that was internalized before. Claims in the live brain do not mean the passage shard is registered.

1. Count live claims by `ref` prefix, and list `index.db` shards. If `chunks/<corpus>.db` is missing live but present in an archive, copy it with `sqlite3.Connection.backup()` so the WAL is included. Do not copy `-wal`/`-shm` beside the new file.
2. Register the relative path in `index.db` `shards` (`ON CONFLICT(path) DO UPDATE`). Search reads the registry; an unregistered file is invisible.
3. On that copy only, delete rows whose `ref` is a credential or token spreadsheet, then `INSERT INTO chunks_fts(chunks_fts) VALUES('rebuild')`. Do not print the text. Leave the source file until a shelf move is approved. A converted sibling under `_converted-md` is a second copy of the same secret — name it, do not delete it unasked.
4. A filename absent from `ref` is not a gap. Hash the first normalized chunk (`sha256` of collapsed whitespace, 32 hex chars) against the live shard. Ingest only files whose hash is absent. Zero inserts after a real run means the text was already stored under another name.
5. Pass the live root into `MitraSQLProvider(root=...)` or set `MITRA_BRAIN_ROOT` before any write. The default picker treats any directory with `core/*.db` as a brain, so an archived tree still wins when the env var is unset.
6. `graph/entities.db` and `graph/relations.db` are estate-wide, not per corpus. Restoring them restores every corpus in that snapshot. Do not overwrite a live graph that already has later edges; say so when the copy is the only graph.
7. A hand driver calling `provider.add` must pass `embed=False` for bulk. The default is True.
8. Prove recall with `memory_search` and `corpus=<slug>`. A direct SQL count is not enough: short atomic rows outrank a new passage unless the corpus is pinned.

## Exposing what was internalized

Three surfaces, all live once the shards exist:

- **prefetch** — 200 ranked memories injected at the start of every turn, no call needed.
- **memory_search** — `{query, k, class}` for targeted lookup, ranked by FTS5 + vector cosine.
- **memory_graph** — `find` / `neighbors` / `relate` for the mental map.

## When to Use

- "Internalize X", "absorb these docs", "connect this folder to memory", "log all the client work".
- A corpus, archive or meeting folder must become recallable instead of sitting as files.
- Before a bulk load, to project counts; after one, to prove what landed.

## Pitfalls

0. **`internalize.py` takes one path per run.** For a corpus assembled from several roots (`BOT_LEDGER` plus
   `40 MITRA` plus the mitra-* dirs), call `ingest.run_ingest([p1, p2, ...], corpus)` from a small driver and
   repeat the post-steps (`classify_existing.run()`, `cleanup_graph.run()`, `build_shards.write_manifest`).
   One corpus per *semantic group* beats one corpus for a whole tree: retrieval ranks inside a shard.

0a. **When `internalize.py` dies with FileNotFoundError on `sources.json`,** its registry path comes from `shards.DEFAULT_ROOT`, which ignores `MITRA_BRAIN_ROOT` and falls back to a missing `~/.mitra/brain`. Skip the CLI: `export MITRA_BRAIN_ROOT=C:/MITRA/brain` and run a driver from `plugins/mitra`: `ingest.run_ingest([path], corpus, dry_run=True)`, then the real run, then `classify_existing.run('C:/MITRA/brain', quiet=True)` and `cleanup_graph.run('C:/MITRA/brain')` (the provider reads the env var; the registry does not). A parent folder holding numbered sub-shelves is one path and one corpus.

0c. **A running session's `memory_search` may not see a shard created after the session started** (its shard list is cached), so an empty corpus-pinned result is not proof of failure. Prove the landing out-of-process: the `index.db` `shards` row, `COUNT(*)` on `chunks/<corpus>.db`, a `chunks_fts MATCH` on a word the notes certainly contain (a zero for one specific term proves nothing), and `COUNT(*) ... ref LIKE` on `core/memories.db`. Report the live-search gap and ask for a fresh-session recheck.

0b. **A corpus's claim count cannot be read off `core/memories.db`.** That shard is shared, so
   `COUNT(*)` returns the estate total for every corpus. Attribute claims by `ref` prefix:
   `SELECT COUNT(*) FROM memories WHERE ref LIKE '<source path>%'`. Only client-routed corpora have their own shard.

1. **Idempotency hides progress.** A rerun legitimately reports `chunks=0 atomic=0`, because every row
   is keyed by `sha256(text)[:32]` and already exists. Judge a source by the shard totals in
   `--list` (`stored.chunks` / `stored.memories`), never by the last run's insert counters. A filename
   missing from `ref` is the same trap: hash the first chunk before treating it as new content.
2. **A dry-run over-counts.** It counts every candidate; the real run drops duplicates that recur
   across files. Ten to thirty percent fewer rows than projected is normal, not a bug.
3. **Pipeline steps must expose `run()`, not `main()`.** Calling another module's `main()` from inside
   a CLI re-parses `sys.argv` and dies with `unrecognized arguments: --source ...` after the ingest
   already half-ran. If a step only has `main()`, refactor it to `run(root=None)` and have `main()`
   call that — this is why `ingest`, `classify_existing` and `cleanup_graph` each carry a `run()`.
4. **Client work needs `--client`.** Without it the claims land in `core/memories.db` and
   `enterprise/<client>.db` stays empty; the subject is what routes the shard.
5. **Bulk loads seed graph noise.** Atomic claims need a date, a number or a named subject; a concept
   earns a node only when the document mentions it twice; pronouns and template phrases are
   deny-listed. Run `python cleanup_graph.py` after a large source and check the top-mentions list
   reads like entities, not like sentence fragments.

5b. **Binary documents need any2md, driven one file per subprocess.** any2md
   (`C:\Users\aniru\AppData\Local\Programs\any2md\bin\any2md.cmd convert <files> -o <out>`) produces
   slide-level Markdown from pptx/pdf/docx/xlsx — but it corrupts its heap on some PDFs
   (`rc=2147483651`, `0xC0000374`) and aborts the remaining files in the batch silently. Drive it with
   `subprocess.run` per file, two retries, `timeout=240`, and detect success by the output `.md` existing.
   Expect ~5-20 s per deck; large image-heavy decks take minutes. A filename containing `[` or `]`
   is treated as a glob and returns "Not found" even when Python can open the file: copy it to a plain
   name, convert that copy, and pass the original path as `ref`.

5c. **omp session HTML exports are not HTML as far as a text reader is concerned.** The transcript lives
   base64-encoded inside the largest `<script>` block; stripping tags yields one chunk of nothing. Decode
   that block (`base64.b64decode` -> JSON) and read `entries[].message` (role + content blocks of type
   text, thinking, tool-call, tool-result) into Markdown before ingesting.

5d. **Refresh `sources.json` after a direct `run_ingest` call.** A driver that skips `internalize()` leaves
   `stored` empty and `internalize.py --list` reports `c0/a0` for a corpus that is actually full. Recompute
   `stored.chunks` from `chunks/<corpus>.db` and `stored.memories` from the enterprise shard or the `ref` prefix.
6. **`prefetch` failing is silent.** After any provider change, confirm `prefetch()` returns non-empty
   text for an answerable query; an exception there is swallowed and recall just goes quiet.

Schema, recall blend and maintenance detail live in the `mitra-memory-store` skill (load it with
`skill_view(name='mitra-memory-store')`, then its `references/sqlite-brain-store.md`).

## Verify after a run

```bash
python internalize.py --list
python build_shards.py --manifest-only
sqlite3 "<brain>/index.db" "SELECT path, table_name, rows FROM shards ORDER BY path;"
```


Estate notes relocated from MEMORY.md on 2026-10-21 (verbatim, may be stale): references/estate-notes.md
