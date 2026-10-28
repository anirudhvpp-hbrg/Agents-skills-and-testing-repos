# Inventory-driven curation into "1. All Important Docs".
# Edit SKIP_DIRS, REPO_DIRS, BUCKET, DOMAIN_RULES and `moves` for the archive at hand; the rest is generic.
import csv, hashlib, os, re, shutil
from collections import Counter
from pathlib import Path

SRC = Path(r"C:\Users\aniru\Dropbox\MITRA")
DST = Path(r"C:\Users\aniru\Dropbox\1. All Important Docs")
BYFMT, NOTES, TRASH = DST / "1. Files by Format", DST / "2. Notes and Knowledge", DST / "to delete"
for d in (BYFMT, NOTES, TRASH):
    d.mkdir(parents=True, exist_ok=True)

SKIP_DIRS = {"CowAgent", "temp_store", "Model Training Data", "Migration_Packages", "_converted-md"}
REPO_DIRS = ["mitra-pack", "mitra-headless-v1", "mitra-finetune", "mitra-sync"]
DOC_EXT = {".docx", ".doc", ".pdf", ".txt", ".rtf", ".pptx", ".ppt", ".xlsx", ".xls", ".csv",
           ".md", ".html", ".htm", ".json", ".yaml", ".yml", ".xml", ".py", ".rs", ".sh", ".js", ".ts"}
BUCKET = {".docx": "Documents", ".doc": "Documents", ".pdf": "Documents", ".rtf": "Documents",
          ".pptx": "Decks", ".ppt": "Decks", ".xlsx": "Workbooks", ".xls": "Workbooks",
          ".csv": "Workbooks", ".md": "Markdown Notes", ".txt": "Transcripts and Text",
          ".html": "Web and Exports", ".htm": "Web and Exports", ".json": "Data and Config",
          ".yaml": "Data and Config", ".yml": "Data and Config", ".xml": "Data and Config",
          ".py": "Code", ".rs": "Code", ".sh": "Code", ".js": "Code", ".ts": "Code"}
# word boundaries matter: bare 'uge' matches 'huge', bare 'mit' matches 'submit'
DOMAIN_RULES = [("PwC", r"pwc|pricewaterhouse"), ("Hexaware", r"hexaware|\bhexa\b"),
                ("UpGrad", r"upgrad|\buge\b|\buge_|uge__"), ("Walmart", r"walmart")]


def domain_of(text: str) -> str:
    low = text.lower()
    for name, pat in DOMAIN_RULES:
        if re.search(pat, low):
            return name
    return "General"


def unique(dest: Path, src: Path) -> Path:
    if not dest.exists():
        return dest
    return dest.with_name(f"{dest.stem}__{hashlib.md5(str(src).encode()).hexdigest()[:6]}{dest.suffix}")


log = []
seen = {}
for dirpath, dirnames, filenames in os.walk(SRC):
    rel = Path(dirpath).relative_to(SRC)
    if rel.parts and rel.parts[0] in SKIP_DIRS:
        dirnames[:] = []
        continue
    dirnames[:] = [d for d in dirnames if d not in {"__pycache__", ".git", "node_modules"}]
    for fn in filenames:
        src = Path(dirpath) / fn
        if src.suffix.lower() not in DOC_EXT or "conflicted copy" in fn.lower():
            continue
        size = src.stat().st_size
        digest = hashlib.md5(src.read_bytes()).hexdigest() if size < 60 * 1024 * 1024 else ""
        if digest and digest in seen:
            log.append({"action": "skip-duplicate", "source": str(src), "destination": seen[digest],
                        "bytes": size, "rule": "identical bytes"})
            continue
        if digest:
            seen[digest] = str(src)
        dest = unique(BYFMT / BUCKET[src.suffix.lower()] / domain_of(str(rel / fn)) / fn, src)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        log.append({"action": "copy", "source": str(src), "destination": str(dest), "bytes": size,
                    "rule": "format+domain"})

for repo in REPO_DIRS:
    src = SRC / repo
    dest = BYFMT / "Code" / "Repos" / repo
    if src.is_dir() and not dest.exists():
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git"))
        log.append({"action": "copy-tree", "source": str(src), "destination": str(dest), "bytes":
                    sum(p.stat().st_size for p in dest.rglob('*') if p.is_file()), "rule": "code repo intact"})

# junk: (source, destination, why). Moved, never deleted.
moves = []
for src, dest, why in moves:
    if src.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        size = sum(p.stat().st_size for p in src.rglob("*")) if src.is_dir() else src.stat().st_size
        shutil.move(str(src), str(dest))
        log.append({"action": "move-to-delete", "source": str(src), "destination": str(dest),
                    "bytes": size, "rule": why})

with (NOTES / "CURATION-LOG.csv").open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=["action", "source", "destination", "bytes", "rule"])
    w.writeheader(); w.writerows(log)
print(Counter(r["action"] for r in log), len(log), "rows")
