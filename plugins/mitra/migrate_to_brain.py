# One-shot migration: legacy LanceDB store -> the monolithic SQLite brain.
#
#   python migrate_to_brain.py [--legacy PATH] [--target PATH]
#
# Idempotent: rows are keyed by `hash`, so a second run inserts nothing. Vectors are copied as
# float32 blobs, so recall quality carries over without re-embedding thousands of documents.

from __future__ import annotations

import argparse
import importlib.util
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEGACY_DEFAULT = Path.home() / "Dropbox" / "1. Main Mitra Persistent MemLance.bak-20261019"
TABLE_NAMES = ("memories", "sessions", "skills", "decisions", "chunks")


def _load_memory_module():
    pkg_name = "_mitra_bundle"
    if pkg_name not in sys.modules:
        pkg = types.ModuleType(pkg_name)
        pkg.__path__ = [str(HERE)]
        sys.modules[pkg_name] = pkg
    spec = importlib.util.spec_from_file_location(pkg_name + ".memory", HERE / "memory.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[pkg_name + ".memory"] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    ap = argparse.ArgumentParser(description="Migrate the LanceDB store into mitra_mind.db")
    ap.add_argument("--legacy", default=str(LEGACY_DEFAULT))
    ap.add_argument("--target", default=None)
    args = ap.parse_args()

    import lancedb

    legacy = Path(args.legacy).expanduser()
    if not legacy.is_dir():
        print("legacy store not found: " + str(legacy))
        return 2

    memory = _load_memory_module()
    provider = memory.MitraSQLProvider(args.target)
    conn = provider._open()
    db = lancedb.connect(str(legacy))
    listed = db.list_tables()
    names = [n for n in (getattr(listed, "tables", None) or listed) if n in TABLE_NAMES]

    total = 0
    for name in names:
        table = db.open_table(name)
        arrow = table.to_arrow()
        inserted = 0
        for row in arrow.to_pylist():
            text = " ".join(str(row.get("text") or "").split()).strip()
            if len(text) < 4:
                continue
            if not provider.add(text, str(row.get("kind") or "fact"), str(row.get("scope") or "user"),
                                table=name, source_id=str(row.get("source_id") or ""), embed=False):
                continue
            inserted += 1
            vector = row.get("vector")
            if vector:
                conn.execute("UPDATE " + name + " SET vector = ? WHERE hash = ?",
                             (memory._vec_to_blob(vector), memory._hash(text)))
        conn.commit()
        total += inserted
        print(f"{name:<10} rows={arrow.num_rows:<6} inserted={inserted}")

    print(f"migrated {total} rows into {provider._db_path}")
    provider.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
