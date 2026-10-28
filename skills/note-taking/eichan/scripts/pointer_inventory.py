#!/usr/bin/env python3
"""Pointer inventory — first pass over any source before it is explained.

A "pointer" is any artefact handed over in place of its content: a document, audio, video, repository,
dataset, webpage, presentation, image set or mixed bundle. This tool answers, before a line of the note is
written: what class of thing is this, how big is it, what text can actually be read, what structure does it
have, and what will need another sensor (senses render/office/media) or a run of the code.

It never invents content. Everything it prints was read from the artefact or counted on disk.

usage:
    python pointer_inventory.py <path> [<path> ...]
        [--limit N]        max files walked per path (default 20000)
        [--top N]          how many largest files to list (default 10)
        [--skeleton OUT]   also write a note skeleton (12 sections + appendix) to OUT
        [--json]           print JSON only
    python pointer_inventory.py https://example.com/page
        (URLs are classified, not fetched: fetching is the browser's job, and a raw fetch is not what the
         reader sees. The tool says so instead of pretending.)

Classes: repo, document, presentation, workbook, audio, video, image_set, dataset, archive, webpage,
         binary, other.

Exit code: 0 when every path was readable, 1 when something could not be read (each failure is reported).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

TEXT_EXT = {".md", ".txt", ".rst", ".csv", ".tsv", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg",
            ".html", ".htm", ".xml", ".log", ".srt", ".vtt", ".py", ".js", ".ts", ".sh", ".sql"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".wma"}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".wmv"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic"}
DOC_EXT = {".pdf", ".doc", ".docx", ".rtf", ".odt", ".tex", ".epub"}
DECK_EXT = {".pptx", ".ppt", ".key", ".odp"}
SHEET_EXT = {".xlsx", ".xls", ".xlsm", ".ods"}
ARCHIVE_EXT = {".zip", ".7z", ".tar", ".gz", ".tgz", ".rar", ".bz2", ".xz"}
DATA_EXT = {".parquet", ".db", ".sqlite", ".sqlite3", ".feather", ".arrow", ".h5", ".hdf5", ".avro"}

CODE_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".kt", ".rb", ".php", ".cs",
            ".c", ".h", ".cc", ".cpp", ".hpp", ".swift", ".scala", ".sh", ".ps1", ".lua", ".r", ".jl"}
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", "env", "dist",
             "build", ".next", ".nuxt", "target", "vendor", ".mypy_cache", ".pytest_cache",
             ".ruff_cache", ".idea", ".vscode", "site-packages"}
ENTRY_CANDIDATES = ["README.md", "README.rst", "README.txt", "pyproject.toml", "setup.py", "setup.cfg",
                    "package.json", "Cargo.toml", "go.mod", "pom.xml", "build.gradle", "Makefile",
                    "Dockerfile", "docker-compose.yml", "requirements.txt", "environment.yml",
                    "LICENSE", "LICENSE.md", "COPYING", "CHANGELOG.md"]
SECRET_NAMES = re.compile(r"(^\.env$|^\.env\.|\.pem$|\.key$|id_rsa|credentials|secrets?\.(json|ya?ml|toml)$|"
                          r"^\.npmrc$|^\.pypirc$)", re.IGNORECASE)


# ---------------------------------------------------------------- detection

def classify(path: Path, is_url: bool = False) -> dict:
    if is_url:
        return {"class": "webpage", "why": "URL: content must be fetched and rendered; a raw fetch is not what a "
                                            "reader sees. Use the browser, then re-run this tool on a saved copy."}
    if path.is_dir():
        if (path / ".git").exists():
            return {"class": "repo", "why": "directory with a git repository"}
        return {"class": "bundle", "why": "directory without version control"}
    ext = path.suffix.lower()
    for klass, exts in (("audio", AUDIO_EXT), ("video", VIDEO_EXT), ("image_set", IMAGE_EXT),
                        ("presentation", DECK_EXT), ("workbook", SHEET_EXT), ("document", DOC_EXT),
                        ("archive", ARCHIVE_EXT), ("dataset", DATA_EXT)):
        if ext in exts:
            return {"class": klass, "why": f"extension {ext}"}
    if ext in CODE_EXT:
        return {"class": "repo", "why": "single source file; treat it as a code pointer"}
    if ext in TEXT_EXT:
        return {"class": "document", "why": f"plain text extension {ext}"}
    return {"class": "binary", "why": f"unrecognised extension {ext or '(none)'}"}


def kind_of_ext(ext: str) -> str:
    for klass, exts in (("audio", AUDIO_EXT), ("video", VIDEO_EXT), ("image", IMAGE_EXT),
                        ("presentation", DECK_EXT), ("workbook", SHEET_EXT), ("document", DOC_EXT),
                        ("archive", ARCHIVE_EXT), ("dataset", DATA_EXT), ("code", CODE_EXT),
                        ("text", TEXT_EXT)):
        if ext in exts:
            return klass
    return "other"


# ---------------------------------------------------------------- extraction

def sha256_path(p: Path, cap: int = 64 * 1024 * 1024) -> str | None:
    """Hash files up to `cap` bytes; larger ones report size instead of a hash."""
    if p.stat().st_size > cap:
        return None
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_text_head(p: Path, chars: int = 2000) -> dict:
    try:
        size = p.stat().st_size
        if size <= 4 * 1024 * 1024:
            text = p.read_text(encoding="utf-8", errors="replace")
            return {"readable": True, "chars": len(text), "head": text[:chars]}
        with open(p, "r", encoding="utf-8", errors="replace") as fh:
            head = fh.read(chars)
        return {"readable": True, "chars": None, "head": head,
                "note": f"file is {size} bytes; only the first {chars} characters were read"}
    except OSError as exc:
        return {"readable": False, "error": str(exc)}


def ooxml_text(p: Path, limit: int = 200) -> dict:
    """Text from docx/pptx/xlsx without third-party packages: read the zipped XML, strip tags."""
    try:
        with zipfile.ZipFile(p) as zf:
            names = zf.namelist()
            parts = []
            if p.suffix.lower() == ".docx":
                parts = [n for n in names if n == "word/document.xml"]
            elif p.suffix.lower() == ".pptx":
                parts = sorted(n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n))
            elif p.suffix.lower() in (".xlsx", ".xlsm"):
                parts = ["xl/sharedStrings.xml"] if "xl/sharedStrings.xml" in names else []
                wk = [n for n in names if n.startswith("xl/worksheets/sheet")]
                parts += sorted(wk)[:1]
            chunks, media = [], [n for n in names if n.startswith(("word/media", "ppt/media", "xl/media"))]
            for part in parts[:limit]:
                xml = zf.read(part).decode("utf-8", errors="replace")
                xml = re.sub(r"</w:p>|</a:p>|</row>", "\n", xml)
                txt = re.sub(r"<[^>]+>", " ", xml)
                chunks.append(f"[{part}]\n" + re.sub(r"[ \t]{2,}", " ", txt))
            return {"readable": True, "parts": len(parts), "media_entries": len(media),
                    "chars": sum(len(c) for c in chunks), "sample": "\n".join(chunks)[:3000]}
    except (zipfile.BadZipFile, OSError, KeyError) as exc:
        return {"readable": False, "error": f"{type(exc).__name__}: {exc}"}


def pdf_facts(p: Path) -> dict:
    try:
        with open(p, "rb") as fh:
            head = fh.read(2048)
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
            fh.seek(max(0, size - 2 * 1024 * 1024))
            tail = fh.read()
        pages = len(re.findall(rb"/Type\s*/Page[^s]", tail))
        return {"readable": True, "is_pdf": head.startswith(b"%PDF-"),
                "pages_in_tail_window": pages,
                "note": "Page count is counted in the last 2 MB only and may undercount. A text layer cannot "
                        "be confirmed this way: convert with `senses office <file> --to txt` and check whether "
                        "text comes out, or the PDF is a scan and every number in it is UNKNOWN until OCR."}
    except OSError as exc:
        return {"readable": False, "error": str(exc)}


# ---------------------------------------------------------------- walks

def walk(root: Path, limit: int) -> dict:
    files, skipped_dirs, unreadable = [], Counter(), []
    total = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            fp = Path(dirpath) / name
            try:
                st = fp.stat()
            except OSError as exc:
                unreadable.append({"path": str(fp), "error": str(exc)})
                continue
            files.append((fp, st.st_size, st.st_mtime))
            total += st.st_size
            if len(files) >= limit:
                dirnames[:] = []
                break
        else:
            continue
        break
    for d in SKIP_DIRS:
        if (root / d).exists():
            skipped_dirs[d] += 1
    return {"files": files, "total_bytes": total, "unreadable": unreadable,
            "skipped_dirs": dict(skipped_dirs), "truncated": len(files) >= limit}


def inventory_path(path: Path, klass: dict, args) -> dict:
    info = {"path": str(path), **klass}
    if not path.exists():
        info["error"] = "path does not exist"
        return info
    if path.is_file():
        st = path.stat()
        info.update({"bytes": st.st_size, "sha256": sha256_path(path)})
        ext = path.suffix.lower()
        if ext in TEXT_EXT:
            info["text"] = read_text_head(path)
        elif ext in {".docx", ".pptx", ".xlsx", ".xlsm"}:
            info["text"] = ooxml_text(path)
        elif ext == ".pdf":
            info["text"] = pdf_facts(path)
        elif ext in AUDIO_EXT | VIDEO_EXT:
            info["media_note"] = ("Duration, codec and stream facts need the media sensor: "
                                  "`senses media <file>`, 16 kHz WAV for transcription with `--audio out.wav`.")
        elif ext in IMAGE_EXT:
            info["media_note"] = "Pixel dimensions and visual content need vision, not this tool."
        elif ext in {".doc", ".ppt", ".xls"}:
            info["media_note"] = ("Legacy binary Office format: python-docx/pptx/openpyxl cannot read it. "
                                  "Convert first with `senses office <file> --to txt --outdir <dir>`.")
        return info

    # directory
    w = walk(path, args.limit)
    files = w["files"]
    info.update({"file_count": len(files), "total_bytes": w["total_bytes"],
                 "truncated": w["truncated"], "unreadable": w["unreadable"],
                 "skipped_dirs": w["skipped_dirs"]})
    ext_counts = Counter(fp.suffix.lower() or "(none)" for fp, _, _ in files)
    kind_bytes = Counter()
    for fp, size, _ in files:
        kind_bytes[kind_of_ext(fp.suffix.lower())] += size
    info["ext_top"] = ext_counts.most_common(12)
    info["kind_bytes"] = dict(kind_bytes.most_common())
    info["largest"] = [
        {"path": str(fp.relative_to(path)), "bytes": size}
        for fp, size, _ in sorted(files, key=lambda t: t[1], reverse=True)[:args.top]
    ]
    info["deepest"] = max((str(fp.relative_to(path)) for fp, _, _ in files),
                          key=lambda s: s.count(os.sep), default="")
    info["secrets_by_name"] = [str(fp.relative_to(path)) for fp, _, _ in files
                               if SECRET_NAMES.search(fp.name)][:20]
    entry = [n for n in ENTRY_CANDIDATES if (path / n).exists()]
    info["entry_points"] = entry
    langs = Counter(fp.suffix.lower() for fp, _, _ in files if fp.suffix.lower() in CODE_EXT)
    info["languages_by_file"] = langs.most_common(8)
    tests = [str(fp.relative_to(path)) for fp, _, _ in files
             if re.search(r"(^|/)(tests?|spec|__tests__)(/|$)", str(fp.relative_to(path)).replace("\\", "/"), re.I)
             or re.search(r"(_test|\.test|\.spec)\.", fp.name, re.I)]
    info["tests_detected"] = len(tests)
    info["test_samples"] = tests[:10]
    info["has_ci"] = any((path / p).exists() for p in (".github/workflows", ".gitlab-ci.yml", ".circleci"))
    info["readme_text"] = None
    for name in ("README.md", "README.rst", "README.txt"):
        if (path / name).exists():
            info["readme_text"] = read_text_head(path / name, 3000)
            break
    return info


# ---------------------------------------------------------------- skeleton

SKELETON = """# {title} — What It Stands For

