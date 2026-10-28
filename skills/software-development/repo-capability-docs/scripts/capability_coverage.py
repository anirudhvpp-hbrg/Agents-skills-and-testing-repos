#!/usr/bin/env python3
"""capability_coverage.py — compute the capability-replication coverage of a mode-B specification.

    python capability_coverage.py --doc <spec.md> [--section 0]

The document carries one coverage table whose rows are capabilities and whose last-but-one column is a
level: BUILDABLE (specified to L5 and testable), CONTRACT (interface known, implementation not
derivable), ABSENT (not in the document). The meter exists because "how much is documented" is the
question a buyer asks first, and a hand-tallied percentage is a claim, not a measurement.

Weighted score: BUILDABLE = 2, CONTRACT = 1, ABSENT = 0, over 2 x rows.

Exit 0 always; it is a reporter, not a gate. Stdlib only.
"""
import argparse
import os
import re

LEVELS = ("BUILDABLE", "CONTRACT", "ABSENT")
ROW = re.compile(r"^\|\s*(.{2,90}?)\s*\|(.+)\|\s*$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--doc", required=True)
    ap.add_argument("--section", type=int, default=0, help="section number holding the coverage table")
    a = ap.parse_args()

    blob = open(os.path.abspath(a.doc), encoding="utf-8", errors="ignore").read()
    marks = [(m.start(), int(m.group(1))) for m in re.finditer(r"(?m)^##\s+(\d+)\b", blob)]
    sec = ""
    for i, (pos, num) in enumerate(marks):
        if num == a.section:
            sec = blob[pos: marks[i + 1][0] if i + 1 < len(marks) else len(blob)]
    if not sec:
        print(f"no section {a.section} in {a.doc}")
        return 0

    rows = []
    for ln in sec.splitlines():
        if not ln.startswith("|"):
            continue
        m = ROW.match(ln)
        if not m:
            continue
        cells = [c.strip().strip("`").upper() for c in m.group(2).split("|")]
        level = next((c for c in cells if c in LEVELS), None)
        if level:
            rows.append((m.group(1).strip().strip("`"), level))

    if not rows:
        print("no capability rows found; each row needs a BUILDABLE/CONTRACT/ABSENT cell")
        return 0

    counts = {k: sum(1 for _, lv in rows if lv == k) for k in LEVELS}
    n = len(rows)
    score = counts["BUILDABLE"] * 2 + counts["CONTRACT"]
    print(f"document : {os.path.basename(a.doc)}")
    print(f"capabilities: {n}")
    for k in LEVELS:
        print(f"  {k:<9} {counts[k]:>3}  {100.0 * counts[k] / n:5.1f}%")
    print(f"buildable-or-contract: {counts['BUILDABLE'] + counts['CONTRACT']} "
          f"({100.0 * (counts['BUILDABLE'] + counts['CONTRACT']) / n:.1f}%)")
    print(f"weighted (2/1/0)     : {score}/{2 * n} = {100.0 * score / (2 * n):.1f}%")
    worst = [name for name, lv in rows if lv == "ABSENT"]
    if worst:
        print("absent: " + "; ".join(worst))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
