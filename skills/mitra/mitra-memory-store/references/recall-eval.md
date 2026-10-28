# Measuring a recall fix, instead of claiming one

Ranking changes are the easiest thing in this store to get wrong and the easiest to over-claim. A fix feels
right, the queried example comes back, and three other queries quietly regress. Score it.

## The probe

Write a fixed set of queries where each one has **one phrase that must appear in the winning row** — a phrase
taken from the row's own text, not from the question:

```python
CASES = [
  ("how long will this take, give me a straight answer", "first sentence"),
  ("can a stranger install this without admin rights",   "without admin"),
  ("does he want this on mac and android too",            "Termux"),
]
for q, must in CASES:
    hits = json.loads(provider.handle_tool_call("memory_search", {"query": q, "k": 5}))["results"]
    rank = next((i for i, h in enumerate(hits, 1) if must.lower() in h["text"].lower()), None)
```

Report **rank@1 / top-5 as counts over N**, plus the N. "Four of six at rank 1, four of six in the top five"
is a measurement; "recall is much better now" is not, and the user will ask which one you mean.

## Rules that keep the number honest

- **Probe through the tool handler, not the provider internals.** `handle_tool_call("memory_search", …)` is
  the path the agent actually uses; `search_all()` passing while the tool returns nothing is exactly the
  single-shard defect this measures.
- **Run it in a throwaway process.** The live gateway holds the old module in memory, so an in-process test
  after an edit measures the code you replaced. Fresh interpreter, load `plugins/mitra/memory.py` by path.
- **Verify the expected phrase exists before scoring.** A row that says "without admin" scored against the
  phrase "no-admin" reads as a miss and sends you tuning a bug that is not there. Grep the row's text first;
  if the phrase is absent, the test is wrong, not the code.
- **Keep the probe stable and re-run it.** Thresholds, weights and candidate windows are only tuned against
  a fixed set; changing the probes between runs makes two numbers incomparable and invites overfitting.
- **Stop when the probe stops moving.** Past that point you are fitting three queries, not recall. Name the
  ceiling instead (see below).

## Class prior: the shape that worked

Scores are multiplied after relevance:

| class | weight |
|---|---|
| individual | 1.25 |
| decision, procedural | 1.20 |
| enterprise | 1.15 |
| reflective | 1.10 |
| semantic, episodic | 1.00 |
| atomic | 0.60 |

Plus `1.15` when the row's `subject` appears in the query. Two properties matter and should survive any
retune: the margins are **small enough that a strong lexical or semantic hit still wins**, and atomic rows are
**demoted, never hidden** — fragments remain reachable when they are the only thing that matches.

Without a prior, raw fragments outrank curated entries on essentially every query: they are numerous, short,
and their term density is high. That is a corpus-shape effect, not a relevance signal.

## Also worth fixing in the same pass

- **Run the semantic candidate set unconditionally.** Gating the vector scan on "lexical returned fewer than
  k rows" means the semantic half of a hybrid never runs on any busy query. Scan a bounded window
  (`SCAN_LIMIT ≈ 6000` newest rows per shard) every time and dedupe against the lexical hits.
- **Blend instead of replacing.** On rows with no vector, keep the BM25 rank the search already computed and
  mix it with the overlap fraction (`0.6*lex + 0.4*overlap`) rather than scoring on overlap alone.
- **Shorten the broad pointer memory.** One long entry that lists every headline rule scores well against
  every query and crowds out the specific entry. Detail belongs in the folder or the skill; the memory row
  keeps the pointer.
- **Write memory text in the vocabulary the user actually uses.** Recall matches surface wording, so an entry
  phrased abstractly will not fire on the question he really asks; rewrite the row and re-embed it (text and
  vector in one `UPDATE`).

## The ceiling, and when to stop tuning

With a 256-d static embedder and a linear scan (no ANN index), long dense corpus chunks still win some
semantic contests, and no threshold fixes it: the embedding carries too little signal to separate a query
from a 1,200-character page that discusses the same topic. When the probe plateaus, say so and name the
lever — an ANN index over `sqlite-vec` (already shipped as a component) or a stronger embedder — rather than
tuning weights until three queries pass.
