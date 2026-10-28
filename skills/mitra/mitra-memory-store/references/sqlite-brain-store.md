# The sharded SQLite brain store

Memory is a set of small SQLite files, not one database. Each shard syncs independently in Dropbox,
a query opens only the shards it can match, and a write touches one file instead of rewriting a
monolith. Root: `<brain>/Memory SQLite+Vec DB`, resolved as constructor arg → `MITRA_BRAIN_ROOT` →
`MITRA_LANCE_ROOT` → `DEFAULT_ROOT` in `plugins/mitra/shards.py`.

## Layout

| Shard | Table | Routing rule (`ShardStore.shard_for`) |
|---|---|---|
| `index.db` | `shards`, `meta` | registry: path, table_name, rows, updated |
| `core/memories.db` | `memories` | durable facts, preferences, constraints |
| `core/decisions.db` | `decisions` | decisions with reasoning |
| `core/skills.db` | `skills` | learned procedures |
| `enterprise/<client>.db` | `enterprise` | by `subject` (client/engagement); class forced to `enterprise` |
| `sessions/<YYYY>.db` | `sessions` | by `ts` year |
| `chunks/<corpus>.db` | `chunks` | by `scope`/`kind` slug |
| `graph/entities.db` | `entities` | knowledge-graph nodes |
| `graph/relations.db` | `relations` | edges, unique on (src, rel, dst, memory_hash) |

Adding a split rule means editing `shard_for`, never hand-creating files. `shards(table)` reads the
registry and falls back to the default path, so an unregistered shard is invisible to search.

## Row envelope (every content table)

```sql
CREATE TABLE {t} (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  device TEXT, source TEXT, source_id TEXT,
  hash TEXT UNIQUE,          -- sha256(text)[:32]: the idempotency key
  ts REAL, scope TEXT, kind TEXT, text TEXT,
  vector BLOB,               -- float32, 256 dims, NULL when the embedder was absent
  memory_class TEXT,         -- episodic|atomic|individual|enterprise|semantic|procedural|reflective|decision
  subject TEXT, confidence REAL, source_tier TEXT, ref TEXT, salience REAL
);
CREATE VIRTUAL TABLE {t}_fts USING fts5(text, content='{t}', content_rowid='id');
```

`content_rowid` must name the INTEGER PRIMARY KEY (`id`) and the fts `rowid` must equal it.

## Schema upgrades — order matters

`CREATE TABLE IF NOT EXISTS` never adds columns to an existing shard, so a shard written before the
typed-memory columns existed fails at `CREATE INDEX ... ON {t}(memory_class)` with
`no such column: memory_class`. Sequence inside `table_conn`:

1. `CREATE TABLE IF NOT EXISTS {t}` and the FTS table
2. `ALTER TABLE {t} ADD COLUMN ...` for each missing column (`PRAGMA table_info` first)
3. `CREATE INDEX IF NOT EXISTS` — only now, in a try/except so one bad index cannot block the shard

## FTS5 is not self-maintaining

External-content FTS needs an explicit mirror row after every insert:

```python
cur = conn.execute("INSERT INTO memories (...) VALUES (...)", (...))
conn.execute("INSERT INTO memories_fts (rowid, text) VALUES (?, ?)", (cur.lastrowid, text))
```

After a direct `DELETE`/`UPDATE` on the content table the index keeps stale rowids; repair with
`INSERT INTO {t}_fts({t}_fts) VALUES('rebuild')`.

## Recall across shards

`ShardStore.fts` runs the MATCH in every shard of the table and unions by BM25. `_search` re-scores
candidates as `0.7 * cosine + 0.3 * max(lexical_rank, token_overlap)`, then multiplies by a class
prior and a subject boost. `k` defaults to 8 for `memory_search`, 200 for `prefetch`.

Four defects each look identical from the outside — "the store is empty" / "my memory doesn't know
that" — and each is a small fix. Check all four before re-ingesting anything:

1. **Which tables the tool searches.** `handle_tool_call("memory_search")` must call `search_all()`.
   `search()` defaults to `table="memories"`, so the tool quietly searched one shard while tens of
   thousands of chunks, session turns, decisions and enterprise rows stayed unreachable — `prefetch`
   has the same shape, its `PREFETCH_TABLES` being `("memories", "decisions")`. A store can be fully
   ingested and still answer nothing about the corpus because of this default. When a newly ingested
   corpus never surfaces, check the handler's table list first.
