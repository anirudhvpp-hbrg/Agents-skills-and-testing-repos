#!/usr/bin/env python3
"""check_anchors.py - does every path:line anchor in the document still point at a real line?

    python check_anchors.py --repo <repo root> --doc <the .md file>

The gate checks that an OBSERVED claim *has* an anchor. This checks that the anchor is real:
the file exists and the cited line is inside it. It does not judge whether the line supports the
claim - that is a read, not a check - so it prints the line text for each anchor to make that read
cheap.

Why it exists: line numbers supplied by a sub-agent reader drift by a few lines even when the claim
is true, and a document full of off-by-three anchors looks exactly like a document full of invented
ones. Resolve them all, then fix the numbers you cite.

Stdlib only. Exits 1 if any anchor names a missing file or a line past the end.
"""
import argparse
import os
import re
import sys

EXT = r"pyi|py|tsx|mjs|jsx|ts|js|proto|toml|json|ya?ml|java|swift|ps1|sql|go|rs|rb|cs|kt|ini|cfg|sh|md|txt|tex|example"
ANCHOR = re.compile(rf"(?<![\w/.:-])((?:[\w.@+-]+/)*[\w.@+-]+\.(?:{EXT}))(?::(\d+))?")
FENCE = re.compile(r"^\s*(```|~~~)")


def doc_lines(path):
    """Yield (line_no, text) outside fenced blocks - gate output in a fence is not an anchor."""
    inside = False
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for i, line in enumerate(fh, 1):
            if FENCE.match(line):
                inside = not inside
                continue
            if not inside:
                yield i, line.rstrip("\n")


def top_dirs(repo):
    try:
        return [d for d in os.listdir(repo) if os.path.isdir(os.path.join(repo, d))]
    except OSError:
        return []


def resolve(repo, rel, tops):
    """Anchors are written repo-relative, but often relative to the main package instead."""
    candidates = [os.path.join(repo, rel)]
    for top in tops:
        candidates.append(os.path.join(repo, top, rel))
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--doc", required=True)
    ap.add_argument("--context", type=int, default=110, help="characters of the resolved line to print")
    ap.add_argument("--quiet", action="store_true", help="only report problems")
    a = ap.parse_args()

    repo = os.path.abspath(a.repo)
    tops = top_dirs(repo)
    seen = {}
    for no, line in doc_lines(a.doc):
        if "://" in line:
            line = re.sub(r"\w+://\S+", " ", line)
        for m in ANCHOR.finditer(line):
            rel, ln = m.group(1), m.group(2)
            seen.setdefault((rel, int(ln) if ln else None), []).append(no)

    ok = missing = oor = bare = 0
    problems = []
    for (rel, ln), doc_lines_hit in sorted(seen.items(), key=lambda kv: (kv[0][0], kv[0][1] or 0)):
        path = resolve(repo, rel, tops)
        if path is None:
            missing += 1
            problems.append(f"FILE_MISSING  {rel}  (doc line {doc_lines_hit[0]})")
            continue
        if ln is None:
            bare += 1
            if not a.quiet:
                print(f"OK(path)      {rel}")
            continue
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                lines = fh.readlines()
        except OSError as exc:
            missing += 1
            problems.append(f"UNREADABLE    {rel}  ({exc})")
            continue
        if ln < 1 or ln > len(lines):
            oor += 1
            problems.append(f"LINE_OOR      {rel}:{ln}  file has {len(lines)} lines")
            continue
        ok += 1
        if not a.quiet:
            text = lines[ln - 1].strip().replace("\n", " ")
            print(f"OK            {rel}:{ln}  {text[:a.context]}")

    for p in problems:
        print(p)
    total = ok + missing + oor + bare
    print(f"\nanchors={total} resolved={ok} path_only={bare} missing_file={missing} line_out_of_range={oor}")
    if missing or oor:
        print("Fix: grep the symbol yourself and cite the line you found, or drop the claim.")
        return 1
    print("Every cited line exists. Read the printed text and confirm each supports its claim.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
