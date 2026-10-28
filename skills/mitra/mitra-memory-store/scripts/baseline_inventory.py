"""Release-gate baseline: read-only inventory of every brain DB.

Opens every *.db under the root with mode=ro (never writes to the store) and writes only into
<root>/baseline/<date>/: one inventory jsonl per text table (id, scope, kind, class, tier, subject,
ref, ts, len, text_sha256), and SUMMARY.json (per-file sha256 + bytes, per-table row counts, an
inventory sha256 per table, reconciled = inventory rows == table rows, and fixed-load file sizes).
Same store -> same inventory hashes, so it doubles as a before/after diff.

Usage: py -3.13 baseline_inventory.py [ROOT]   (default: $MITRA_BRAIN_ROOT or C:/MITRA/brain)
Redirect stdout to a file and read it back if the terminal shows no body.
"""
import sqlite3, hashlib, json, os, sys, glob, datetime

ROOT = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("MITRA_BRAIN_ROOT", r"C:/MITRA/brain"))
OUT = os.path.join(ROOT, "baseline", datetime.date.today().isoformat())
os.makedirs(OUT, exist_ok=True)


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


summary = {"root": ROOT, "taken_at": datetime.datetime.now().isoformat(timespec="seconds"),
           "files": {}, "tables": {}}

dbs = [d for d in sorted(glob.glob(os.path.join(ROOT, "**", "*.db"), recursive=True))
       if "/baseline/" not in d.replace("\\", "/")]
if not dbs:
    sys.exit(f"no .db under {ROOT} - wrong root? (an unset MITRA_BRAIN_ROOT points at the archive)")

for db in dbs:
    rel = os.path.relpath(db, ROOT).replace("\\", "/")
    summary["files"][rel] = {"bytes": os.path.getsize(db), "sha256": sha_file(db)}
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    tables = [r[0] for r in con.execute(
        "select name from sqlite_master where type='table' and name not like 'sqlite_%' and name not like '%_fts%'")]
    for t in tables:
        cols = [r[1] for r in con.execute(f'pragma table_info("{t}")')]
        n = con.execute(f'select count(*) from "{t}"').fetchone()[0]
        key = f"{rel}::{t}"
        summary["tables"][key] = {"rows": n, "columns": cols}
        if "text" in cols and "id" in cols:
            pick = [c for c in ("id", "scope", "kind", "memory_class", "source_tier", "subject", "ref", "ts") if c in cols]
            fn = os.path.join(OUT, f"inventory__{rel.replace('/', '__')}__{t}.jsonl")
            agg, written = hashlib.sha256(), 0
            with open(fn, "w", encoding="utf-8") as f:
                for row in con.execute(f'select {",".join(pick)}, text from "{t}" order by id'):
                    rec = dict(zip(pick, row[:-1]))
                    txt = row[-1] or ""
                    rec["len"] = len(txt)
                    rec["text_sha256"] = hashlib.sha256(txt.encode("utf-8")).hexdigest()
                    line = json.dumps(rec, ensure_ascii=False, sort_keys=True)
                    agg.update(line.encode("utf-8") + b"\n")
                    f.write(line + "\n")
                    written += 1
            summary["tables"][key].update({"inventory_file": os.path.basename(fn), "inventory_rows": written,
                                           "inventory_sha256": agg.hexdigest(), "reconciled": written == n})
    con.close()

home = os.environ.get("HERMES_HOME", r"C:/Users/aniru/Documents/MitraData/MitraHermesAgent")
fixed = {}
for name in ("memories/MEMORY.md", "memories/USER.md", "SOUL.md", "AGENTS.md"):
    p = os.path.join(home, name)
    if os.path.exists(p):
        s = open(p, encoding="utf-8", errors="replace").read()
        fixed[name] = {"chars": len(s), "approx_tokens": round(len(s) / 4)}
    else:
        fixed[name] = "not found"
summary["fixed_load_files"] = fixed  # files only; skills index + tool schemas must be measured separately

with open(os.path.join(OUT, "SUMMARY.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in summary.items() if k != "tables"}, indent=1))
for k, v in summary["tables"].items():
    print(k, v["rows"], "inv=" + str(v.get("inventory_rows", "-")), "ok" if v.get("reconciled", True) else "MISMATCH")
