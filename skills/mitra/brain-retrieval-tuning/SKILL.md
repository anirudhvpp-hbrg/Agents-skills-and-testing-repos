---
name: brain-retrieval-tuning
description: "Use when recall is weak. Tune brain retrieval."
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  mitra:
    source: second-brain-course
    kind: capability
    risk: R1
  hermes:
    tags: [retrieval, rag, memory, evaluation, chunking]
    related_skills: [memory-retrieve, corpus-ingest, mitra-memory-store]
---

# Brain retrieval tuning

## When to Use

- a memory or corpus query returns the wrong thing, or nothing useful
- adding a corpus and wondering why it is not found
- asked to improve brain quality, depth or context
- before claiming recall improved: this skill contains the measurement, not just the change

## The levers, in order of measured value

| Lever | What it is | Status in the brain |
|---|---|---|
| 1. Fusion by rank (RRF) | rank candidates by BM25 and by cosine separately, fuse with `1/(60+rank)`, then apply the class prior — no weights to retune | **done** — `MITRA_FUSION=rrf` default, `blend` kept for A/B |
| 2. Contextual chunk enrichment | prepend a document header (date, title, client, speakers, attribution, source) to every chunk so a mid-document chunk inherits its document's identity | **done** — corpus `meetings-ctx` |
| 3. Evaluation loop | a fixed, deterministic query set with known targets, scored hit@1 / hit@5 / MRR | **done** — `eval_retrieval.py` pattern |
| 4. Class prior | curated classes outrank raw atomic fragments | **done** — class weight in `_search` |
| 5. Character-budgeted recall | recall sized by prompt chars, not by a count cap | **done** — `MITRA_RECALL_CHARS` |
| 6. Parent-document return | once a chunk matches, return its parent section, not the 1200-char slice | **not done** — biggest remaining depth win |
| 7. Quality gate before indexing | score chunks and drop boilerplate/table debris before they enter the index | **partial** — noise filters exist, no scored gate |

Knowledge pages (one page per entity, wiki over chunks) are the companion capability: see
`references/knowledge-pages.md` for the generator, the quality gates and its measured failure modes.

## "How many memories can it reach at once?" — answer from the budgets

Four bounds, all constants at the top of `plugins/mitra/memory.py` and all env-overridable:

| Bound | Constant | Live value | What it limits |
|---|---|---|---|
| Candidate pool per query | `RECALL_CANDIDATES` / `MITRA_RECALL_CANDIDATES` | read the constant (has moved 2,000 → 4,000 → 8,000) | rows pulled from FTS + vector scan before ranking; deliberately far above what is readable |
| Injected recall block | `RECALL_CHARS` / `MITRA_RECALL_CHARS` | 24,000 chars | the `Relevant memory (mitrasql):` block added to the prompt |
| Per-memory trim | `RECALL_ITEM_CHARS` / `MITRA_RECALL_ITEM_CHARS` | 400 chars | stops one long note from consuming the block |
| Semantic scan window | `SCAN_LIMIT` | 20,000 rows per shard (fallback only) | newest-N Python scan, used only when the Rust extension `mitra_rs` is not importable; with it, `ShardStore.vec_topk` scores every vector in every shard |

The ceiling is arithmetic, not a setting: `(RECALL_CHARS - len(header)) // (RECALL_ITEM_CHARS + 3)` ≈ 59 full-length memories per injection, more when the hits are short. `memory_search` is a separate path — `k` defaults to 8 with no hard cap, bounded only by the candidate pool and `SCAN_LIMIT`, and `search_all` reads six tables (`memories, decisions, skills, sessions, chunks, enterprise`) while automatic prefetch reads only `memories` + `decisions` (`PREFETCH_TABLES`).

Rules:
- Answer in three numbers, always labelled: per injection, per tool call, per query. They are different limits and the user's question usually means one of them.
- Never answer a capacity question with a store row count. Row totals are inventory; reach is the budgets. Quote the constants, do the division, and say which constant you would move to change the answer.
- The flat `MEMORY.md` block is the only all-in-context store: cap is `memory.memory_char_limit` (24,000) plus `memory.user_char_limit` (8,000) in `config.yaml`, injected whole with no retrieval at all. Say so when the user contrasts the vector store with a "lite" mode.
- There is no separate "lite" memory tier in this build — `memory.provider` is `mitrasql` and the plugin tree has no lite profile. If the user says "lite", it is either the flat MEMORY.md block or a small model's context window; ask which, and for a context window convert its `num_ctx` to chars rather than inventing a memory count.

## The measured result to beat

60 topical queries and 54 verbatim queries over the meeting archive, 5 results each:

| Corpus | topical hit@1 | topical hit@5 | topical MRR | verbatim hit@1 | verbatim hit@5 |
|---|---|---|---|---|---|
| `meetings` (raw chunks) | 0.40 | 0.58 | 0.46 | 0.37 | 0.61 |
| `meetings-ctx` (enriched) | **0.53** | **0.83** | **0.65** | 0.37 | 0.61 |

Verbatim lookup being unchanged is the control: the phrase is literally in both shards, so enrichment should not and does not move it. Any change that moves verbatim *down* has broken exact recall.

## How to run the eval