**Pointer class:** {klass}
**Prepared:** {date}
**Scope of this note:** every part of the pointer accounted for in the coverage map; nothing silently skipped.

## 1. Verdict
_One paragraph: what this pointer is, what it argues or provides, what it is for, and its state._

## 2. Who it is for, and what it assumes
_Audience; prior knowledge, access and authority assumed. Label each assumption._

## 3. Scope and boundaries
_Covered, explicitly excluded, silently missing (label INFERRED), deferred elsewhere._

## 4. Structure and coverage map
_How the pointer is organised, what each part does, then the table._

| Part | What it does | Covered here | Depth | If not covered, why |
|---|---|---|---|---|
|  |  |  |  |  |

## 5. Core content, explained for a first-time reader
_Plain statement, mechanism, concrete example. Chunk long pointers and say so._

## 6. Concept ledger
| Concept | First matters at | Plain definition | Concrete example | Why it matters here | Status |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 7. Claims and evidence
| Claim (paraphrased) | What the pointer offers in support | Label | What would test it |
|---|---|---|---|
|  |  |  |  |

## 8. Definitions, models and formulas, with worked examples
_Plain language first, then notation if used; units for every term; a worked example._

## 9. Assumptions, dependencies and preconditions
_What must be true for the content to hold, each labelled._