2. **Whether the semantic half runs at all.** Gating the vector scan on `len(rows) < limit` means the
   scan never executes once any shard returns a busy lexical match, so a well-formed memory that does
   not rank in its shard's top-N is invisible no matter how close it is in meaning. Scan unconditionally
   when a query vector exists, bounded per shard by `SCAN_LIMIT` — this is a newest-first linear scan,
   not an ANN index, so the window is a cost dial, not a correctness switch.
3. **Whether the class is ranked.** With no prior, raw `atomic` fragments win every query: they are
   numerous, short and term-dense, while a deliberately written memory is a single long row. Multiply
   the score by a class weight (`individual` 1.25, `decision`/`procedural` 1.20, `enterprise` 1.15,
   `reflective` 1.10, `semantic`/`episodic` 1.00, `atomic` 0.60) and boost when `subject` appears in
   the query. Keep the margins small: they should break ties, not hide a strong hit.
4. **Whether BM25 survives the no-vector branch.** Scoring that branch on raw token overlap alone makes
   a 1,200-char evidence chunk lose to a 30-char table row that matched one word. Blend
   `0.6 * lex + 0.4 * overlap`; the rank was already computed — do not throw it away.

Rules that keep the candidate set sane:

1. Strip stopwords before building the MATCH string; a bare `"what" OR "do" OR "i"` matches nearly
   every row and then earns a full lexical mark, burying the semantically correct answer.
2. Cap lexical weight at 0.3.
3. Drop candidates with cosine < ~0.12 unless they are the top lexical hit (`lex >= 0.85`), so
   `prefetch(k=200)` fills with real matches rather than noise.
4. With no embedder at all, fall back to token-overlap over a recent-row scan instead of returning
   everything.

**Measure before and after, on a fixed query set.** Write down the target row and its rank for ~6
queries, change one thing, re-run. Tuning to the queries you just looked at inflates the number and
teaches nothing. Report hit@1 and hit@5, and name the ceiling rather than claiming recall is solved:
with a 256-d static embedder and no ANN index, long dense corpus chunks still win some contests.

**Editing a memory's text leaves its vector stale.** `UPDATE ... SET text = ?` keeps the old blob, so
recall keeps matching the wording you replaced while the user reads the new text. Always write text and
`vec_to_blob(provider._embed(text))` in the same statement.

## Graph accounting

`GraphStore.relate` bumps `mentions` on the subject only. Counting the object as "mentioned" made a
corpus node the busiest entity in the graph. `cleanup_graph.py` recomputes `mentions` from real edges
and deletes deny-listed nodes (pronouns, sentence starters, template phrases).

## Migrating in

- `migrate_to_brain.py` — LanceDB → monolithic SQLite, vectors copied as float32 blobs (`embed=False`
  then `UPDATE ... SET vector = ? WHERE hash = ?`), idempotent on hash.
- `build_shards.py --source <monolith.db>` — distributes a monolith across shards, same idempotency.
- Inserted < source rows is expected: duplicate texts and sub-4-character rows are dropped by design.
- Read LanceDB names via `getattr(db.list_tables(), "tables", None) or resp`; iterating the response
  object yields attribute names, so `open_table('tables')` fails.

## Dropping a superseded store (Windows)

- A live SQLite file held open by the gateway cannot be moved: `Device or resource busy`. Snapshot it
  with `sqlite3.connect(dst)` + `src.backup(dst)`, then delete the original after the owning process restarts.
- GNU tar reads `C:` in an absolute output path as a remote host (`Cannot connect to C: resolve failed`).
  Use `tar --force-local -czf "C:/..."`; a 500 MB / 10k-file fragment tree compresses to ~150 MB.

## Verifying the live process, not the file

1. Import by path in a throwaway subprocess, call `is_available()`, print the resolved root.
2. `memory_add` through the running agent, then recount that shard on disk — proves the loaded
   provider, not just the source tree.
3. `$HERMES_HOME/gateway.pid` `start_time` must postdate the edit for the gateway to hold the new code.
4. `prefetch` must return non-empty text for a query the store can answer; an empty string after a
   provider change usually means a swallowed exception, not an empty store.
