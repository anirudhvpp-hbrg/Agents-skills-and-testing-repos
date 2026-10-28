"""Reproduce the per-turn recall block (<memory-context>) exactly as the live provider builds it.

Usage (run with the gateway's venv python, read-only):
    MITRA_BRAIN_ROOT=C:\\MITRA\\brain python reproduce_recall.py "<exact user message>" <out.txt> [fork_dir]

Prints JSON stats (candidates, injected, dropped by budget, chars, score range, class/table/ref-prefix mix,
first row ids) and writes the rendered block to <out.txt>. Validate fidelity by comparing the first items
with the block the model actually received for that message. The store changes every turn (sync_turn writes),
so a later reproduction can differ in the tail.
"""
import collections
import json
import os
import sys
import time

os.environ.setdefault("MITRA_BRAIN_ROOT", r"C:\MITRA\brain")
fork = sys.argv[3] if len(sys.argv) > 3 else r"C:\Users\aniru\Documents\MitraHermes\hermes-fork"
sys.path.insert(0, fork)
from plugins.mitra import memory as M  # noqa: E402

query, out = sys.argv[1], sys.argv[2]
p = M.MitraSQLProvider()
t0 = time.time()
hits = p._search(query, M.RECALL_CANDIDATES, None, p.PREFETCH_TABLES)
block = p._format(hits)
injected = block.count("\n")
head = hits[:injected]
stats = {
    "query": query,
    "secs": round(time.time() - t0, 1),
    "budget_chars": M.RECALL_CHARS,
    "candidates_returned": len(hits),
    "injected": injected,
    "dropped_by_budget": len(hits) - injected,
    "chars": len(block),
    "top_score": hits[0]["score"] if hits else None,
    "lowest_injected_score": head[-1]["score"] if head else None,
    "class": collections.Counter(str(h["class"]) for h in head),
    "table": collections.Counter(h["table"] for h in head),
    "ref_prefix": collections.Counter(str(h["ref"])[:45] for h in head).most_common(8),
    "with_ref": sum(1 for h in head if h["ref"]),
    "first_ids": [h["id"] for h in hits[:5]],
}
with open(out, "w", encoding="utf-8") as fh:
    fh.write(block)
print(json.dumps(stats, default=str, indent=1))
