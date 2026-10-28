# Markdown as source of truth, SQLite as a derived cache

When memory has to be readable, diffable, and safe to sync across devices, invert the store: plain
text holds the rows, SQLite is rebuilt from it locally. This is the shape to reach for when the user
rejects "keep the database off the synced folder" because they need the same memory everywhere.

## Why it is lossless

The embedder (`plugins/mitra/embed.py`, potion-base-8M, 29,528 × 256 static table) is deterministic:
`Embedder.encode(text)` reproduces the stored vector exactly. Verified against existing rows,
`maxdiff = 0.0`. So a text-only representation loses nothing — vectors are a function of text, not
independent data. Confirm this before relying on it in any new store, with one comparison over a
dozen rows rather than a claim from the source.

## Layout and partitioning

```
<brain>/sessions/md/
  memories-p0000.md ... memories-p0046.md    one part per 1,500 row ids
  decisions-p0000.md
  turns-p0000.md
  MANIFEST.md                                counts, bytes, sha256 per file
```

**Partition by row id, never by date.** All rows of a bulk ingest carry the same `ts`, so date
sharding collapses tens of thousands of rows into one file — measured at 22 MB — which then
re-uploads whole on every new write. That recreates the exact churn the store was moved to avoid.
Row-id buckets give a stable home per row (a fact never migrates) and confine each write to one
part of ~640 KB.

## Entry format

```markdown
## 1

- ts: 2026-10-18T23:37:38Z
- row_id: 2
- device: ANI
- hash: a45956a6dc9b238cf7f7f23b889719f3
- scope: user
- kind: fact
- memory_class: semantic

```text
A helper script ./login-providers.sh manages OAuth logins for ...
```
```

Free text inside a fence, so the prose can contain markdown of its own. Compute the fence from the
longest backtick run in the text (`max(3, run + 1)`) or a text containing ``` will truncate the body.

## Tool

`C:\MITRA\tools\brain_md.py` — `mirror` (SQLite → Markdown), `verify` (hash-compare both ways),
`rebuild --out-root <fresh>` (Markdown → SQLite). `mirror.cmd` wraps it for a scheduled task;
`cutover.ps1` performs the one-shot swap out of the synced folder.

## Pitfalls that cost real time

The parser and the writer must agree on details that are easy to get wrong in opposite directions:

- **Strip the fence language tag when capturing the fence.** The writer emits ```text to open; if the
  parser stores the whole stripped line as the closing token it never matches ``` and silently
  swallows every following entry as body. Capture `^(`{3,})` only.
- **Skip a blank line between the heading and the metadata bullets.** Rendering `## id`, blank,
  then bullets means a parser that reads bullets immediately after the heading sees none, and files
  parse to empty dicts while the row count still looks plausible.
- **Flush an unclosed body at EOF** instead of dropping it, so a truncated file loses one entry, not
  the tail of the file.
- **Exclude `id` from the insert column list.** It is `INTEGER PRIMARY KEY AUTOINCREMENT`; passing it
  raises `Incorrect number of bindings supplied` against the 16-column schema.
- **Parse `ts` back from ISO-8601 to epoch.** Writing it human-readable and reading it as a float
  raises `could not convert string to float`.
- **No per-run timestamp inside a part file.** A `generated:` line in the frontmatter makes every
  file differ on every run, so the mirror rewrites all of them and the sync cost returns. Keep run
  metadata in `MANIFEST.md` only; then a second consecutive run reports `written 0`.

## Rebuild safety

- **Never rebuild into the live root.** The harness holds open connections on the shards; build into
  a fresh directory, verify counts and search quality, then swap with the gateway stopped. Refuse an
  in-place rebuild in code rather than relying on discipline.
- **Verify three ways before declaring success**: row count per table, `vector is not null` coverage,
  and a live search whose top hits are visibly relevant. Row counts alone pass on a store with the
  wrong vectors.
- **FTS must be rebuilt explicitly** after bulk insert — `INSERT INTO {t}_fts({t}_fts) VALUES('rebuild')`.

## Measured on a real store

69,562 memories + 23 decisions + 252 turns → 50 markdown files, 31 MB, versus 319 MB of SQLite.
Full rebuild in 28 s with all 69,562 vectors regenerated. Incremental mirror run: 1 file written,
48 unchanged. Those ratios are the argument to give the user — text is roughly a tenth the bytes
and a fifth of the entries to sync.

## The defect this surfaces

Mirroring reads every row, so it exposes coverage gaps that recall silently hides: on the store this
was built for, **13 of 69,562 rows had a vector** — semantic search had been lexical-only for the
entire history. Run `select count(*), count(vector) from memories` as part of any mirror, and treat a
rebuild as the remediation: it re-embeds everything, which is a strict improvement, not a port.
