# Knowledge pages — wiki over chunks

Companion capability to retrieval tuning, for when the question is not "can recall find it" but "does understanding
accumulate". Generator: `plugins/mitra/knowledge.py` in the fork (`build` / `reflect` / `all`).

## Why pages at all

RAG does its work at query time, every time, from scratch; a wiki does it once at ingest and reuses it. That buys
the tenth document improving a page instead of becoming another chunk, contradictions written on the page instead
of hiding in unretrieved fragments, and answers carrying a source a reader can open. It costs model time up front.

## The pipeline that worked

1. **Select entities** from the graph by `mentions >= 5`. Below that, a page is a fragment with a title.
2. **Gate the names.** The graph is regex extraction, so it carries phrases as entities. Reject a name that starts
   with a stopword (`and`, `the`, `what`, `key`, `how`, `when`, `this`, `that`, `all`), contains a document word
   (`identified`, `actions`, `summary`, `notes`, `details`, `table`, `figure`, `appendix`), looks like a path
   (contains `\` or `/` or `C:`), starts lowercase, or is all digits. Without this gate the first run produced
   pages for "And Anirudh", "What Ani" and "Key Actions Identified" — an index a reader learns to distrust.
3. **Evidence must be a quoted sentence, not a reference.** The graph's `mentioned_in` edges carry the file path,
   which is not evidence. Query the chunk FTS for the entity name and take a ~150-char window around the match,
   trimmed to sentence edges. Fall back to relation evidence only when FTS finds nothing.
4. **Relations come from co-mention, not from declared edges.** The graph had 17k `mentioned_in` edges and almost
   no entity-to-entity structure. Two entities named in the same memory row are related; counting shared rows
   over ≥3 memories produced 18,475 real edges in one pass. Add them as `co_mentioned` with a weight, in a
   separate table — never rewrite the extracted edges.
5. **Index as a map of content.** Group by type, sort by mentions, link every page. The index is generated; if it
   disagrees with the data, regenerate.
6. **Preserve hand-written notes.** Split the page at `## Notes` and carry that section through regeneration, or
   every rebuild silently destroys the only human contribution on the page.
7. **Append a reflection record per run** — pages written, edges added, conflicts, dormant count — so "did this
   compound" has a number instead of a feeling.

## Quality failures measured on the first build

| Failure | Symptom | Fix |
|---|---|---|
| Junk entities | 567 pages including "And Anirudh", "What Ani", "Education Private Limited" | name gate (step 2 above) |
| Evidence = file paths | every bullet a `C:\...\file.txt` | FTS sentence windows (step 3) |
| False contradictions | 150 "conflicts", all near-duplicate rule restatements | require a subject, and require the two texts to carry *different numbers* on an otherwise shared claim; label them candidates |
| Slow build | per-entity SQL join did not finish in 7 minutes on 17k relations | load relations once, build evidence + co-mention maps in memory → 561 pages in 13.7 s |

## Conflict detection: numbers, not polarity

A polarity test (`" not "` in one text and not the other) flags restatements, not disagreements — it produced 150
false positives on the first run. Two figures that disagree on a claim that is otherwise the same claim is the
discriminating signal. Report candidates, never "conflicts": a heuristic cannot know which number is current.

## Dormancy

Mark an entity dormant when its `last_ts` is older than ~90 days and say so in the page front matter. On a freshly
ingested corpus every entity is active, so a dormancy count of zero means "no time has passed", not "nothing is
stale" — say which.

## Honest limits to state when reporting

- Pages exist only above the mention threshold; everything else is still just a graph row.
- Co-mention is correlation. Two people in the same meeting are related by that meeting, not necessarily by
  anything else.
- The generator writes what the evidence says, not a summary of the topic. A page with thin evidence should look
  thin, not confident.
