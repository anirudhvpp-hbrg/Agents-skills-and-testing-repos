"""Snapshot every LanceDB table in the MemLance store to parquet, rotate old snapshots.

Run with the Hermes venv python (has lancedb + pyarrow).
Usage: backup_tables.py [--keep N] [--root PATH]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys

os.environ.setdefault("LANCE_LOG", "error")

DEFAULT_ROOT = os.path.join(os.path.expanduser("~"), "Dropbox", "1. Main Mitra Persistent MemLance")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.environ.get("MITRA_LANCE_ROOT") or DEFAULT_ROOT)
    ap.add_argument("--keep", type=int, default=7, help="snapshots to retain")
    args = ap.parse_args()

    import lancedb

    root = args.root
    dest_root = os.path.join(root, "_backups")
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = os.path.join(dest_root, stamp)
    os.makedirs(dest, exist_ok=True)

    db = lancedb.connect(root)
    manifest = {"created": stamp, "root": root, "tables": {}}
    failed = []
    names = db.table_names()  # list_tables() returns a paginated dict-like object, not names
    names = [n if isinstance(n, str) else (n[0] if isinstance(n, (list, tuple)) else str(n)) for n in names]
    for name in sorted(names):
        try:
            tbl = db.open_table(name)
            n = tbl.count_rows()
            arrow = tbl.to_arrow()
            path = os.path.join(dest, f"{name}.parquet")
            import pyarrow.parquet as pq

            pq.write_table(arrow, path, compression="zstd")
            manifest["tables"][name] = {"rows": n, "file": os.path.basename(path),
                                        "bytes": os.path.getsize(path)}
        except Exception as exc:  # a broken table must not stop the others
            manifest["tables"][name] = {"error": str(exc)}
            failed.append(name)

    with open(os.path.join(dest, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)

    # rotate
    snaps = sorted(d for d in os.listdir(dest_root) if os.path.isdir(os.path.join(dest_root, d)))
    for old in snaps[: max(0, len(snaps) - args.keep)]:
        shutil.rmtree(os.path.join(dest_root, old), ignore_errors=True)

    total = sum(v.get("rows", 0) for v in manifest["tables"].values())
    print(json.dumps({"snapshot": dest, "tables": manifest["tables"],
                      "rows_total": total, "failed": failed, "kept_snapshots": len(snaps) if False else args.keep}))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
