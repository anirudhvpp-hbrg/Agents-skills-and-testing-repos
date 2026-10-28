"""Move a residue of files with per-file byte verification.

Built for what `highway --move` leaves behind: online-only placeholders it refuses to hydrate, and
files it fails on with `Errno 22` while a plain open() reads them. Copies with shutil.copy2, compares
SHA-256 on both sides, and only then unlinks the source. Every file gets one CSV row, so the move is
provable afterwards without trusting any tool's own state file.

Dry run unless --apply is given.

    python residue_move.py "<src>" "<dst>"                       # count what is left
    python residue_move.py "<src>" "<dst>" --apply --workers 4    # do it
    python residue_move.py "<src>" "<dst>" --apply --only SPEC --only "Other Random Code"

Exit codes: 0 all moved, 1 something was kept (read the CSV), 2 bad arguments.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import queue
import shutil
import sys
import threading
import time
from collections import Counter


def longp(p: str) -> str:
    """Windows extended-length prefix. Any path over 260 chars needs it, and os.path.exists lies without it."""
    if p.startswith("\\\\?\\"):
        return p
    if p.startswith("\\\\"):
        return "\\\\?\\UNC\\" + p[2:]
    return "\\\\?\\" + p


def sha256(p: str) -> str:
    h = hashlib.sha256()
    with open(longp(p), "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def walk(root: str, only: list[str]) -> list[str]:
    roots = [os.path.join(root, o) for o in only] if only else [root]
    out: list[str] = []
    for r in roots:
        for dp, _dn, fn in os.walk(longp(r)):
            for f in fn:
                out.append(os.path.join(dp, f))
    return out


def mover(src_root: str, dst_root: str, rels: list[str], results: list, lock, workers: int) -> None:
    q: queue.Queue[str] = queue.Queue()
    for r in rels:
        q.put(r)

    def work():
        while True:
            try:
                rel = q.get_nowait()
            except queue.Empty:
                return
            s = os.path.join(src_root, rel)
            d = os.path.join(dst_root, rel)
            try:
                os.makedirs(os.path.dirname(longp(d)), exist_ok=True)
                shutil.copy2(longp(s), longp(d))
                ssz, dsz = os.path.getsize(longp(s)), os.path.getsize(longp(d))
                if ssz != dsz:
                    raise OSError(f"size {ssz} != {dsz}")
                if sha256(s) != sha256(d):
                    raise OSError("sha256 mismatch")
                os.remove(longp(s))
                row = ("moved", rel, ssz, dsz, "")
            except Exception as e:  # keep the source; the row is the record
                row = ("kept-source", rel, None, None, f"{type(e).__name__}: {str(e)[:70]}")
            with lock:
                results.append(row)

    threads = [threading.Thread(target=work, daemon=True) for _ in range(max(1, workers))]
    t0 = time.time()
    for t in threads:
        t.start()
    last = -1
    while any(t.is_alive() for t in threads):
        time.sleep(15)
        with lock:
            n = len(results)
            moved = sum(1 for r in results if r[0] == "moved")
            b = sum(r[2] or 0 for r in results if r[0] == "moved")
        if n != last:
            el = max(time.time() - t0, 1)
            print(f"  {n}/{len(rels)}  moved {moved}  {b / 1e6:.1f} MB  {el / 60:.1f} min", flush=True)
            last = n


def main() -> int:
    ap = argparse.ArgumentParser(description="Verified residue mover")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--apply", action="store_true", help="actually move; default is a dry run")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", action="append", default=[], help="subdirectory of src to move (repeatable)")
    ap.add_argument("--log", default=None)
    a = ap.parse_args()

    if not os.path.isdir(a.src):
        print(f"not a directory: {a.src}", file=sys.stderr)
        return 2

    rels = [os.path.relpath(p, longp(a.src)) for p in walk(a.src, a.only)]
    total = sum(os.path.getsize(p) for p in walk(a.src, a.only))
    print(f"residue: {len(rels)} files, {total / 1e6:.1f} MB")
    if not a.apply:
        print("dry run; pass --apply to move")
        return 0

    results: list = []
    lock = threading.Lock()
    mover(a.src, a.dst, rels, results, lock, a.workers)

    log = a.log or os.path.join(os.path.expandvars(r"%USERPROFILE%"), "residue-move.csv")
    new = not os.path.exists(log)
    with open(log, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["action", "relpath", "src_bytes", "dst_bytes", "note"])
        w.writerows(results)

    c = Counter(r[0] for r in results)
    print("DONE", dict(c), f"log: {log}")
    for r in results:
        if r[0] != "moved":
            print("  KEPT:", r[1][-70:], "|", r[4])
    return 0 if c.get("kept-source", 0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