1. Sample ~60 chunks with `ref` from the corpus shard, **deterministically**: `order by (id*2654435761)%1000003 limit 60`. `order by random()` draws a different set each run, so two fusion modes or two index builds are then measured on different corpora and the comparison is worthless.
2. Build two query families: **topical** (words from the meeting title — how Anirudh actually asks) and **verbatim** (eight consecutive words from mid-document — the control).
3. Score with `provider.search_all(q, k=5, corpus=<shard>)`, matching `ref` basenames.
4. Report hit@1, hit@5, MRR per family per corpus. Never report a single blended number.
5. Change one lever at a time and re-run the identical set; a mode switch belongs in an env var (`MITRA_FUSION`) so the old path stays measurable.

### The fusion result to beat (same deterministic set, 60 topical / 57 verbatim)

| Corpus | mode | topical @1 | topical @5 | topical MRR | verbatim @1 | verbatim @5 |
|---|---|---|---|---|---|---|
| `meetings` | blend | 0.35 | 0.60 | 0.44 | 0.42 | 0.75 |
| `meetings` | **rrf** | **0.45** | **0.73** | **0.55** | 0.42 | 0.70 |
| `meetings-ctx` | blend | 0.50 | 0.75 | 0.60 | 0.28 | 0.63 |
| `meetings-ctx` | **rrf** | **0.55** | **0.77** | **0.64** | **0.37** | **0.67** |

Rank fusion wins on topical retrieval on both corpora and on contextual verbatim; the one regression is raw-corpus verbatim hit@5, which is the exact-recall control doing its job. Keep the losing mode behind a flag rather than deleting it.

## Enrichment recipe (what made the difference)

```python
header = "[Meeting {date} · {title} · client {client} · {n} speakers, attribution {att} · {source}]"
payload = header + "\n" + chunk
```

Rules that matter:
- Build the header from front matter that already exists; do not call a model per chunk unless it is free.
  The 128-char LLM summaries in the course are better, but a deterministic header captures title, date,
  client and participants — the terms a person actually searches with.
- Chunk with ~12.5% overlap so a sentence split across a boundary is retrievable from either side.
- Write to a **new corpus shard**. Never re-ingest over the old one: you lose the control and cannot A/B.
- Attribution status belongs in the header. A chunk from an `unresolved` transcript must never be quoted by
  name, and the header makes that impossible to forget.

## When recall is SLOW (not wrong)

Profile before optimising; the slow phase is rarely the one you suspect.

1. Wrap `_query_vector`, `ShardStore.fts`, `ShardStore.vec_topk`, `ShardStore.scan`, `_overlap`, `_superseded_ids` with a timing decorator and run 3-4 real queries twice each in ONE process. The first pass is cold (disk + one-time loads), the second is steady state. Report both; never compare a cold path against a warm one.
2. Then time each shard alone. One or two large chunk shards usually own the cost, and a shard can be large with zero vectors (`sum(vector is not null)` = 0) and still be read in full by any `WHERE vector IS NOT NULL` scan.
3. Decide Rust vs SQL vs nothing from that table. Most wins here were query-shape fixes, not language.

Known fixes, already applied (keep them when editing):
- **FTS: rank inside the FTS table, then join.** `JOIN m ... MATCH ? ORDER BY bm25 LIMIT n` loads every matching row (text + 1 KB vector blob) before sorting; `SELECT ... FROM (SELECT rowid, bm25(t_fts) s FROM t_fts WHERE t_fts MATCH ? ORDER BY s LIMIT n) f JOIN t m ON m.id=f.rowid ORDER BY f.s` returns identical ids ~150x faster. With a scope/class filter the old form is kept, because filtering after the inner LIMIT drops rows.
- **Vectors: cache in process, top up by `id > last_seen`.** `mitra_rs` holds unit-normalised vectors per shard (~1 KB each) and reads only new rows, so a cached full-corpus scan is 60-200 ms; the cold load (~20-30 s) is started by a background thread in `initialize()`. Prove correctness with `rust/check_recall.py` (top-10 must equal a numpy brute force, cached call must equal first call).
- A result-set change when you switch candidate generation is expected (full corpus reaches old rows the newest-N window never saw); report the overlap with the old path, do not hide it.

## Pitfalls

- Re-embedding is cheap (~5 ms/chunk) but re-chunking is not free of meaning: a smaller chunk size doubles the
  row count (703 documents went from 7,292 to 14,745 chunks). Check the size before assuming a regression.
- `search_all` without a corpus filter searches every shard, so a duplicated corpus returns duplicates. Scope the
  query when comparing.
- A count cap on recall (there was one: 200) silently favours whatever the writers happened to produce. Budget
  characters instead.
- Do not tune against the eval set you are reporting on. Hold out; the course's `evaluate.py` pattern exists for
  this reason.
- **Never add a column to one shard and reference it in the shared query.** `_search` runs one SELECT across every
  corpus shard; a `coalesce(m.status,'active')` for a column that only `core/memories.db` has raises
  `no such column` in every other shard, the per-shard `except: continue` swallows it, and recall returns zero
  rows with no error anywhere. Keep shared SQL to columns every shard shares; read shard-specific state per shard
  in Python and cache it.
- A silent zero is the signature of that bug: if a change makes *every* query on *every* corpus return nothing,
  suspect the shared SQL or an over-broad filter before suspecting the ranking.
- A full shard census (walk every `.db`, count every table) takes over a minute on a 20-shard brain because the corpus chunk shards dominate. Run it in the background, or restrict to `core/*.db` when the question is about memory — and never present the total as what recall can reach.
- Ranking changes alter nothing if candidate generation is broken. Print the raw FTS row count
  (`prov._store.fts(...)`) before debugging scores — the failure is usually upstream of scoring.
