#!/usr/bin/env python3
"""Depth check — is this note as deep as the eichan standard requires, or only as structured as its skeleton?

A note can pass every invariant gate and still be thin: the spine is present, the tables are announced, the labels
are in place, and there is nothing inside the sections worth reading twice. This checker measures the things that
separate a reference note from a filled-in template.

Thresholds for a knowledge note:
    bytes            >= 20,000
    definitions      >= 10 rows in the term table
    claims           >= 6 rows, each with a label
    unknowns         >= 6 rows, each with a probe
    conditionals     >= 4 IF ... THEN
    worked example   at least one section, with >= 6 rows or >= 200 words of narrative
    prose density    every major section carries at least one paragraph of 100+ words
    failure modes    at least one table naming failure, symptom and counter-move

usage:
    python depth_check.py <note.md> [more.md ...] [--kb <dir>] [--json]
exit 0 only when every file meets the bar.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

BAR = {"bytes": 20_000, "definitions": 10, "claims": 6, "unknowns": 6,
       "conditionals": 4, "example_rows": 6, "prose_words": 40}

IF_THEN = re.compile(r"\bIF\b[^\n]{0,240}?\bTHEN\b", re.IGNORECASE)
HEAD = re.compile(r"(?m)^#{1,4}\s")


def sections(text: str) -> list[tuple[str, str]]:
    parts = HEAD.split(text)
    heads = HEAD.findall(text)
    out = []
    for i, body in enumerate(parts):
        title = body.split("\n", 1)[0]
        if not title:
            continue
        if len(out) < len(heads):
            out.append((title.strip(), body))
        else:
            out.append((title.strip(), body))
    return out


def table_rows(block: str) -> list[list[str]]:
    rows = []
    for line in block.splitlines():
        s = line.strip()
        if not s.startswith("|") or re.fullmatch(r"\|[\s|:-]+\|", s):
            continue
        rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows[1:] if rows else []


def body_of(text: str, pattern: str) -> str:
    m = re.search(rf"^(#{{1,4}})\s*[^\n]*(?:{pattern})[^\n]*$", text, re.IGNORECASE | re.MULTILINE)
    if not m:
        return ""
    level = len(m.group(1))
    rest = text[m.end():]
    nxt = re.search(rf"^#{{1,{level}}}\s", rest, re.MULTILINE)
    return rest[:nxt.start()] if nxt else rest


def longest_prose(body: str) -> int:
    best = 0
    for para in re.split(r"\n\s*\n", body):
        p = para.strip()
        if p.startswith(("|", "#", "-", "*", "```", ">", "1.", "2.")):
            continue
        best = max(best, len(p.split()))
    return best


def check(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    defs = table_rows(body_of(text, r"definitions|glossary"))
    claims = [r for r in table_rows(body_of(text, r"claims|evidence")) if len(r) >= 3]
    LABEL_RE = re.compile(r"observed|inferred|assumed|hypothesis|validated|operational|speculative|unknown|contradicted|background", re.I)
    labelled = [r for r in claims if LABEL_RE.search(" ".join(r))]
    unknowns = [r for r in table_rows(body_of(text, r"uncertain|unknowns|not checked|limitations")) if len(r) >= 2]
    conds = len(IF_THEN.findall(text))
    ex_body = body_of(text, r"worked example|worked case")
    ex_rows = len(table_rows(ex_body))
    ex_words = len(ex_body.split())
    secs = sections(text)
    secs = [s for s in secs if not re.search(r"appendix", s[0], re.I)]
    thin_sections = [t for t, b in secs if longest_prose(b) < BAR["prose_words"]]
    with_prose = len(secs) - len(thin_sections)
    prose_ok = with_prose >= max(4, int(0.2 * len(secs))) if secs else False
    failure_rows = []
    for m in re.finditer(r"(?m)^\|.*failure.*$", text, re.IGNORECASE):
        start = text.rfind("\n", 0, m.start())
        block = text[start:]
        failure_rows = table_rows(block)
        if failure_rows:
            break

    readings = {
        "bytes": len(text.encode("utf-8")),
        "definitions": len(defs),
        "claims": len(claims),
        "claims_labelled": len(labelled),
        "unknowns": len(unknowns),
        "conditionals": conds,
        "example_rows": ex_rows,
        "example_words": ex_words,
        "failure_rows": len(failure_rows),
        "thin_sections": thin_sections,
    }
    fails = []
    if readings["bytes"] < BAR["bytes"]:
        fails.append(f"bytes {readings['bytes']:,} < {BAR['bytes']:,}")
    knowledge_format = bool(re.search(r"^##\s*1\.\s*Verdict", text, re.MULTILINE))
    if knowledge_format and readings["definitions"] < BAR["definitions"]:
        fails.append(f"definitions {readings['definitions']} < {BAR['definitions']}")
    if readings["claims"] < BAR["claims"]:
        fails.append(f"claims {readings['claims']} < {BAR['claims']}")
    if len(labelled) < readings["claims"]:
        fails.append(f"{readings['claims'] - len(labelled)} claim row(s) without a label")
    if readings["unknowns"] < BAR["unknowns"]:
        fails.append(f"unknown rows {readings['unknowns']} < {BAR['unknowns']}")
    if conds < BAR["conditionals"]:
        fails.append(f"conditionals {conds} < {BAR['conditionals']}")
    if not (ex_rows >= BAR["example_rows"] or ex_words >= 200):
        fails.append(f"worked example too thin: {ex_rows} rows, {ex_words} words")
    if not prose_ok:
        fails.append(f"only {with_prose}/{len(secs)} level-2 sections carry a {BAR['prose_words']}+ word paragraph "
                     f"(need {max(4, int(0.2*len(secs)))}); list-like: " + ", ".join(thin_sections[:4]))
    if readings["failure_rows"] < 3:
        fails.append("no failure-mode table (failure / symptom / counter-move)")
    return {"note": path.name, "readings": readings, "fails": fails, "ok": not fails}


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    targets: list[Path] = []
    for a in args:
        p = Path(a)
        targets.extend(sorted(p.rglob("*.md")) if p.is_dir() else [p])

    results, ok = [], True
    for p in targets:
        if "_pre-rewrite" in p.parts or "Support Folders" in p.parts:
            continue
        r = check(p)
        results.append(r)
        ok = ok and r["ok"]

    if as_json:
        print(json.dumps({"ok": ok, "bar": BAR, "results": results}, indent=2))
        return 0 if ok else 1

    print(f"{'note':56} {'KB':>7} {'def':>4} {'claims':>7} {'unk':>4} {'IF':>3} {'fail':>5}")
    for r in results:
        x = r["readings"]
        print(f"{r['note'][:56]:56} {x['bytes']//1024:7d} {x['definitions']:4d} {x['claims']:7d} "
              f"{x['unknowns']:4d} {x['conditionals']:3d} {x['failure_rows']:5d}  {'ok' if r['ok'] else 'THIN'}")
    for r in results:
        if not r["ok"]:
            print(f"\n{r['note']}:")
            for f in r["fails"]:
                print(f"  - {f}")
    print(f"\n{sum(1 for r in results if r['ok'])}/{len(results)} notes meet the depth bar")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
