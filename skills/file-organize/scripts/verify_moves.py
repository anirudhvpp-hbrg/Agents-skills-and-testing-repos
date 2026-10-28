#!/usr/bin/env python3
"""Verify a move journal against the disk it claims to describe.

usage: verify_moves.py <root> <journal.jsonl> [--quiet]

The journal is one JSON object per line with at least src, dest, bytes and
action ("moved", "would-move", "skip-missing", ...). Paths are relative to
<root>. Reports:

  rows            journal rows read
  moved           rows with action == moved
  unresolved      destination missing on disk, or is a directory
  size_mismatch   destination size differs from the journal's bytes
  beside_folder   FILES whose name is "X (N)" and a DIRECTORY "X" exists
                  beside them - the signature of a rule that returned a
                  folder path instead of a full file path
  files_total     files under <root> now
  bytes_total     bytes under <root> now

Exit code 1 when unresolved, size_mismatch or beside_folder are non-zero, so
it can gate a report.
"""
import json
import os
import re
import sys


def walk_totals(root):
    n = 0
    b = 0
    for dp, dn, fn in os.walk(root):
        for f in fn:
            n += 1
            try:
                b += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return n, b


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    quiet = "--quiet" in sys.argv
    if len(args) != 2:
        print(__doc__)
        return 2
    root, journal = args
    rows = []
    with open(journal, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))

    moved = [r for r in rows if r.get("action") == "moved"]
    unresolved = []
    mismatch = []
    for r in moved:
        dest = os.path.join(root, str(r["dest"]).replace("/", os.sep))
        if not os.path.isfile(dest):
            unresolved.append(r["dest"])
            continue
        if "bytes" in r and os.path.getsize(dest) != r["bytes"]:
            mismatch.append((r["dest"], os.path.getsize(dest), r["bytes"]))

    beside = []
    pat = re.compile(r"^(.*) \(\d+\)(\.[^.]+)?$")
    for dp, dn, fn in os.walk(root):
        names = set(dn)
        for f in fn:
            m = pat.match(f)
            if not m:
                continue
            base = m.group(1) + (m.group(2) or "")
            if base in names:
                beside.append(os.path.relpath(os.path.join(dp, f), root))

    total, byt = walk_totals(root)
    print("rows            %d" % len(rows))
    print("moved           %d" % len(moved))
    print("unresolved      %d" % len(unresolved))
    print("size_mismatch   %d" % len(mismatch))
    print("beside_folder   %d" % len(beside))
    print("files_total     %d" % total)
    print("bytes_total     %d" % byt)
    if not quiet:
        for d in unresolved[:20]:
            print("  UNRESOLVED  %s" % d)
        for d, got, want in mismatch[:20]:
            print("  SIZE        %s  disk=%d journal=%d" % (d, got, want))
        for d in beside[:20]:
            print("  BESIDE      %s" % d)
    return 1 if (unresolved or mismatch or beside) else 0


if __name__ == "__main__":
    sys.exit(main())
