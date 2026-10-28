#!/usr/bin/env python3
"""Build and maintain the ledger of the knowledge base's final notes.

One row per note: where it sits, what it is for, and the tagging a reader or a retrieval job needs —
kind, date, purpose, tags, epistemic labels used, how many sealed references it carries and of which
standing, whether it is share-ready or declared internal-only, size and word count.

The purpose and tags are judgements, so they live in `ledger_meta.json` next to the index and are edited
there; everything else is read from the note itself and cannot drift. A note without a meta entry still
appears in the ledger — with its purpose marked `UNWRITTEN` — so a missing entry is visible, never silent.

usage:
    python update_ledger.py                 # rebuild from the knowledge base
    python update_ledger.py --check         # exit 1 if any note has no purpose or tags
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

KB_DEFAULT = Path("C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base")
NOTES_DIR = "Final Notes"
SUPPORT = "Support Folders"
TOKEN_RE = re.compile(r"\{\{([PSUI]):[A-Za-z0-9_\-=]+\}\}")
LABEL_RE = re.compile(r"[\[(]\s*(observed|inferred|assumed|hypothesis|background|validated model|"
                      r"operational rule|speculative|unknown|contradicted)\b", re.IGNORECASE)
STANDING = {"P": "first-hand", "S": "published", "U": "informal", "I": "inference"}


def field(text: str, label: str) -> str:
    """Return the value after a bold or plain label.

    The doctrine mandates `**Note id:**` in bold, and splitting the line on the first colon leaves the
    closing `**` on the value, so `note_id` came out as "** `ID`" and `date` as "** 2026-10-26". The
    label is stripped off first, then the emphasis and backticks, so a bold-form label reads the same
    as a plain one.
    """
    for line in text.splitlines():
        s = line.strip()
        if s.lower().startswith(label):
            rest = s[len(label):]
            # A note that puts every label on one line ("**Note id:** X **Kind:** Y ...") would otherwise
            # carry the whole line into the identity column; cut at the next bold label.
            rest = re.split(r"\s\*\*[A-Za-z]", rest, maxsplit=1)[0]
            return rest.strip().strip("*`").strip()
    return ""


def title_of(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def rows_for(kb: Path, meta: dict) -> list[dict]:
    notes_dir = kb / NOTES_DIR
    out = []
    for p in sorted(notes_dir.rglob("*.md")):
        text = p.read_text(encoding="utf-8", errors="replace")
        tokens = TOKEN_RE.findall(text)
        letters = Counter(t[0] for t in tokens)
        m = meta.get(p.name, {})
        declared = field(text, "**note id:**")
        created = field(text, "**created:**") or field(text, "**prepared:**") or field(text, "created:")
        # A prepared line sometimes carries prose after the date ("2026-10-23, rewriting an inventory of ...");
        # the column is a date, so keep the leading ISO date and drop the rest.
        m_date = re.match(r"(\d{4}-\d{2}-\d{2})", created or "")
        if m_date:
            created = m_date.group(1)
        share = "internal-only" if re.search(r"(?im)^share:\s*internal-only", text) else "share-ready"
        out.append({
            "folder": str(p.parent.relative_to(notes_dir)).replace("\\", "/") or "(root)",
            "file": p.name,
            "note_id": declared or p.stem,
            "title": title_of(text, p.stem),
            "kind": m.get("kind") or "knowledge note",
            "date": created or p.name[:10],
            "purpose": m.get("purpose") or "UNWRITTEN",
            "tags": ";".join(m.get("tags") or []) or "UNWRITTEN",
            "labels": ";".join(sorted({x.group(1).lower() for x in LABEL_RE.finditer(text)})),
            "sealed_refs": len(tokens),
            "standing": ";".join(f"{STANDING[k]}:{v}" for k, v in sorted(letters.items())),
            "share": share,
            "bytes": p.stat().st_size,
            "words": len(text.split()),
        })
    return out


COLUMNS = ["folder", "file", "note_id", "title", "kind", "date", "purpose", "tags",
           "labels", "sealed_refs", "standing", "share", "bytes", "words"]


def main(argv: list[str]) -> int:
    check = "--check" in argv
    kb = Path(next((a for a in argv if not a.startswith("--")), str(KB_DEFAULT)))
    meta_path = kb / SUPPORT / "index" / "ledger_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    rows = rows_for(kb, meta)
    out = kb / NOTES_DIR / "LEDGER.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)

    unwritten = [r["file"] for r in rows if r["purpose"] == "UNWRITTEN" or r["tags"] == "UNWRITTEN"]
    by_folder = Counter(r["folder"] for r in rows)
    print(f"ledger: {len(rows)} notes -> {out}")
    for f, n in sorted(by_folder.items()):
        print(f"  {f:34} {n}")
    print(f"  share-ready {sum(1 for r in rows if r['share'] == 'share-ready')}"
          f" · internal-only {sum(1 for r in rows if r['share'] == 'internal-only')}"
          f" · sealed references {sum(r['sealed_refs'] for r in rows)}")
    if unwritten:
        print(f"{len(unwritten)} note(s) without a written purpose or tags:")
        for f in unwritten:
            print("   ", f)
        return 1 if check else 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
