#!/usr/bin/env python3
"""Audit note invariants — the static gate for Ei-chan (eichan) notes.

Two modes.

DEFAULT (diagnostic / monograph notes): six hard gates.
  1. Epistemic Lattice Tags          -- at least two distinct status labels used
  2. Anti-Manufacturing Grounding    -- [observed] or [unknown] present: gaps are named, not filled
  3. Mathize Units & Equation Closure-- numbers carry units, and at least one equation or LaTeX block
  4. Better Notes Relational Links   -- depends_on / contradicts / refines / implements / precedes / child_of
  5. Anti-Pointer Inline Evidence    -- at least one fenced block (code, config, log, verbatim structure)
  6. Deterministic IF-THEN Playbook  -- a conditional action tree

--pointer ("what this pointer stands for" notes): the six above plus seven more.
  P1 Section spine       -- verdict, coverage map, concept ledger, claims, unknowns, appendix all present
  P2 Coverage map table  -- per-part rows, not a prose promise
  P3 Concept ledger      -- at least five defined rows
  P4 No locators in body -- no page references, timestamps or attribution phrases before the appendix
  P5 No quotation blocks -- no block-quoted source text in the body
  P6 Appendix last       -- the sources appendix exists and closes the note
  P7 Unknowns actionable -- each unknown names the missing item and the probe that would settle it

Advisories never fail a run: the depth floor, and the share of sections carrying a label.

Labels are accepted as [observed] or (observed), any case, and with a suffix such as
[UNKNOWN / UNVERIFIED], because both notations are in use in the estate.

usage:
    python audit_note_invariants.py <note.md> [more.md ...]
    python audit_note_invariants.py <directory>            # every *.md directly inside
    python audit_note_invariants.py <path> --pointer
    python audit_note_invariants.py <path> --json

Exit 0 only when every gate passes on every file.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TAG_NAMES = [
    "observed", "inferred", "assumed", "hypothesis", "background",
    "validated model", "operational rule", "speculative", "unknown",
]
TAG_RE = re.compile(
    r"[\[(]\s*(" + "|".join(re.escape(n) for n in sorted(TAG_NAMES, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)
UNITS = re.compile(
    r"\b(?:ms|milliseconds?|us|µs|ns|s|seconds?|minutes?|hours?|req(?:uest)?s?(?:/s|/sec)?"
    r"|rps|rpm|qps|USD|INR|EUR|GB|MB|KB|TB|MiB|%|ppm|bps|Hz|kHz|MHz|GHz"
    r"|dimensionless|bytes?|tokens?|seats?|learners?|keys?/s)\b"
)
RELATIONS = ["depends_on", "contradicts", "refines", "implements", "precedes", "child_of", "parent_of"]
IF_THEN = re.compile(r"\bIF\b[^\n]{0,200}?\bTHEN\b", re.IGNORECASE)
DEPTH_FLOOR = 20_000
DENSITY_FLOOR = 0.70

LOCATOR_PATTERNS = [
    (r"\b(?:p\.|pp\.)\s*\d", "page reference"),
    (r"\b(?:page|pages)\s+\d", "page reference"),
    (r"\b\d{1,2}:\d{2}(?::\d{2})?\b", "timestamp"),
    (r"\baccording to\b", "attribution phrase"),
    (r"\bas (?:stated|written|described) in the (?:document|pointer|source)\b", "attribution phrase"),
    (r"\bquoted (?:in|from)\b", "attribution phrase"),
]

# --share: anything that would identify a source, a party or a machine if the note were forwarded.
SHARE_ALLOW = {"@args", "$args", "@@", "@{}"}  # PowerShell splats and splatting literals

SHARE_PATTERNS = [
    (r"\b[A-Za-z]:[/\\]", "absolute path"),
    (r"(?<![\w])/(?:Users|home)/[\w.-]+", "absolute path"),
    (r"\\\\[A-Za-z0-9._-]+\\", "UNC path"),
    (r"\bhttps?://\S+", "URL"),
    (r"\bwww\.\S+", "URL"),
    (r"\b[\w.+-]+@[\w-]+\.[\w.]{2,}\b", "email address"),
    (r"\b(?:Dropbox|OneDrive|Google Drive)\b", "storage service name"),
    (r"\b\w+\.(?:pptx?|docx?|xlsx?|pdf|mp4|mov|mkv|wav|mp3|m4a|zip|7z|csv|jsonl|json)\b",
     "file name with extension"),
    (r"\b[0-9a-f]{32,}\b", "content hash"),
    (r"(?<![\w.])@[A-Za-z0-9_]{2,}", "handle"),
]


# ---------------------------------------------------------------- helpers

def split_appendix(text: str) -> tuple[str, str]:
    m = re.search(r"^#{1,4}\s*appendix\b.*$", text, re.IGNORECASE | re.MULTILINE)
    if not m:
        return text, ""
    return text[:m.start()], text[m.start():]


def section_body(text: str, pattern: str) -> str:
    """Body of the first heading whose title matches `pattern`, up to the next heading of the same level."""
    m = re.search(rf"^(#{{1,4}})\s*[^\n]*(?:{pattern})[^\n]*$", text, re.IGNORECASE | re.MULTILINE)
    if not m:
        return ""
    level = len(m.group(1))
    rest = text[m.end():]
    nxt = re.search(rf"^#{{1,{level}}}\s", rest, re.MULTILINE)
    return rest[:nxt.start()] if nxt else rest


def table_rows(block: str) -> list[list[str]]:
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        if re.fullmatch(r"\|[\s|:-]+\|", line):
            continue
        rows.append([c.strip() for c in line.strip("|").split("|")])
    return rows[1:] if rows else []          # drop the header row


def audit_text(name: str, text: str, size: int, pointer: bool = False, share: bool = False) -> dict:
    gates: dict[str, bool] = {}
    detail: dict[str, list] = {}

    found_tags = sorted({m.group(1).lower() for m in TAG_RE.finditer(text)})
    gates["Epistemic Lattice Tags"] = len(found_tags) >= 2

    gates["Anti-Manufacturing Grounding"] = bool({"observed", "unknown"} & set(found_tags))

    has_math = "$$" in text or text.count("$") >= 2
    units_ok = bool(UNITS.search(text)) and has_math
    if pointer:
        # A pointer with no quantitative content is not a defect; silence about it would be.
        units_ok = units_ok or bool(re.search(r"no quantitative (model|content|claims|material)", text, re.I))
    gates["Mathize Units & Equation Closure"] = units_ok

    gates["Better Notes Relational Links"] = any(r in text for r in RELATIONS)

    gates["Anti-Pointer Inline Evidence"] = text.count("```") >= 2

    if_then_ok = bool(IF_THEN.search(text)) or ("IF [" in text and "] THEN [" in text)
    if pointer:
        # Same principle: name the absence rather than pretend an action tree exists.
        if_then_ok = if_then_ok or bool(re.search(r"no (operational )?(runbook|procedure|action tree)", text, re.I))
    gates["Deterministic IF-THEN Playbook"] = if_then_ok

    body, appendix = split_appendix(text) if (pointer or share) else (text, "")

    if share:
        leaks = []
        for pat, label in SHARE_PATTERNS:
            for m in re.finditer(pat, text, re.IGNORECASE):
                # A token inside backticks is code, not an identity: PowerShell's @args splat is not a handle.
                if m.start() > 0 and text[m.start() - 1] == "`":
                    continue
                if m.group(0).strip().lower() in SHARE_ALLOW:
                    continue
                leaks.append(f"{label}: {m.group(0)[:60]}")
        declared_internal = bool(re.search(r"(?im)^share:\s*internal-only", text))
        gates["S1 No identifying artefacts"] = not leaks or declared_internal
        if declared_internal:
            detail["internal_only"] = "declared in frontmatter: share: internal-only"
        if leaks:
            detail["S1 leaks"] = leaks[:8]

        # The provenance block starts a line ("Provenance:", "**Provenance**", "## Provenance").
        # A "provenance" word inside a frontmatter tag is not a provenance line.
        prov = re.search(r"(?im)^[\s*_>#]*provenance\b[^\n]*(?:\n[^\n]*){0,12}", text)
        prov_text = prov.group(0) if prov else ""
        has_reference = bool(re.search(r"\bPR-[0-9A-F]{4}\b", prov_text)
                             or re.search(r"\{\{[PSUI]:[A-Za-z0-9_\-=]+\}\}", prov_text))
        has_standing = bool(re.search(r"first-hand|published|informal|inference", prov_text, re.IGNORECASE))
        gates["S2 Provenance line with standing and a sealed reference"] = bool(prov_text) and has_reference and has_standing
        if not (has_reference and has_standing):
            detail["S2 provenance"] = [f"reference={has_reference}", f"standing_words={has_standing}"]

        app_leaks = [f"{label}: {m.group(0)[:60]}" for pat, label in SHARE_PATTERNS
                     for m in re.finditer(pat, appendix, re.IGNORECASE)] if appendix else ["no appendix"]
        gates["S3 Appendix present and identity-free"] = (bool(appendix) and not app_leaks) or declared_internal
        if app_leaks:
            detail["S3 appendix"] = app_leaks[:5]

    if pointer:
        core = {
            "verdict": r"\bverdict\b",
            "coverage map": r"\bcoverage map\b",
            "concept ledger": r"\bconcept ledger\b|\bglossary\b",
            "claims and evidence": r"\bclaims and evidence\b",
            "unknowns": r"\bunknowns?\b|\bunverified\b|\blimitations\b",
            "intended use": r"\bintended use\b|\bmisreading",
        }
        missing = [k for k, pat in core.items() if not re.search(pat, text, re.IGNORECASE)]
        if not appendix:
            missing.append("appendix")
        gates["P1 Section spine"] = not missing
        if missing:
            detail["P1 missing"] = missing

        cov_rows = table_rows(section_body(text, r"coverage"))
        gates["P2 Coverage map table"] = bool(cov_rows) and len(cov_rows[0]) >= 4
        detail["P2 coverage rows"] = [len(cov_rows)]

        ledger = table_rows(section_body(text, r"concept ledger|glossary"))
        defined = [r for r in ledger if len(r) >= 3 and len(" ".join(r).strip(" -")) > 25]
        gates["P3 Concept ledger"] = len(defined) >= 5
        detail["P3 defined rows"] = [len(defined)]

        hits = []
        for pat, label in LOCATOR_PATTERNS:
            for m in re.finditer(pat, body, re.IGNORECASE):
                hits.append(f"{label}: {m.group(0)}")
        gates["P4 No locators in body"] = not hits
        if hits:
            detail["P4 hits"] = hits[:8]

        quotes = [ln for ln in body.splitlines() if re.match(r"^\s{0,3}>\s+\S", ln)]
        gates["P5 No quotation blocks"] = not quotes
        if quotes:
            detail["P5 quote lines"] = [q.strip()[:60] for q in quotes[:5]]

        heads = list(re.finditer(r"^#{1,4}\s*(.+)$", text, re.MULTILINE))
        gates["P6 Appendix last"] = bool(appendix) and bool(
            heads and re.match(r"appendix", heads[-1].group(1), re.IGNORECASE))

        unk_rows = table_rows(section_body(text, r"unknowns?|unverified|limitations"))
        actionable = [r for r in unk_rows if len(r) >= 2 and len(" ".join(r).strip()) > 30]
        gates["P7 Unknowns actionable"] = bool(actionable) or bool(
            re.search(r"no unresolved unknowns", text, re.IGNORECASE))
        detail["P7 unknown rows"] = [len(actionable)]

    words = len(text.split())
    sections = [s for s in re.split(r"\n(?=#{2,4}\s)", text) if s.strip()]
    labelled = sum(1 for s in sections if TAG_RE.search(s))
    density = labelled / len(sections) if sections else 0.0

    return {
        "file": name,
        "bytes": size,
        "words": words,
        "tags_found": found_tags,
        "gates": gates,
        "detail": detail,
        "passed": all(gates.values()),
        "advisories": {
            "depth_floor_ok": size >= DEPTH_FLOOR,
            "labelled_sections": round(density, 4),
            "density_floor_ok": density >= DENSITY_FLOOR,
        },
    }


def collect(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            out.extend(sorted(p.glob("*.md")))
        else:
            out.append(p)
    return out


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    pointer = "--pointer" in argv
    share = "--share" in argv
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2

    targets = collect(args)
    if not targets:
        print("ERROR: no .md files matched")
        return 1

    results, ok = [], True
    for path in targets:
        if not path.exists():
            print(f"ERROR: file not found: {path}")
            ok = False
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        res = audit_text(path.name, text, path.stat().st_size, pointer=pointer, share=share)
        ok = ok and res["passed"]
        results.append(res)

    if as_json:
        print(json.dumps({"ok": ok, "pointer_mode": pointer, "share_mode": share, "results": results}, indent=2))
        return 0 if ok else 1

    for res in results:
        print("=" * 62)
        title = "SHARE AUDIT" if share else ("POINTER AUDIT" if pointer else "INVARIANT AUDIT")
        print(f"{title}: {res['file']}  ({res['bytes']} bytes, {res['words']} words)")
        print("=" * 62)
        for gate, passed in res["gates"].items():
            print(f"[{'PASS' if passed else 'FAIL'}] {gate}")
        for key, val in res["detail"].items():
            print(f"       {key}: {val}")
        adv = res["advisories"]
        print("-" * 62)
        print(f"[{'ok  ' if adv['depth_floor_ok'] else 'thin'}] depth floor >= {DEPTH_FLOOR} bytes")
        print(f"[{'ok  ' if adv['density_floor_ok'] else 'low '}] labelled sections {adv['labelled_sections']} "
              f"(floor {DENSITY_FLOOR}, advisory)")
        print(f"RESULT: {'ALL INVARIANTS SATISFIED' if res['passed'] else 'VERIFICATION FAILED'}")
    if len(results) > 1:
        print("=" * 62)
        print(f"BATCH: {sum(1 for r in results if r['passed'])}/{len(results)} passed")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
