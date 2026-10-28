# Graph hygiene: drop noise nodes and recompute mention counts from actual edges.
#
#   python cleanup_graph.py [--root PATH] [--dry-run]
#
# Noise is what regex extraction produces without judgement: pronouns, sentence starters, generic
# phrases. Mentions are recomputed from relations where the node is the subject, so a node that only
# ever appears as the object of "mentioned_in" stops looking important.

from __future__ import annotations

import argparse
import importlib.util
import sqlite3
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent

DENY = set("""this that these those there here it its they them we us you your he she his her
i me my what which who whom when where why how and but or if then than also such other another
good fit example output below above note see using use used can could should would will may
the a an of to in on for with as at by from person two one first second third""".split())


def _load(name: str):
    pkg_name = "_mitra_bundle"
    if pkg_name not in sys.modules:
        pkg = types.ModuleType(pkg_name)
        pkg.__path__ = [str(HERE)]
        sys.modules[pkg_name] = pkg
    mod_name = pkg_name + "." + name
    spec = importlib.util.spec_from_file_location(mod_name, HERE / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _all_denied(name: str) -> bool:
    words = [w for w in name.lower().replace("-", " ").split() if w]
    return bool(words) and all(w in DENY for w in words)


def run(root: str | None = None, dry_run: bool = False) -> dict:
    shards = _load("shards")
    root = Path(root or shards.DEFAULT_ROOT)
    ent = sqlite3.connect(str(root / "graph" / "entities.db"))
    rel = sqlite3.connect(str(root / "graph" / "relations.db"))

    bad = [(key, name) for key, name in ent.execute("SELECT key, name FROM entities")
           if name.lower().strip(" .") in DENY or _all_denied(name) or len(name.strip()) < 3]
    print("noise nodes:", len(bad))
    if dry_run:
        return {"noise": len(bad), "deleted": 0}

    keys = [k for k, _ in bad]
    for key in keys:
        ent.execute("DELETE FROM entities WHERE key = ?", (key,))
        rel.execute("DELETE FROM relations WHERE src = ? OR dst = ?", (key, key))

    rel.commit()
    ent.commit()
    rel.execute("CREATE INDEX IF NOT EXISTS relations_src_idx ON relations(src)")

    # mentions = how many distinct statements the node is the subject of
    counts = dict(rel.execute("SELECT src, COUNT(*) FROM relations GROUP BY src").fetchall())
    for key, in ent.execute("SELECT key FROM entities").fetchall():
        ent.execute("UPDATE entities SET mentions = ? WHERE key = ?", (int(counts.get(key, 0)), key))
    ent.commit()
    print("deleted:", len(keys))
    counts = {"deleted": len(keys),
              "entities": ent.execute("SELECT COUNT(*) FROM entities").fetchone()[0],
              "relations": rel.execute("SELECT COUNT(*) FROM relations").fetchone()[0]}
    print("entities:", counts["entities"], "relations:", counts["relations"])
    return counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    run(args.root, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
