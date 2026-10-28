#!/usr/bin/env python3
"""Source manifest and text mirror for a knowledge-base note.

A note describes an artefact; these three layers are what let anyone rebuild it.

    build   enumerate every source file, hash it, mirror what is extractable
    check   re-hash the live files and report drift since the manifest was written
    table   print the note-ready markdown manifest table

A manifest without a hash is a list; with one it is a proof. The mirror is what
survives a move, a delete shelf or a re-install of the source tree.

usage:
    python source_manifest.py build <note-id> <source-root> [--kb <dir>] [--no-mirror]
    python source_manifest.py check <note-id> [--kb <dir>]
    python source_manifest.py table <note-id> [--kb <dir>] [--limit 40]
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

KB_DEFAULT = Path(r"C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\0.  AP Knowledge Base")
TEXT_EXT = {".md", ".txt", ".csv", ".json", ".yaml", ".yml", ".html", ".htm", ".xml",
            ".py", ".ps1", ".js", ".css", ".log", ".jsonl"}
OFFICE = {".docx", ".xlsx", ".pptx"}
CHUNK = 1 << 20


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        while True:
            b = fh.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def _xlsx_text(p: Path) -> str | None:
    """Cell values per sheet, resolved through the shared-string table."""
    with zipfile.ZipFile(p) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            s = z.read("xl/sharedStrings.xml").decode("utf-8", "replace")
            for si in re.findall(r"<si>(.*?)</si>", s, flags=re.S):
                shared.append("".join(re.findall(r"<t[^>]*>(.*?)</t>", si, flags=re.S)))
        names = {}
        if "xl/workbook.xml" in z.namelist():
            wb = z.read("xl/workbook.xml").decode("utf-8", "replace")
            for i, m in enumerate(re.finditer(r'<sheet[^>]*name="([^"]+)"', wb), 1):
                names[f"sheet{i}"] = m.group(1)
        out = []
        for n in sorted(x for x in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml$", x)):
            key = Path(n).stem
            xml = z.read(n).decode("utf-8", "replace")
            out.append(f"=== {names.get(key, key)}")
            for row in re.findall(r"<row[^>]*>(.*?)</row>", xml, flags=re.S):
                cells = []
                for c in re.finditer(r'<c r="([A-Z]+\d+)"([^>]*)>(.*?)</c>', row, flags=re.S):
                    _ref, attrs, body = c.groups()
                    v = re.search(r"<v>(.*?)</v>", body, flags=re.S)
                    isv = re.search(r"<is>(.*?)</is>", body, flags=re.S)
                    if isv:
                        cells.append("".join(re.findall(r"<t[^>]*>(.*?)</t>", isv.group(1), flags=re.S)))
                    elif v:
                        val = v.group(1)
                        if 't="s"' in attrs and val.isdigit() and int(val) < len(shared):
                            val = shared[int(val)]
                        cells.append(val)
                if any(x.strip() for x in cells):
                    out.append(" | ".join(cells))
        return "\n".join(out) if out else None


def extract_text(p: Path) -> str | None:
    """Best-effort text for a format, or None when there is no text layer."""
    suf = p.suffix.lower()
    try:
        if suf in TEXT_EXT:
            return p.read_text(encoding="utf-8", errors="replace")
        if suf == ".xlsx":
            return _xlsx_text(p)
        if suf in OFFICE:
            with zipfile.ZipFile(p) as z:
                parts = []
                for n in z.namelist():
                    if not n.endswith(".xml"):
                        continue
                    if not re.search(r"(document|slide\d+|sharedStrings|notesSlide)", n):
                        continue
                    xml = z.read(n).decode("utf-8", "replace")
                    txt = re.findall(r"<(?:w:t|a:t)[^>]*>(.*?)</(?:w:t|a:t)>", xml, flags=re.S)
                    if txt:
                        parts.append(" ".join(txt))
                return "\n\n".join(parts) if parts else None
        if suf == ".pdf":
            exe = shutil.which("pdftotext")
            if not exe:
                return None
            r = subprocess.run([exe, "-layout", str(p), "-"], capture_output=True, text=True, errors="replace")
            return r.stdout if len(r.stdout.strip()) > 40 else None
    except Exception:
        return None
    return None


def out_dirs(note_id: str, kb: Path) -> tuple[Path, Path]:
    base = kb / "Support Folders" / "sources" / note_id
    return base, base / "mirror"


def cmd_build(note_id: str, root: Path, kb: Path, mirror: bool) -> int:
    base, mir = out_dirs(note_id, kb)
    base.mkdir(parents=True, exist_ok=True)
    if mirror:
        mir.mkdir(parents=True, exist_ok=True)
    files = sorted((p for p in root.rglob("*") if p.is_file()),
                   key=lambda p: str(p.relative_to(root)).lower())
    rows, mirrored, mir_bytes = [], 0, 0
    for p in files:
        rel = p.relative_to(root).as_posix()
        rows.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha256(p),
                     "ext": p.suffix.lower(), "mirror": ""})
        if mirror:
            txt = extract_text(p)
            if txt and len(txt.strip()) > 20:
                mpath = mir / (rel.replace("/", "__") + ".txt")
                mpath.write_text(txt, encoding="utf-8")
                rows[-1]["mirror"] = mpath.name
                mirrored += 1
                mir_bytes += mpath.stat().st_size
    with (base / "MANIFEST.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["path", "bytes", "sha256", "ext", "mirror"])
        w.writeheader()
        w.writerows(rows)
    summary = {
        "note_id": note_id,
        "root": str(root),
        "built": datetime.now().isoformat(timespec="seconds"),
        "files": len(rows),
        "bytes": sum(r["bytes"] for r in rows),
        "types": {e: sum(1 for r in rows if r["ext"] == e) for e in sorted({r["ext"] for r in rows})},
        "mirrored_files": mirrored,
        "mirror_bytes": mir_bytes,
        "hashed": len(rows),
    }
    (base / "SUMMARY.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0


def cmd_check(note_id: str, kb: Path) -> int:
    base, _ = out_dirs(note_id, kb)
    mpath = base / "MANIFEST.csv"
    if not mpath.exists():
        print(f"ERROR: no manifest for {note_id} at {mpath}")
        return 2
    rows = list(csv.DictReader(mpath.open(encoding="utf-8")))
    root = Path(json.loads((base / "SUMMARY.json").read_text(encoding="utf-8"))["root"])
    missing, changed, ok = [], [], 0
    for r in rows:
        p = root / r["path"]
        if not p.exists():
            missing.append(r["path"])
            continue
        if sha256(p) != r["sha256"]:
            changed.append(r["path"])
            continue
        ok += 1
    print(json.dumps({"note_id": note_id, "rows": len(rows), "verified": ok,
                      "missing": missing[:10], "missing_n": len(missing),
                      "changed": changed[:10], "changed_n": len(changed)}, indent=1))
    return 0 if not missing and not changed else 1


def cmd_table(note_id: str, kb: Path, limit: int) -> int:
    base, _ = out_dirs(note_id, kb)
    rows = list(csv.DictReader((base / "MANIFEST.csv").open(encoding="utf-8")))
    rows.sort(key=lambda r: -int(r["bytes"]))
    print("| Source file | Bytes | SHA-256 (first 16) | Mirrored |")
    print("|---|---|---|---|")
    for r in rows[:limit]:
        print("| %s | %s | `%s` | %s |" % (r["path"], f"{int(r['bytes']):,}", r["sha256"][:16],
                                           "yes" if r["mirror"] else "no"))
    if len(rows) > limit:
        print("| ... %d more rows in MANIFEST.csv | | | |" % (len(rows) - limit))
    print("\n%d rows, %s bytes" % (len(rows), f"{sum(int(r['bytes']) for r in rows):,}"))
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd, note_id = argv[1], argv[2]
    kb = Path(argv[argv.index("--kb") + 1]) if "--kb" in argv else KB_DEFAULT
    if cmd == "build":
        root = Path(argv[3]) if len(argv) > 3 and not argv[3].startswith("--") else Path("")
        if not str(root) or not root.exists():
            print("ERROR: source root not found")
            return 2
        return cmd_build(note_id, root, kb, "--no-mirror" not in argv)
    if cmd == "check":
        return cmd_check(note_id, kb)
    if cmd == "table":
        return cmd_table(note_id, kb, int(argv[argv.index("--limit") + 1]) if "--limit" in argv else 40)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
