#!/usr/bin/env python3
"""brain_report.py - one-shot inventory of the sharded MITRA brain.

Answers "what is the memory structure now" with measured numbers instead of a folder listing.
Standard library only (sqlite3, json, os). Every section is guarded: a missing shard prints one line and the
report continues, so a partial store still produces a usable answer.

    python brain_report.py                  resolve root from MITRA_BRAIN_ROOT, else the default brain
    python brain_report.py --root <dir>     explicit brain root (the folder holding Memory SQLite+Vec DB)
    python brain_report.py --json           machine-readable output

Read-only. It never writes to the store.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import time
from pathlib import Path

DEFAULT_ROOT = Path(os.environ.get("MITRA_BRAIN_ROOT") or
                    r"C:/Users/aniru/Dropbox/0. AP Persistent AI Brain")


def q(db: Path, sql: str, args=()):
    if not db.exists():
        return []
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            return con.execute(sql, args).fetchall()
        finally:
            con.close()
    except Exception:
        return []


def columns(db: Path, table: str) -> set[str]:
    if not db.exists():
        return set()
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        try:
            return {r[1] for r in con.execute(f"pragma table_info({table})")}
        finally:
            con.close()
    except Exception:
        return set()


def human_age(ts) -> str:
    try:
        secs = time.time() - float(ts)
    except Exception:
        return "unknown"
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60)):
        if secs >= size:
            return f"{secs/size:.0f}{unit} ago"
    return "just now"


def collect(root: Path) -> dict:
    db = root / "Memory SQLite+Vec DB"
    out: dict = {"root": str(root), "store": str(db), "exists": db.exists()}

    out["shards"] = [
        {"path": r[0], "table": r[1], "rows": r[2], "updated": human_age(r[3])}
        for r in q(db / "index.db", "select path, table_name, rows, updated from shards order by rows desc")
    ]

    mem = db / "core" / "memories.db"
    mcols = columns(mem, "memories")
    out["memories"] = {
        "total": (q(mem, "select count(*) from memories") or [[0]])[0][0],
        "with_vector": (q(mem, "select count(*) from memories where vector is not null") or [[0]])[0][0],
        "by_class": q(mem, "select coalesce(memory_class,'(none)'), count(*) from memories group by 1 order by 2 desc"),
        "by_tier": q(mem, "select coalesce(source_tier,'(none)'), count(*) from memories group by 1 order by 2 desc"),
        "subjects": (q(mem, "select count(distinct subject) from memories where subject is not null and subject<>''") or [[0]])[0][0],
    }
    if "status" in mcols:
        out["memories"]["by_status"] = q(mem, "select coalesce(status,'active'), count(*) from memories group by 1")

    out["chunks"] = []
    for p in sorted((db / "chunks").glob("*.db")) if (db / "chunks").exists() else []:
        n = (q(p, "select count(*) from chunks") or [[0]])[0][0]
        v = (q(p, "select count(*) from chunks where vector is not null") or [[0]])[0][0]
        out["chunks"].append({"corpus": p.stem, "rows": n, "vectors": v})

    ent, rel = db / "graph" / "entities.db", db / "graph" / "relations.db"
    out["graph"] = {
        "entities": (q(ent, "select count(*) from entities") or [[0]])[0][0],
        "relations": (q(rel, "select count(*) from relations") or [[0]])[0][0],
        "top_relations": q(rel, "select rel, count(*) from relations group by 1 order by 2 desc limit 8"),
    }

    kroot = root / "Knowledge" / "entities"
    out["knowledge"] = {
        "pages": len(list(kroot.rglob("*.md"))) if kroot.exists() else 0,
        "buckets": sorted(p.name for p in kroot.iterdir() if p.is_dir()) if kroot.exists() else [],
    }

    models = []
    for f in sorted((root / "Models").glob("MOD-*.json")) if (root / "Models").exists() else []:
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
            models.append({"id": r.get("model_id"), "status": r.get("status"),
                           "domain": r.get("domain"), "last_validated": r.get("last_validated")})
        except Exception:
            models.append({"id": f.stem, "status": "unreadable", "domain": "", "last_validated": ""})
    out["models"] = models

    law = root / "LAW"
    out["law"] = sorted(p.name for p in law.glob("*.md")) if law.exists() else []
    mi = root / "Meeting Intelligence"
    out["archive_files"] = sum(1 for p in mi.rglob("*") if p.is_file()) if mi.exists() else 0

    home = Path(os.environ.get("HERMES_HOME") or (Path.home() / "AppData" / "Local" / "MitraHermesAgent"))
    links = {}
    for name in ("memories", "sessions", "skills", "skill-bundles"):
        p = home / name
        try:
            target = Path(os.path.realpath(p))
            links[name] = {"target": str(target), "inside_brain": str(target).lower().startswith(str(root).lower()),
                           "exists": target.exists()}
        except Exception:
            links[name] = {"target": "unresolved", "inside_brain": False, "exists": False}
    out["harness_home"] = str(home)
    out["links"] = links
    return out


def render(d: dict) -> None:
    print(f"BRAIN INVENTORY  {d['root']}")
    if not d["exists"]:
        print("  store folder missing - check MITRA_BRAIN_ROOT and the Dropbox path")
        return

    print("\nSHARDS (from index.db)")
    for s in d["shards"]:
        print(f"  {s['table']:<12} {s['rows']:>8} rows   {s['path']:<40} {s['updated']}")

    m = d["memories"]
    pct = (100.0 * m["with_vector"] / m["total"]) if m["total"] else 0.0
    print(f"\nMEMORIES  {m['total']} rows  |  {m['with_vector']} with vectors ({pct:.1f}%)  |  {m['subjects']} subjects")
    print("  by class: " + ", ".join(f"{k} {v}" for k, v in m["by_class"]))
    print("  by tier : " + ", ".join(f"{k} {v}" for k, v in m["by_tier"]))
    if m.get("by_status"):
        print("  status  : " + ", ".join(f"{k} {v}" for k, v in m["by_status"]))

    total_chunks = sum(c["rows"] for c in d["chunks"])
    print(f"\nCHUNKS  {total_chunks} rows across {len(d['chunks'])} corpora")
    for c in sorted(d["chunks"], key=lambda x: -x["rows"]):
        print(f"  {c['corpus']:<24} {c['rows']:>7}  ({c['vectors']} with vectors)")

    g = d["graph"]
    print(f"\nGRAPH  {g['entities']} entities  |  {g['relations']} relations")
    if g["top_relations"]:
        print("  " + ", ".join(f"{k} {v}" for k, v in g["top_relations"]))

    print(f"\nKNOWLEDGE  {d['knowledge']['pages']} entity pages  {d['knowledge']['buckets']}")
    print(f"LAW        {d['law']}")
    print(f"ARCHIVE    {d['archive_files']} files")
    print("\nMODELS")
    for r in d["models"]:
        print(f"  {r['id']}  {str(r['status']):<12} {str(r['domain']):<18} validated {r['last_validated']}")

    print(f"\nHARNESS HOME  {d['harness_home']}")
    for name, v in d["links"].items():
        flag = "ok " if v["inside_brain"] and v["exists"] else "CHECK"
        print(f"  [{flag}] {name:<14} -> {v['target']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    data = collect(Path(a.root) if a.root else DEFAULT_ROOT)
    print(json.dumps(data, indent=2, default=str)) if a.json else render(data)
