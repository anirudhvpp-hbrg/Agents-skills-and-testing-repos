---
name: corpus-ingest
description: "Use when a markdown corpus must be ingested into evidence, atoms and entities."
version: 1.1.0
author: Mitra Hermes
license: MIT
metadata:
  mitra:
    source: capability-registry
    kind: capability
    risk: R0
    capability: corpus.ingest
  hermes:
    tags: [memory, ingest, corpus, shards, embeddings, verification]
    related_skills: [mitra-memory-store, mitra-session-export, mitra-internalize]
---

# corpus.ingest

Turn a folder of text into rows the brain can answer from, and prove it afterwards. Risk R0 — safe to run
unattended, but every run ends with counts, not a claim.

## When to Use

- a new corpus, archive, transcript set or document tree should become searchable memory;
- a previous ingest is suspected of landing in the wrong shard, or produced rows nobody can find;
- deciding between the full pipeline and a chunk-only load.

Mechanics of the store itself (shards, schemas, recall ranking) live in `mitra-memory-store`; this skill is
the load.

## Two entry points, pick deliberately

| Path | Writes | Use when |
|---|---|---|
| `internalize.py "<path>" --corpus <name> [--client <c>]` | chunks + atomic/individual claims + graph, then classify, graph hygiene, MANIFEST, registry | a source that should become claims and entities, not just quotable text |
| `ingest.run_ingest([...], corpus, embed=)` | the same three layers, no bookkeeping | inside another script, or a dry run |
| `provider.add(chunk, "chunk", <corpus>, table="chunks", embed=True, memory_class="semantic", ref=<file>)` | chunks only, vectors on | prose you will retrieve by citation — transcripts, reports, specs |

**Prefer chunk-only for prose.** Atomic extraction multiplies rows with fragments, and atomic rows are
ranked below curated classes precisely because they are fragments. Chunk-only keeps the evidence quotable
and keeps the curated layer uncontested. Use the full pipeline when you actually want claims and entities.

## Procedure

1. **Decode first, ingest second.** Raw HTML exports, UI scrapes and PDF dumps ingest their chrome. Run the
   decoder for the format first (`mitra-session-export` ships `scripts/decode_omp_session.py` for
   `omp-session-*.html`), eyeball the first 40 lines of the result, then load the markdown.
2. **Check the embedder before promising semantic recall.** In a throwaway process, build the provider and
   assert `provider._query_vector("x")` is truthy. It reads `decide-embed` + `decide-tokenizer` from
   `%USERPROFILE%/Documents/MitraData/mitra/components` (or `MITRA_COMPONENTS`). If it returns `None`, the load is lexical-only —
   say so in the report instead of implying meaning-based retrieval exists.
3. **Name the corpus as the corpus.** In `provider.add(text, kind, <corpus>, ...)` the third positional
   argument *is* the shard slug. Passing a generic word there (`"corpus", "test", "docs"`) silently creates
   a new shard named after it; the rows are real, findable in that file, and invisible to every later query
   that expected the real corpus. Pass the corpus name, or `table=`-style keyword arguments throughout so the
   mistake cannot be made positionally.
4. **Commit in batches.** Encoding is roughly 4–5 ms per row on this class of machine (≈1,600 rows in ~7 s),
   so a few thousand rows is seconds and 70k is minutes. Commit every ~2,000 rows and print progress; a
   silent multi-minute script looks like a hang.
5. **Verify through the agent's entry point, not the shard.** Count rows and vector coverage, then run one
   distinctive phrase from the new material through `provider.handle_tool_call("memory_search", {...})`.
   If the shard's `chunks_fts` matches it and the tool does not return it, the defect is reachability or
   ranking (`mitra-memory-store`), not storage.
6. **Re-runs are free.** Every row is keyed by `sha256(text)[:32]`, so a second pass inserts nothing. If a
   re-run adds rows, the text changed — which is a different corpus version, not idempotency working.

## Pitfalls

- **Use an interpreter that can import the provider.** `tools\python-3.14.7*\python.exe` under `%USERPROFILE%\Documents\MitraData\MitraHermesAgent` cannot import `plugins.memory.mitrasql` — `plugins/memory/__init__.py` pulls `hermes_cli.config`, which needs `ruamel.yaml`, which that interpreter lacks. `C:\MITRA\venv314\Scripts\python.exe` has ruamel + numpy and loads the provider cleanly with `PYTHONPATH=C:/Users/anirudh/MitraHermes/hermes-fork`. Check `provider._query_vector("x")` before loading; it prints `ON (256d)` or nothing.
- **In this provider `table` names the shard, not `scope`.** `add(text, kind, scope, table="chunks", ...)` writes `chunks/<slug(scope or kind)>.db` — so pass `table="chunks"` and put the corpus slug in `scope`. The older positional-corpus wording above describes a different API generation; verify the signature before writing a loader.
- **A shard is created by the value you pass, so a wrong corpus name is a silent fork.** Clean up by
  unlinking `chunks/<wrong>.db` (plus `-wal`/`-shm`) *and* deleting its row from `index.db` `shards`, then
  re-adding under the right name — leave one, and you get duplicate content that splits recall between two
  files with nothing on disk saying which is canonical.
- **`index.db` registers a shard by path; search reads the registry**, so a hand-created `.db` file is
  invisible. Load through the provider, which registers on write.
- **Do not re-ingest to fix recall.** If claims are already in the live brain and the chunk file exists only in an archive, backup that file into the live `chunks/` dir and register it in `index.db`. The steps are in `mitra-internalize` ("Already ingested, not reachable"). Re-walking the source tree does not fix a missing registry row.
- **A bulk load stamps every row with the write time, not the activity time.** Any "what happened per day"
  reading from these rows is the import day. Recover real dates from `source_id`, `ref` paths or file mtimes.
- **Never move an inbox that a capture bot writes into.** Recorders and sync bots keep writing to the path they
  were configured with, so a moved tree comes back as an empty duplicate and the two diverge with no record of
  which is canonical. Intake by content hash into the canonical store and leave the inbox in place as a drop
  point; the hash is what makes re-runs free. Measured on one pair of legacy trees, intake collapsed 4,282 files
  to 3,532 unique — 750 were byte-identical copies of the same note living in three folders. Volume in a synced
  tree is not content; count unique hashes, not files.
- **Report what did not load.** Skipped files, missing paths, rows dropped as too short (under 4 characters)
  and duplicate hashes all belong in the count line; a tidy "1,628 chunks" hides which inputs silently did
  not make it.
