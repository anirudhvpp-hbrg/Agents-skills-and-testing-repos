#!/usr/bin/env python3
"""Rewrite check — did a rewrite preserve the substance, and did it invent anything?

Compares an original note with its rewrite on the things that matter when a note is rewritten rather than
written:

  loss        a number, percentage or decimal from the original that no longer appears  -> FAIL
  invention   a number that appears only in the rewrite and is not structural           -> FAIL (review)
  quotation   block-quoted source lines in the rewrite                                  -> FAIL
  identity    absolute paths, URLs or file names with extensions in the rewrite          -> FAIL
  thinning    rewrite under 60% of the original's size                                  -> FAIL
  gates       the eichan audit on the rewrite                                           -> reported

Small integers (1-12) and years are treated as structural and are not reported as inventions.

usage:
    python rewrite_check.py <original.md> <rewrite.md> [--json]
exit 0 only when nothing failed.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:[,\d]{0,12})(?:\.\d+)?)(?:\s?%)?")
IDENT = [
    (r"\b[A-Za-z]:[/\\]", "absolute path"),
    (r"(?<![\w])/(?:Users|home)/[\w.-]+", "absolute path"),
    (r"\bhttps?://\S+", "URL"),
    (r"\b\w+\.(?:pptx?|docx?|xlsx?|pdf|mp4|mov|mkv|wav|mp3|m4a|zip|7z|csv|jsonl|json|html?)\b",
     "file name with extension"),
]
STRUCTURAL_MAX = 12
YEARS = range(1900, 2100)


MONTHS = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"


def normalise(text: str) -> str:
    """Remove things that are locators or identity rather than substance: ISO dates, month-day phrases,
    numbered headings, and long digit ids (post ids, hashes)."""
    t = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", text)
    t = re.sub(rf"\b{MONTHS}\s+\d{{1,2}}(?:,\s*\d{{4}})?", " ", t)
    t = re.sub(r"(?m)^\s*#{1,6}\s*\d+(?:\.\d+)*\.?\s", " ", t)
    t = re.sub(r"\b\d{13,}\b", " ", t)
    return t


def numbers(text: str) -> list[str]:
    out = []
    for m in NUM.finditer(normalise(text)):
        raw = m.group(1).replace(",", "")
        try:
            val = float(raw)
        except ValueError:
            continue
        if val.is_integer() and (val <= STRUCTURAL_MAX or int(val) in YEARS):
            continue
        out.append(m.group(1))
    return out


def strip_examples(text: str) -> str:
    """Drop worked-example sections and fenced blocks tagged example: those are constructed by rule."""
    keep, skip, in_fence, fence_tag = [], False, False, ""
    for line in text.splitlines():
        if line.startswith("```"):
            if not in_fence:
                fence_tag = line.strip("` ").lower()
                in_fence = True
            else:
                in_fence = False
            keep.append(line)
            continue
        if in_fence:
            if not fence_tag.startswith("example"):
                keep.append(line)
            continue
        if re.match(r"^#{1,4}\s", line):
            skip = bool(re.search(r"worked example|constructed|illustrative", line, re.IGNORECASE))
            keep.append(line)
            continue
        if not skip:
            keep.append(line)
    return "\n".join(keep)


def check(orig_path: Path, new_path: Path) -> dict:
    orig = orig_path.read_text(encoding="utf-8", errors="replace")
    new = new_path.read_text(encoding="utf-8", errors="replace")
    res = {"original": str(orig_path), "rewrite": str(new_path), "failures": [], "notes": []}

    # A section headed worked example / constructed / illustrative is exempt from both the loss and the
    # invention check, so strip it from both sides. Stripping only the rewrite reports every number that
    # legitimately lives in a worked example as lost.
    orig_nums, new_nums = numbers(strip_examples(orig)), numbers(strip_examples(new))
    new_norm = {n.replace(",", "") for n in new_nums}
    lost = [n for n in orig_nums if n.replace(",", "") not in new_norm]
    if lost:
        res["failures"].append(f"{len(lost)} number(s) lost: {lost[:10]}")

    orig_set = {n.replace(",", "") for n in orig_nums}
    added = [n for n in new_nums if n.replace(",", "") not in orig_set]
    if added:
        res["failures"].append(f"{len(added)} number(s) introduced: {added[:10]}")

    quotes = [ln for ln in new.splitlines() if re.match(r"^\s{0,3}>\s+\S", ln)]
    if quotes:
        res["failures"].append(f"{len(quotes)} block-quoted line(s) in the rewrite")

    idents = []
    for pat, label in IDENT:
        for m in re.finditer(pat, new, re.IGNORECASE):
            idents.append(f"{label}: {m.group(0)[:60]}")
    if idents:
        res["failures"].append(f"{len(idents)} identity leak(s): {idents[:6]}")

    if len(orig) and len(new) < 0.60 * len(orig):
        res["failures"].append(f"thinned: {len(new)} bytes against {len(orig)} original")

    proc = subprocess.run([sys.executable, str(HERE / "audit_note_invariants.py"), str(new_path)],
                          capture_output=True, text=True)
    fails = [ln.split("] ", 1)[1] for ln in proc.stdout.splitlines() if ln.startswith("[FAIL]")]
    res["gates_failing"] = fails
    res["gates_passing"] = proc.returncode == 0
    res["bytes"] = {"original": len(orig), "rewrite": len(new)}
    return res


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    if len(args) < 2:
        print(__doc__)
        return 2
    res = check(Path(args[0]), Path(args[1]))
    if as_json:
        print(json.dumps(res, indent=2))
    else:
        print(f"REWRITE CHECK: {Path(args[0]).name}")
        print(f"  bytes: {res['bytes']['original']:,} -> {res['bytes']['rewrite']:,}")
        print(f"  gates passing: {'yes' if res['gates_passing'] else 'no'} "
              f"({len(res['gates_failing'])} failing)")
        for f in res["gates_failing"]:
            print(f"    - {f}")
        if res["failures"]:
            print("  FAILURES:")
            for f in res["failures"]:
                print(f"    * {f}")
        else:
            print("  no loss, no invention, no quotation, no identity leak, no thinning")
    return 0 if not res["failures"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
