# Assign memory classes to rows that predate the taxonomy, and seed the graph from them.
#
#   python classify_existing.py [--root PATH]
#
# Safe to rerun: it only touches rows whose memory_class is NULL, and graph edges are unique on
# (src, rel, dst, memory_hash).

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    pkg_name = "_mitra_bundle"
    if pkg_name not in sys.modules:
        pkg = types.ModuleType(pkg_name)
        pkg.__path__ = [str(HERE)]
        sys.modules[pkg_name] = pkg
    mod_name = pkg_name + "." + name
    if mod_name in sys.modules:
        return sys.modules[mod_name]
    spec = importlib.util.spec_from_file_location(mod_name, HERE / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def classify_text(text: str, table: str) -> str:
    if table == "sessions":
        return "episodic"
    if table == "chunks":
        return "semantic"
    if table == "decisions":
        return "decision"
    if table == "enterprise":
        return "enterprise"
    low = text.lower()
    if re.search(r"\bprefers?\b|\buses?\b|\bis called\b|\bname is\b", low):
        return "individual"
    if re.search(r"\bdecided\b|\bdecision\b|\bchose\b", low):
        return "decision"
    if re.search(r"\bstandard\b|\bprotocol\b|\brule\b|\balways\b|\bnever\b", low):
        return "reflective"
    return "semantic"


def run(root: str | None = None, quiet: bool = False) -> dict:
    """Classify every unclassified row and seed the graph from memories/decisions/enterprise."""
    shards = _load("shards")
    graph = _load("graph")
    ingest = _load("ingest")

    store = shards.ShardStore(root or shards.DEFAULT_ROOT)
    store.index()
    gs = graph.GraphStore(store.root)

    updated = 0
    for table in shards.TABLES:
        for path in store.shards(table):
            conn = store.table_conn(path, table)
            rows = conn.execute(
                "SELECT id, text, hash FROM " + table + " WHERE memory_class IS NULL").fetchall()
            for rid, text, text_hash in rows:
                cls = classify_text(str(text or ""), table)
                conn.execute("UPDATE " + table + " SET memory_class = ? WHERE id = ?", (cls, rid))
                updated += 1
                if table in ("memories", "decisions", "enterprise"):
                    for name, kind in ingest.entities_of(str(text or "")):
                        gs.upsert(name, kind, ts=time.time())
                        gs.relate(name, "mentioned_in", table, memory_hash=str(text_hash),
                                  evidence=str(text or "")[:200], confidence=0.5)
            conn.commit()
            if rows:
                print(f"{table:<10} {path.name:<18} classified {len(rows)}")
    gs.close()
    store.close()
    return {"classified": updated}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None)
    args = ap.parse_args()
    result = run(args.root)
    print("rows classified:", result["classified"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
