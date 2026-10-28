#!/usr/bin/env python3
"""MD-only — keep the notes tree to Markdown, and park everything else in sources/ without losing it.

The knowledge base rule: `notes/` holds notes, and a note is Markdown. Anything else that has drifted into
the notes tree (converted text dumps, Word files, PDFs) is moved to `<kb>/sources/`:

  sources/converted/   text that was converted to Markdown, so it stays readable as a note-shaped file
  sources/originals/   the artefact itself, byte-identical, kept for provenance

Every move is written to `<kb>/sources/MANIFEST.csv` with its size and sha256, so any of it can be traced
back or restored. Nothing is deleted.

usage:
    python md_only.py [--kb <path>] [--dry] [--json]
exit 0 when notes/ is Markdown-only afterwards.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

KB_DEFAULT = Path(os.environ.get("MITRA_KB") or
                  "C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base")
HASH_SUFFIX = re.compile(r"\.md-[0-9a-f]{8}\.txt$", re.IGNORECASE)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def docx_to_md(path: Path) -> str:
    from docx import Document
    doc = Document(str(path))
    out = [f"# {path.stem}", "", f"*Converted from a Word document, {path.stat().st_size:,} bytes. "
           "This is a conversion, not a rewritten note: structure is preserved, no interpretation added.*", ""]
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style = (para.style.name or "").lower()
        if style.startswith("heading"):
            level = "".join(c for c in style if c.isdigit()) or "2"
            out.append(f"{'#' * min(6, int(level) + 1)} {text}")
        elif style.startswith("list"):
            out.append(f"- {text}")
        else:
            out.append(text)
        out.append("")
    for i, table in enumerate(doc.tables, 1):
        out += [f"## Table {i}", ""]
        for r, row in enumerate(table.rows):
            cells = [c.text.strip().replace("|", "/") for c in row.cells]
            out.append("| " + " | ".join(cells) + " |")
            if r == 0:
                out.append("|" + "---|" * len(cells))
        out.append("")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    # Accept both spellings: passing --dry-run used to run the move for real, because only the
    # literal "--dry" was tested for.
    dry = any(a in ("--dry", "--dry-run", "--dry-run=true") for a in argv)
    args = [a for a in argv if not a.startswith("--")]
    kb = Path(args[0]) if args else KB_DEFAULT
    notes = kb / "Final Notes"
    # The library keeps its machinery under "Support Folders" and nothing else beside the notes.
    # Writing into kb/"sources" put a second sources tree at the reading surface.
    support = kb / "Support Folders"
    conv = support / "sources" / "converted"
    orig = support / "sources" / "originals"
    manifest = support / "sources" / "MANIFEST.csv"

    # LEDGER.csv is the one non-Markdown file the library permits at the reading surface (see
    # references/note-library-layout.md). Excluding it here by name keeps this script from
    # removing the file the ledger step just wrote.
    strays = sorted(p for p in notes.rglob("*")
                    if p.is_file() and p.suffix.lower() != ".md" and p.name.upper() != "LEDGER.CSV")
    rows, failed = [], []
    for src in strays:
        rel = src.relative_to(notes)
        size, digest = src.stat().st_size, sha(src)
        action, dest, method, note = "move", orig / rel, "none", "kept byte-identical"
        try:
            if src.suffix.lower() == ".txt":
                name = HASH_SUFFIX.sub(".md", src.name)
                if not name.endswith(".md"):
                    name = src.stem + ".md"
                dest, action, method = conv / rel.parent / name, "convert", "rename to .md"
                note = "text conversion already; extension corrected"
            elif src.suffix.lower() == ".docx":
                dest, action, method = conv / rel.parent / (src.stem + ".md"), "convert", "python-docx"
                note = "text extracted from Word; original kept"
            elif src.suffix.lower() == ".pdf":
                action, method = "move", "no-pdf-extractor"
                note = "no PDF text extractor in this runtime; original kept for a later conversion pass"
            elif src.suffix.lower() in {".doc", ".xls", ".ppt"}:
                action, method = "move", "senses-office-required"
                note = "legacy binary Office format; convert with senses office"
        except Exception as exc:                      # noqa: BLE001
            failed.append({"path": str(rel), "error": f"{type(exc).__name__}: {exc}"})
            continue
        rows.append({"ts": datetime.now().isoformat(timespec="seconds"),
                     "original": str(rel).replace("\\", "/"), "action": action,
                     "new_path": str(dest.relative_to(kb)).replace("\\", "/"),
                     "bytes": size, "sha256": digest, "method": method, "note": note})
        if dry:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if action == "convert" and src.suffix.lower() == ".docx":
            dest.write_text(docx_to_md(src), encoding="utf-8")
            orig_dest = orig / rel
            orig_dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(orig_dest))
        else:
            shutil.move(str(src), str(dest))

    if not dry and rows:
        manifest.parent.mkdir(parents=True, exist_ok=True)
        new = not manifest.exists()
        with open(manifest, "a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            if new:
                w.writeheader()
            w.writerows(rows)

    remaining = sorted(p for p in notes.rglob("*")
                       if p.is_file() and p.suffix.lower() != ".md" and p.name.upper() != "LEDGER.CSV")
    payload = {"kb": str(kb), "dry_run": dry, "found": len(strays), "moved": len(rows),
               "converted": sum(1 for r in rows if r["action"] == "convert"),
               "remaining_non_md": [str(p.relative_to(notes)) for p in remaining],
               "failed": failed, "manifest": str(manifest)}
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"{'would move' if dry else 'moved'} {len(rows)} of {len(strays)} non-Markdown files out of notes/")
        for r in rows:
            print(f"  {r['action']:7} {r['original']}  ->  {r['new_path']}   ({r['method']})")
        for f in failed:
            print(f"  FAILED {f['path']}: {f['error']}")
        print(f"non-Markdown left in notes/: {len(remaining)}")
        print(f"manifest: {manifest}")
    return 0 if not remaining and not failed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