## 10. Limitations, gaps and unknowns
| Missing item | Why it matters | Probe that would settle it |
|---|---|---|
|  |  |  |

## 11. Provenance, status and reliability posture
_What kind of artefact, produced by whom, when, at what version, superseded or current. Describe, do not trust._

## 12. Intended use, and the misreadings to prevent
_Fit for; not fit for; the specific misreadings a first reader would make._

## Appendix: Sources
_Pointer identity, access method and limits, external sources consulted, optional locators, what could not be
accessed. No claims and no explanation in this section._
"""


# ---------------------------------------------------------------- main

def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--limit", type=int, default=20000)
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--skeleton")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if not args.paths:
        print(__doc__)
        return 2

    results, ok = [], True
    for raw in args.paths:
        is_url = bool(re.match(r"^(https?|ftp)://", raw, re.I))
        p = Path(raw)
        klass = classify(p, is_url)
        if is_url:
            info = {"path": raw, **klass, "bytes": None}
        else:
            info = inventory_path(p, klass, args)
            if "error" in info or info.get("unreadable") and not info.get("file_count"):
                ok = False
        results.append(info)

    payload = {"ok": ok, "generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
               "results": results}

    if args.skeleton:
        r0 = results[0]
        title = Path(r0["path"]).name or r0["path"]
        Path(args.skeleton).write_text(
            SKELETON.format(title=title, klass=r0.get("class", "other"),
                            date=payload["generated"][:10]),
            encoding="utf-8")
        payload["skeleton"] = str(args.skeleton)

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        for r in results:
            print("=" * 70)
            print(f"{r['path']}")
            print(f"  class: {r.get('class')}   ({r.get('why','')})")
            if r.get("bytes") is not None:
                print(f"  size:  {r['bytes']:,} bytes")
            if r.get("sha256"):
                print(f"  sha256: {r['sha256']}")
            if "file_count" in r:
                print(f"  files: {r['file_count']:,} in {r['total_bytes']:,} bytes"
                      f"{'  (TRUNCATED at limit)' if r.get('truncated') else ''}")
                print(f"  kinds: {r.get('kind_bytes')}")
                print(f"  ext:   {r.get('ext_top')}")
                print(f"  entry points: {r.get('entry_points')}")
                if r.get("languages_by_file"):
                    print(f"  languages: {r['languages_by_file']}")
                print(f"  tests detected: {r.get('tests_detected')} | CI config: {r.get('has_ci')}")
                if r.get("skipped_dirs"):
                    print(f"  skipped dirs: {r['skipped_dirs']}")
                if r.get("secrets_by_name"):
                    print(f"  SECRET-SHAPED FILENAMES (names only, never read): {r['secrets_by_name']}")
                print(f"  deepest path: {r.get('deepest')}")
                print("  largest:")
                for big in r.get("largest", []):
                    print(f"    {big['bytes']:>12,}  {big['path']}")
                if r.get("unreadable"):
                    print(f"  UNREADABLE: {len(r['unreadable'])} (first: {r['unreadable'][0]})")
            t = r.get("text")
            if isinstance(t, dict):
                if t.get("readable"):
                    if "note" in t:
                        print(f"  pdf: is_pdf={t.get('is_pdf')} pages~{t.get('pages_in_tail_window')}")
                        print(f"       {t['note']}")
                    else:
                        print(f"  text: readable, ~{t.get('chars', '?')} chars extracted")
                        print("       ---- head ----")
                        for line in (t.get("head") or t.get("sample") or "").splitlines()[:8]:
                            print(f"       {line[:150]}")
                else:
                    print(f"  text: NOT READABLE — {t.get('error')}")
            if r.get("media_note"):
                print(f"  next step: {r['media_note']}")
        if args.skeleton:
            print(f"\nskeleton written: {args.skeleton}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
