#!/usr/bin/env python3
"""Build the index of the knowledge base: every note, its size, its date, and what it cites.

Reads the knowledge base, writes <kb>/index/INDEX.csv and <kb>/index/INDEX.md. Never edits a note.

usage:
    python kb_index.py [<kb_root>] [--json]
    default root: C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base

Columns: path (relative to notes/), title, bytes, modified, sealed refs, standing letters used, labels used.
A note whose sealed references have no register entry is listed under "unregistered references" in the report —
that is the one defect the index can see without the key.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

def _key(stem: str) -> str:
    """Compare names by letters and digits only: register files and note files are slugified differently
    ('Documents - Restore Firefox' -> 'Documents---Restore-Firefox'), so the punctuation cannot be trusted."""
    return re.sub(r"[^a-z0-9]", "", stem.lower())

KB_DEFAULT = Path("C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base")
SUPPORT = "Support Folders"   # registers, index, logs, sources, README, pre-rewrite backups live here
NOTES_DIR = "Final Notes"     # every finished note, flat, one file each
TOKEN_RE = re.compile(r"\{\{([PSUI]):([A-Za-z0-9_\-=]+)\}\}")
LABEL_RE = re.compile(r"[\[(]\s*(observed|inferred|assumed|hypothesis|background|validated model|"
                      r"operational rule|speculative|unknown)\b", re.IGNORECASE)


def declared_id(text: str) -> str:
    """The note's own id line is authoritative: a file can be renamed, its tokens cannot.

    Some notes put every label on one line ("**Note id:** `X` **Kind:** ... **Prepared:** ..."), so splitting
    on the first colon keeps the closing `**` and the whole metadata block. The id is cut at the next bold
    label and stripped of emphasis, which leaves the declared id either way.
    """
    for line in text.splitlines():
        s = line.strip()
        if s.lower().startswith("**note id:**"):
            rest = s[len("**note id:**"):]
            rest = re.split(r"\s\*\*[A-Za-z]", rest, maxsplit=1)[0]
            return rest.strip().strip("*`").strip()
    return ""


def title_of(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def collect(kb: Path) -> list[dict]:
    notes_dir = kb / NOTES_DIR
    support = kb / SUPPORT
    reg_dir = support / "registers"
    registered = ({_key(p.name.replace(".sources.json", "")) for p in reg_dir.glob("*.sources.json")}
                  if reg_dir.exists() else set())
    rows = []
    for path in sorted(notes_dir.rglob("*.md")):
        if SUPPORT in path.parts or "_pre-rewrite" in path.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        tokens = TOKEN_RE.findall(text)
        letters = Counter(t[0] for t in tokens)
        labels = Counter(m.group(1).lower() for m in LABEL_RE.finditer(text))
        rows.append({
            "path": str(path.relative_to(notes_dir)).replace("\\", "/"),
            "id": path.stem,
            "title": title_of(text, path.stem),
            "bytes": path.stat().st_size,
            "modified": datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d"),
            "sealed_refs": len(tokens),
            "standing": ",".join(f"{k}{v}" for k, v in sorted(letters.items())),
            "labels": ",".join(sorted(labels)),
            "registered": _key(declared_id(text) or path.stem) in registered,
        })
    return rows


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    kb = Path(args[0]) if args else KB_DEFAULT
    if not kb.exists():
        sys.exit(f"ERROR: {kb} does not exist")
    rows = collect(kb)
    index_dir = kb / SUPPORT / "index"
    index_dir.mkdir(exist_ok=True)

    with open(index_dir / "INDEX.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["path", "id", "title", "bytes", "modified", "sealed_refs", "standing", "labels", "registered"])
        for r in rows:
            w.writerow([r["path"], r["id"], r["title"], r["bytes"], r["modified"],
                        r["sealed_refs"], r["standing"], r["labels"], "yes" if r["registered"] else "no"])

    by_dir: dict[str, list[dict]] = {}
    for r in rows:
        by_dir.setdefault(r["path"].split("/")[0] if "/" in r["path"] else "(root)", []).append(r)

    lines = ["# Knowledge base index", "",
             f"Generated {datetime.now().isoformat(timespec='seconds')} · {len(rows)} notes · "
             f"{sum(r['bytes'] for r in rows):,} bytes", "",
             "Sealed references are opaque to readers; their standing letter is shown. A note marked "
             "`unregistered` cites references that have no register entry.", ""]
    for group in sorted(by_dir):
        lines += [f"## {group}", "", "| Note | Date | Bytes | Refs | Standing | Registered |", "|---|---|---|---|---|---|"]
        for r in sorted(by_dir[group], key=lambda x: x["modified"], reverse=True):
            lines.append(f"| {r['title'][:70]} | {r['modified']} | {r['bytes']:,} | {r['sealed_refs']} | "
                         f"{r['standing'] or '—'} | {'yes' if r['registered'] else '**no**'} |")
        lines.append("")
    (index_dir / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")

    notes_dir = kb / NOTES_DIR
    unregistered = [r["path"] for r in rows if r["sealed_refs"] and not r["registered"]]
    strays = [str(p.relative_to(notes_dir)) for p in notes_dir.rglob("*")
              if p.is_file() and p.suffix.lower() != ".md" and SUPPORT not in p.parts
              and "_pre-rewrite" not in p.parts and p.name.upper() != "LEDGER.CSV"]
    payload = {"ok": not unregistered and not strays, "kb": str(kb), "notes": len(rows),
               "unregistered_references": unregistered, "non_markdown_in_notes": strays,
               "index_csv": str(index_dir / "INDEX.csv"), "index_md": str(index_dir / "INDEX.md")}
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"indexed {len(rows)} notes -> {payload['index_md']}")
        if strays:
            print(f"{len(strays)} non-Markdown file(s) still in notes/ — run md_only.py:")
            for s in strays[:10]:
                print(f"  {s}")
        if unregistered:
            print(f"{len(unregistered)} note(s) cite sealed references with no register entry:")
            for u in unregistered[:10]:
                print(f"  {u}")
    return 0 if payload["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
