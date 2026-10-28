#!/usr/bin/env python3
"""Apply an exact-match rewrite list to a text or HTML file, verifiably.

Usage:
    python apply_rewrites.py rewrites.json

rewrites.json:
{
  "path": "C:/Users/me/Downloads/deck.html",
  "backup": true,
  "pairs": [
    ["old sentence exactly as it sits in the file", "new sentence"],
    ["a string that legitimately appears twice", "replacement", 2]
  ],
  "regex": [
    ["<b>([^<>]{2,60}?) &mdash; ([^<>]{2,60}?)</b>", "<b>\\1: \\2</b>"]
  ]
}

Behaviour:
  * every pair replaces ALL of its matches, but only if the file contains exactly
    the expected count (third element, default 1);
  * if any pair misses, nothing is written and the exit code is 1;
  * the original is copied to <stem>.pre-humanize<suffix> before editing;
  * for .html targets the remaining &mdash; count is printed so a punctuation
    sweep can be audited instead of assumed.
"""

import json
import re
import shutil
import sys
from pathlib import Path


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2

    spec = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    target = Path(spec["path"])
    draft = target.read_text(encoding="utf-8")

    failures, applied = [], []

    for item in spec.get("pairs", []):
        old, new = item[0], item[1]
        expected = item[2] if len(item) > 2 else 1
        found = draft.count(old)
        if found != expected:
            failures.append(f"expected {expected}, found {found}: {old[:90]!r}")
            continue
        draft = draft.replace(old, new)
        applied.append(old[:70])

    if failures:
        print("ABORTED, nothing written:")
        for f in failures:
            print("  -", f)
        return 1

    if spec.get("backup", True):
        bak = target.with_name(target.stem + ".pre-humanize" + target.suffix)
        shutil.copyfile(target, bak)
        print("backup:", bak)

    regex_applied = []
    for pattern, repl in spec.get("regex", []):
        draft, n = re.subn(pattern, repl, draft)
        regex_applied.append((pattern[:70], n))

    target.write_text(draft, encoding="utf-8")
    print(f"applied {len(applied)} pairs, {len(regex_applied)} regex rules -> {target}")
    for pattern, n in regex_applied:
        print(f"  regex {n:>3} matches: {pattern}")
    if target.suffix.lower() in (".html", ".htm"):
        print("remaining &mdash;:", draft.count("&mdash;"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
