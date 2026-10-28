#!/usr/bin/env python3
"""Observe — the running log of what MITRA notices while working.

An observation is one thing noticed in the work, not a task status. Three kinds matter:

  pattern     something that keeps happening ("every client note arrives with no source named")
  failure     something that broke, or nearly did, and why
  preference  a correction or habit of Anirudh's, stated or inferred from his reaction

Stored append-only as JSONL in <kb>/logs/observations.jsonl and rendered to OBSERVATIONS.md.
Never edited, only appended; a wrong entry is superseded by a later one that names it.

usage:
    python observe.py add "text" [--kind pattern|failure|preference|gate|cost]
                                [--area skill|output|gate|estate|process]
                                [--evidence "what showed it"] [--source "where"]
    python observe.py list [--kind K] [--area A] [--since YYYY-MM-DD] [--limit N]
    python observe.py summary [--days N]
    python observe.py render
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

KB_DEFAULT = Path("C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base")
LOG_DIR_NAME = "Support Folders/logs"   # notes at the root; support material below it


def log_dir(kb: Path | None = None) -> Path:
    kb = kb or Path(os.environ.get("MITRA_KB") or KB_DEFAULT)
    d = kb / LOG_DIR_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d


def load(kb: Path | None = None) -> list[dict]:
    p = log_dir(kb) / "observations.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def render(entries: list[dict], kb: Path | None = None) -> Path:
    d = log_dir(kb)
    lines = ["# Observations", "",
             f"Append-only. {len(entries)} entries, newest last. Each entry is one thing noticed while working — "
             "a recurring pattern, a failure, a correction from Anirudh, or a gate result worth remembering.", ""]
    by_month: dict[str, list[dict]] = {}
    for e in entries:
        by_month.setdefault(e["ts"][:7], []).append(e)
    for month in sorted(by_month):
        lines += [f"## {month}", ""]
        for e in by_month[month]:
            lines.append(f"- **{e['ts'][:16].replace('T', ' ')}** `{e['kind']}/{e['area']}` — {e['text']}")
            if e.get("evidence"):
                lines.append(f"  - evidence: {e['evidence']}")
            if e.get("source"):
                lines.append(f"  - source: {e['source']}")
        lines.append("")
    p = d / "OBSERVATIONS.md"
    p.write_text("\n".join(lines), encoding="utf-8")
    return p


def cmd_add(args) -> int:
    entries = load()
    entry = {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "kind": args.kind,
        "area": args.area,
        "text": args.text.strip(),
        "evidence": args.evidence or "",
        "source": args.source or "",
        "session": os.environ.get("MITRA_SESSION_ID", ""),
    }
    with open(log_dir() / "observations.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    entries.append(entry)
    render(entries)
    print(f"logged {entry['kind']}/{entry['area']}: {entry['text'][:90]}")
    print(f"total {len(entries)}")
    return 0


def cmd_list(args) -> int:
    entries = load()
    if args.kind:
        entries = [e for e in entries if e["kind"] == args.kind]
    if args.area:
        entries = [e for e in entries if e["area"] == args.area]
    if args.since:
        entries = [e for e in entries if e["ts"][:10] >= args.since]
    entries = entries[-args.limit:] if args.limit else entries
    for e in entries:
        print(f"{e['ts'][:16]} [{e['kind']}/{e['area']}] {e['text']}")
        if e.get("evidence"):
            print(f"    evidence: {e['evidence']}")
    print(f"--- {len(entries)} entries")
    return 0


def cmd_summary(args) -> int:
    entries = load()
    cutoff = (date.today() - timedelta(days=args.days)).isoformat() if args.days else ""
    recent = [e for e in entries if e["ts"][:10] >= cutoff] if cutoff else entries
    kinds = Counter(e["kind"] for e in recent)
    areas = Counter(e["area"] for e in recent)
    print(f"{len(recent)} observations" + (f" in the last {args.days} days" if args.days else " total"))
    print(f"  by kind: {dict(kinds)}")
    print(f"  by area: {dict(areas)}")
    if recent:
        last = recent[-1]["ts"][:10]
        print(f"  newest: {last}; oldest shown: {recent[0]['ts'][:10]}")
    return 0


def cmd_render(args) -> int:
    p = render(load())
    print(f"rendered {p}")
    return 0


def main(argv: list[str]) -> int:
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("add"); p.add_argument("text")
    p.add_argument("--kind", default="pattern", choices=["pattern", "failure", "preference", "gate", "cost"])
    p.add_argument("--area", default="skill", choices=["skill", "output", "gate", "estate", "process"])
    p.add_argument("--evidence"); p.add_argument("--source"); p.set_defaults(fn=cmd_add)

    p = sub.add_parser("list"); p.add_argument("--kind"); p.add_argument("--area")
    p.add_argument("--since"); p.add_argument("--limit", type=int); p.set_defaults(fn=cmd_list)

    p = sub.add_parser("summary"); p.add_argument("--days", type=int); p.set_defaults(fn=cmd_summary)
    p = sub.add_parser("render"); p.set_defaults(fn=cmd_render)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
