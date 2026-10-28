#!/usr/bin/env python3
"""Inventory a MITRA/MemLance store: table row counts + newest rows + staleness.

Run with the Hermes venv python (the one that has lancedb), e.g.
    python scripts/store_inventory.py [ROOT]

No pandas needed: uses to_arrow().to_pylist(). Prints one block per table and a
final NOW=<epoch> line so staleness is judged numerically, not by eye.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ.setdefault("LANCE_LOG", "error")

TABLES = ("memories", "sessions", "chunks", "decisions", "skills")


def default_root() -> Path:
    return Path(os.environ.get("MITRA_LANCE_ROOT") or
                Path.home() / "Dropbox" / "1. Main Mitra Persistent MemLance").expanduser()


def main() -> int:
    root = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else default_root()
    print(f"root: {root}")
    if not root.is_dir():
        print("  MISSING — provider would report unavailable_reason()")
        return 2

    corrupt = sorted(p.name for p in root.iterdir() if "corrupt" in p.name or ".bak-" in p.name)
    if corrupt:
        print(f"  corruption/backup siblings: {', '.join(corrupt)}")

    try:
        import lancedb
    except Exception as exc:  # noqa: BLE001
        print(f"  lancedb not importable from this interpreter ({exc}); use the Hermes venv python")
        return 3

    db = lancedb.connect(str(root))
    present = set(db.list_tables())
    names = [n for n in TABLES if n in present]
    print(f"tables present: {names}")

    for name in names:
        table = db.open_table(name)
        count = table.count_rows()
        print(f"\n== {name}: {count} rows")
        if not count:
            print("   (empty)")
            continue
        rows = table.to_arrow().to_pylist()
        rows.sort(key=lambda r: float(r.get("ts") or 0))
        newest = float(rows[-1].get("ts") or 0)
        print(f"   newest ts={round(newest)} age={(time.time() - newest) / 3600:.2f}h")
        for row in rows[-3:]:
            text = " ".join(str(row.get("text") or "").split())[:110]
            print(f"   {round(float(row.get('ts') or 0))} | {row.get('source')} | {row.get('kind')} | {text}")

    print(f"\nNOW={round(time.time())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
