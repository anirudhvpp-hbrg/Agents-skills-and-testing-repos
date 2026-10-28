#!/usr/bin/env python3
"""Skill review — read the observation log and the current state of the notes, then propose refinements.

This is the "what do you observe, and how do we make this more capable" loop, run as code rather than as a
feeling. It reads:

  <kb>/logs/observations.jsonl     what MITRA has noticed while working
  <kb>/notes/**/*.md               the notes as they actually are, audited
  <kb>/registers/*.sources.json    which notes have a register

and writes <kb>/index/REFINEMENTS.md: each proposal carries a trigger that fired, the change, the expected
effect, and how to measure whether it worked. Nothing is applied. A proposal is a candidate, not a decision.

usage:
    python skill_review.py [--kb <path>] [--limit N] [--json]
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

KB_DEFAULT = Path(os.environ.get("MITRA_KB") or
                  "C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base")
HERE = Path(__file__).resolve().parent
HEAD = re.compile(r"^\s{0,3}#{1,6}\s")
FENCE = re.compile(r"^\s{0,3}```")
TABLE = re.compile(r"^\s*\|")
RULE = re.compile(r"^\s{0,3}(?:-{3,}|\*{3,}|_{3,})\s*$")
BULLET = re.compile(r"^\s{0,3}(?:[-*+]\s|\d+\.\s)")
TOKEN = re.compile(r"\{\{[PSUI]:[A-Za-z0-9_\-=]+\}\}")


def load_audit():
    spec = importlib.util.spec_from_file_location("eichan_audit", HERE / "audit_note_invariants.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def prose(line: str) -> bool:
    s = line.strip()
    if not s or RULE.match(s) or HEAD.match(s) or FENCE.match(s) or TABLE.match(s):
        return False
    return len(BULLET.sub("", s)) >= 40


def skip(lines: list[str], i: int, step: int):
    while 0 <= i < len(lines):
        if not lines[i].strip() or RULE.match(lines[i]):
            i += step
            continue
        return i
    return None


def scaffold_binding(text: str) -> tuple[int, int]:
    """(scaffolds, those with no prose before or none after)."""
    lines = text.splitlines()
    total = bad = 0
    i = 0
    while i < len(lines):
        if FENCE.match(lines[i]):
            j = i + 1
            while j < len(lines) and not FENCE.match(lines[j]):
                j += 1
            total += 1
            k, k2 = skip(lines, i - 1, -1), skip(lines, j + 1, +1)
            if not (k is not None and prose(lines[k])) or not (k2 is not None and prose(lines[k2])):
                bad += 1
            i = j + 1
            continue
        if TABLE.match(lines[i]):
            j = i
            while j + 1 < len(lines) and TABLE.match(lines[j + 1]):
                j += 1
            total += 1
            k, k2 = skip(lines, i - 1, -1), skip(lines, j + 1, +1)
            if not (k is not None and prose(lines[k])) or not (k2 is not None and prose(lines[k2])):
                bad += 1
            i = j + 1
            continue
        i += 1
    return total, bad


def observations(kb: Path) -> list[dict]:
    p = kb / "logs" / "observations.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    kb = Path(args[0]) if args else KB_DEFAULT
    notes = sorted((kb / "Final Notes").rglob("*.md"))
    regs = {p.stem.replace(".sources", "") for p in (kb / "registers").glob("*.sources.json")} \
        if (kb / "registers").exists() else set()
    obs = observations(kb)

    audit = load_audit()
    stats = {"notes": len(notes), "pass_default": 0, "fail": 0, "unregistered": [],
             "scaffolds": 0, "unbound": 0, "no_ref": 0, "labels_low": []}
    for p in notes:
        text = p.read_text(encoding="utf-8", errors="replace")
        res = audit.audit_text(p.name, text, p.stat().st_size)
        if res["passed"]:
            stats["pass_default"] += 1
        else:
            stats["fail"] += 1
        if TOKEN.search(text) and p.stem not in regs:
            stats["unregistered"].append(p.stem)
        if not TOKEN.search(text):
            stats["no_ref"] += 1
        total, bad = scaffold_binding(text)
        stats["scaffolds"] += total
        stats["unbound"] += bad
        if res["advisories"]["labelled_sections"] < 0.4:
            stats["labels_low"].append(p.stem)

    kinds = Counter(o["kind"] for o in obs)
    areas = Counter(o["area"] for o in obs)
    failure_areas = Counter(o["area"] for o in obs if o["kind"] == "failure")
    last_obs = obs[-1]["ts"][:10] if obs else None
    stale_days = (date.today() - date.fromisoformat(last_obs)).days if last_obs else None

    proposals = []

    def add(trigger, change, effect, measure, effort):
        proposals.append({"trigger": trigger, "change": change, "expected": effect,
                          "measure": measure, "effort": effort})

    fail_share = stats["fail"] / stats["notes"] if stats["notes"] else 0
    if fail_share > 0.5:
        add(f"{stats['fail']} of {stats['notes']} notes fail the six-gate audit ({fail_share:.0%})",
            "Batch retrofit: one pass per failing note adding labels, relations and an IF-THEN, newest first.",
            "Compliance becomes a property of the corpus, not of new notes only.",
            "Re-run skill_review.py; fail_share under 20%.", "M")

    if stats["unregistered"]:
        add(f"{len(stats['unregistered'])} notes cite sealed references with no register",
            "new_note.py already initialises the register; add a gate that fails a note whose tokens resolve to "
            "nothing, and run it in the same command as the share gate.",
            "No note can ship a citation that cannot be resolved later.",
            "Zero unregistered references in three consecutive reviews.", "S")

    if stats["scaffolds"] and stats["unbound"] / stats["scaffolds"] > 0.25:
        add(f"{stats['unbound']} of {stats['scaffolds']} scaffolds ({stats['unbound']/stats['scaffolds']:.0%}) "
            "have no prose sentence before and after",
            "Promote the scaffold-to-prose binding invariant to a hard gate in both modes (the depth floor "
            "currently rewards tables because they add bytes cheaply).",
            "Kills the wall-of-table note that passes every other gate.",
            "Re-measure the ratio; target under 10% on new notes.", "S")

    if stats["no_ref"] > stats["notes"] * 0.5:
        add(f"{stats['no_ref']} of {stats['notes']} notes cite no sealed reference at all",
            "Require a provenance line and at least one sealed reference or an explicit 'no source' statement "
            "in the share gate.",
            "Every note can be traced to what it rests on, or says plainly that it rests on nothing.",
            "Count of notes passing the share gate rises; zero notes with neither references nor a statement.", "S")

    if len(stats["labels_low"]) > stats["notes"] * 0.5:
        add(f"{len(stats['labels_low'])} notes label under 40% of their sections",
            "Redefine the density metric as the share of claim-carrying paragraphs that carry a label, "
            "then ship it as WARN and calibrate before promoting to FAIL.",
            "Enforces epistemic discipline without inventing a threshold nobody can meet.",
            "WARN pass rate measured on the archived corpus; promote only at zero false positives.", "M")

    for area, n in failure_areas.most_common(2):
        if n >= 3:
            add(f"{n} logged failures in area '{area}'",
                f"Write a gate or a template change for '{area}' rather than a reminder in prose.",
                "The failure stops recurring instead of being re-noticed.",
                "No new '{0}' failures for two review cycles.".format(area), "M")

    if stale_days is None:
        add("the observation log is empty", "Log one observation after every substantial task: a pattern, a "
            "failure or a correction, with the evidence that showed it.",
            "The refinement loop has data instead of recollection.", "At least five observations per week.", "S")
    elif stale_days > 14:
        add(f"no observation logged for {stale_days} days",
            "Make observability automatic: log at the end of any task that produced a note, a gate result or a "
            "correction from Anirudh.",
            "Trends become visible before they become expensive.",
            "Observation timestamp never more than 7 days old.", "S")

    if not proposals:
        add("no trigger fired", "Keep the current standard; the next refinement should come from a measured "
            "failure, not a preference.", "Avoids churn without evidence.",
            "Review again after 10 notes or 20 observations.", "S")

    proposals.sort(key=lambda p: {"S": 0, "M": 1, "L": 2}[p["effort"]])

    lines = ["# Refinement proposals", "",
             f"Generated {datetime.now().isoformat(timespec='seconds')} · {stats['notes']} notes · "
             f"{len(obs)} observations · {len(regs)} registers", "",
             "Each proposal is a candidate. Nothing here is applied without Anirudh's decision.", "",
             "## State", "",
             f"- notes: {stats['notes']}, passing the six-gate audit: {stats['pass_default']}, failing: {stats['fail']}",
             f"- scaffolds: {stats['scaffolds']}, without prose binding: {stats['unbound']}",
             f"- notes citing no sealed reference: {stats['no_ref']}",
             f"- notes citing references with no register: {len(stats['unregistered'])}",
             f"- observations: {len(obs)} {dict(kinds)} by kind, {dict(areas)} by area",
             f"- newest observation: {last_obs or 'none'}", "",
             "## Proposals", ""]
    for i, p in enumerate(proposals, 1):
        lines += [f"### {i}. {p['change'][:90]}{'…' if len(p['change']) > 90 else ''}", "",
                  f"**Trigger.** {p['trigger']}", "",
                  f"**Change.** {p['change']}", "",
                  f"**Expected effect.** {p['expected']}", "",
                  f"**How to measure.** {p['measure']}  ·  effort {p['effort']}", ""]
    outdir = kb / "index"
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir / "REFINEMENTS.md"
    out.write_text("\n".join(lines), encoding="utf-8")

    payload = {"kb": str(kb), "stats": {k: v for k, v in stats.items() if not isinstance(v, list)},
               "unregistered": stats["unregistered"][:10], "observations": len(obs),
               "proposals": proposals, "report": str(out)}
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"state: {stats['notes']} notes · {stats['pass_default']} passing · {stats['fail']} failing · "
              f"{stats['unbound']}/{stats['scaffolds']} scaffolds unbound · {len(obs)} observations")
        print(f"report: {out}")
        for i, p in enumerate(proposals, 1):
            print(f"{i}. [{p['effort']}] {p['change'][:110]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
