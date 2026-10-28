"""Apply an explicit file->category mapping inside one folder, with verification.

Why this exists: the classify step is judgement, but the apply step is mechanics that must never
lose a file. This script refuses to move anything while any root file is unassigned, verifies every
move by sha256 + size, and prints a JSON summary a ledger can be built from.

usage:
    python apply_mapping.py <root> <mapping.json> [--dry] [--json-out <path>]

mapping.json:
    {
      "_cartographer_quarantine": ["file A.zip"],      # special destination, hashed subfolder
      "Client - PwC": ["a.md", "b.pdf"],
      "Notes": ["c.md"]
    }

Every regular file in <root> (top level only) must appear exactly once, otherwise the run is
refused and the unassigned list is printed. Subfolders are never touched: files inside a project
run archive stay where they are.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys

QUARANTINE = "_cartographer_quarantine"


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("mapping")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--json-out", default="")
    a = ap.parse_args()

    root = os.path.abspath(a.root)
    if not os.path.isdir(root):
        print(json.dumps({"ok": False, "why": f"not a folder: {root}"}))
        return 1

    mapping = json.load(open(a.mapping, encoding="utf-8"))
    flat = []
    for category, names in mapping.items():
        for name in names:
            flat.append((name, category))
    seen = {}
    for name, category in flat:
        if name in seen:
            print(json.dumps({"ok": False, "why": f"assigned twice: {name}",
                              "first": seen[name], "second": category}))
            return 1
        seen[name] = category

    on_disk = sorted(f for f in os.listdir(root) if os.path.isfile(os.path.join(root, f)))
    unassigned = [f for f in on_disk if f not in seen]
    missing = [f for f in seen if f not in on_disk]
    if unassigned or missing:
        print(json.dumps({"ok": False, "refused": "mapping does not cover the folder exactly",
                          "root_files": len(on_disk), "assigned": len(seen),
                          "unassigned": unassigned[:50], "missing_from_disk": missing[:50]},
                         indent=2))
        return 2

    if a.dry:
        counts = {}
        for _name, category in flat:
            counts[category] = counts.get(category, 0) + 1
        print(json.dumps({"ok": True, "dry": True, "root": root, "files": len(on_disk),
                          "categories": counts}, indent=2))
        return 0

    rows, fails = [], []
    for name, category in flat:
        src = os.path.join(root, name)
        if category == QUARANTINE:
            dest_dir = os.path.join(root, QUARANTINE, sha256(src)[:16])
        else:
            dest_dir = os.path.join(root, category)
        os.makedirs(dest_dir, exist_ok=True)
        dst = os.path.join(dest_dir, name)
        stem, ext = os.path.splitext(name)
        i = 2
        while os.path.exists(dst):                      # never overwrite
            dst = os.path.join(dest_dir, f"{stem}-{i}{ext}")
            i += 1
        before_sha, before_size = sha256(src), os.path.getsize(src)
        try:
            shutil.move(src, dst)
        except Exception as exc:                        # noqa: BLE001 - reported below
            fails.append({"file": name, "error": str(exc)})
            continue
        ok = os.path.exists(dst) and os.path.getsize(dst) == before_size and sha256(dst) == before_sha
        rows.append({"file": name, "category": category,
                     "new_relative_path": os.path.relpath(dst, root).replace("\\", "/"),
                     "bytes": before_size, "sha256": before_sha, "verified": "yes" if ok else "NO"})

    after = sorted(f for f in os.listdir(root) if os.path.isfile(os.path.join(root, f)))
    out = {"ok": not fails and all(r["verified"] == "yes" for r in rows),
           "root": root, "moved": len(rows), "failed": len(fails),
           "unverified": sum(1 for r in rows if r["verified"] != "yes"),
           "files_before": len(on_disk), "files_after_root": len(after),
           "still_loose_at_root": after, "fails": fails, "rows": rows}
    if a.json_out:
        json.dump(out, open(a.json_out, "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
