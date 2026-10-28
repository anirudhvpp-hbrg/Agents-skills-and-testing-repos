# organize — the file half of /INTERNALIZE: classify artifacts, then move them safely.
#
#   python organize.py init                       create "Documents and Artifacts" + taxonomy + registry
#   python organize.py scan  "<path>"             what would this folder become? (no writes)
#   python organize.py plan  "<path>"             write a move plan JSON (still no moves)
#   python organize.py apply "<plan.json>" --yes  execute an approved plan; writes manifest + journal
#   python organize.py rollback "<manifest.json>" put every moved file back where it came from
#   python organize.py status                     tree counts, ledger totals, last runs
#
# Rules this file enforces, because the protocol says so and prose is not enforcement:
#   * theme first, then format; a client name found in the path earns a <Client>/ level
#   * low-confidence items are reported, never moved; the original stays where it is
#   * nothing is deleted, nothing is overwritten; an identical file already in place is reported as a
#     duplicate and the source is left untouched
#   * every move is hashed before and after, journaled append-only, and reversible from its manifest
#   * sources outside the approved roots (Dropbox, Downloads) and destinations outside the artifact
#     root are refused outright, symlinks and junctions included
#
# Idempotent in the useful sense: a second run over the same tree proposes nothing new, because the
# ledger already knows those hashes at those paths.

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import sys
import time
from datetime import datetime, timezone, UTC
from pathlib import Path
from typing import Any, Iterable

HERE = Path(__file__).resolve().parent
HOME = Path.home()

DEFAULT_ROOT = Path(os.environ.get("MITRA_ARTIFACT_ROOT") or (HOME / "Dropbox" / "Documents and Artifacts"))
APPROVED_SOURCES = [HOME / "Dropbox", HOME / "Downloads"]

THEMES: list[tuple[str, str, list[str]]] = [
    ("10 Client and Engagements",
     "client work: proposals, solution design, delivery, engagement governance",
     ["client", "proposal", "rfp", "sow", "pitch", "deck for", "requirement", "discovery", "engagement",
      "onsite", "delivery", "account", "opportunity", "tender", "bid", "statement of work"]),
    ("20 Learning and Curriculum",
     "learning design, curricula, cohorts, assessments, facilitation",
     ["curriculum", "learner", "learning", "training", "cohort", "assessment", "capstone", "module",
      "facilitator", "mentor", "upskill", "academy", "pedagog", "course", "syllabus", "rubric", "lms"]),
    ("30 AI and Technology",
     "models, architecture, engineering, tooling, security",
     ["ai", "llm", "agent", "model", "architecture", "api", "python", "kubernetes", "rag", "vector",
      "embedding", "security", "infra", "platform", "code", "repo", "dataset", "pipeline"]),
    ("40 Business and Commercials",
     "pricing, costing, pipeline, revenue, contracts, commercials",
     ["pricing", "cost", "costing", "commercial", "invoice", "budget", "revenue", "pipeline", "margin",
      "rate", "quotation", "quote", "billing", "financial", "forecast"]),
    ("50 Research and Reference",
     "papers, benchmarks, market scans, reading, standards",
     ["research", "paper", "study", "benchmark", "market", "survey", "report", "reference", "framework",
      "whitepaper", "analysis", "insight", "trend"]),
    ("60 Governance Legal and Compliance",
     "contracts, NDAs, policies, audits, regulatory, data protection",
     ["contract", "nda", "agreement", "legal", "policy", "compliance", "audit", "gdpr", "dpdp", "dpa",
      "regulatory", "consent", "terms", "signature", "attestation"]),
    ("70 Operations and Internal",
     "planning, trackers, hiring, team, process, meeting records",
     ["tracker", "planning", "hiring", "interview", "resume", "cv", "team", "process", "sop", "onboarding",
      "meeting", "minutes", "transcript", "notes", "schedule", "roster"]),
    ("80 Personal and Identity",
     "identity, salary, tax, medical and other personal records — metadata only in memory",
     ["aadhaar", "pan", "passport", "visa", "payslip", "salary", "form 16", "form16", "itr", "tax return",
      "bank statement", "insurance", "medical", "prescription", "voter", "driving licence", "driving license"]),
    ("90 Archive and Superseded",
     "finished, replaced or explicitly retired material",
     ["archive", "old", "superseded", "backup", "bak", "copy", "deprecated", "legacy", "previous"]),
]

FORMATS: list[tuple[str, str, tuple[str, ...]]] = [
    ("Decks", "presentations", (".pptx", ".ppt", ".key", ".odp")),
    ("Documents", "word-processed documents", (".docx", ".doc", ".odt", ".rtf", ".pages", ".epub")),
    ("PDFs", "portable documents", (".pdf",)),
    ("Spreadsheets", "tables, models, data sheets", (".xlsx", ".xls", ".xlsm", ".csv", ".tsv", ".ods", ".numbers")),
    ("Notes", "markdown and plain text", (".md", ".markdown", ".txt", ".rst", ".log")),
    ("Data", "structured or machine-readable data", (".json", ".jsonl", ".yaml", ".yml", ".xml", ".parquet", ".db", ".sqlite", ".sql")),
    ("Images", "pictures, screenshots, diagrams", (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".heic", ".tif", ".tiff", ".bmp")),
    ("Media", "audio and video", (".mp4", ".mov", ".mkv", ".webm", ".mp3", ".wav", ".m4a", ".aac", ".flac")),
    ("Code", "source and notebooks", (".py", ".js", ".ts", ".tsx", ".jsx", ".sh", ".ps1", ".bat", ".go", ".rs", ".java", ".c", ".cpp", ".cs", ".rb", ".php", ".html", ".htm", ".css", ".scss", ".ipynb")),
    ("Email", "saved mail", (".eml", ".msg", ".mbox")),
    ("Archives", "compressed bundles", (".zip", ".7z", ".tar", ".gz", ".tgz", ".rar", ".bz2")),
]

THEME_INDEX = {name: i for i, (name, _desc, _kw) in enumerate(THEMES)}
INBOX = "00_Inbox_To_Classify"
REGISTRY = "_REGISTRY"
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", "env",
             ".pytest_cache", ".mypy_cache", ".ipynb_checkpoints", ".next", ".cache", "dist", "build",
             "site-packages", "$RECYCLE.BIN", "System Volume Information"}
REPO_MARKERS = ("pyproject.toml", "package.json", "go.mod", "Cargo.toml", "pom.xml", "Gemfile")
_repo_cache: dict[Path, bool] = {}


def in_repository(path: Path) -> bool:
    """A repository is somebody else's structure. The protocol forbids reorganising its contents, so
    the engine has to be able to recognise one — .git or a dependency manifest in the tree above the file."""
    current = path.parent
    for _ in range(8):
        if current in _repo_cache:
            return _repo_cache[current]
        hit = (current / ".git").exists() or any((current / m).exists() for m in REPO_MARKERS)
        _repo_cache[current] = hit
        if hit:
            return True
        if current.parent == current:
            break
        current = current.parent
    return False

SENSITIVE_HINTS = ("aadhaar", "aadhar", "pan card", "pan number", "passport", "visa", "payslip",
                   "pay slip", "salary slip", "form 16", "form16", "itr", "tax return",
                   "bank statement", "insurance", "medical", "prescription", "voter id",
                   "driving licence", "driving license")


# ---------------------------------------------------------------- paths, roots, safety

def root() -> Path:
    return DEFAULT_ROOT


def registry_dir() -> Path:
    return root() / REGISTRY


def taxonomy_path() -> Path:
    return registry_dir() / "taxonomy.json"


def ledger_path() -> Path:
    return registry_dir() / "ledger.db"


def journal_path() -> Path:
    return registry_dir() / "journal.jsonl"


def plans_dir() -> Path:
    return registry_dir() / "move-plans"


def now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def _real(path: Path) -> Path:
    """Resolve junctions, symlinks and short names so a containment test cannot be talked around."""
    try:
        return Path(os.path.realpath(str(path)))
    except Exception:
        return path.resolve()


def _within(child: Path, parent: Path) -> bool:
    try:
        _real(child).relative_to(_real(parent))
        return True
    except ValueError:
        return False


def assert_source_allowed(src: Path) -> None:
    if not any(_within(src, base) for base in APPROVED_SOURCES):
        raise SystemExit(f"refused: {src} is outside the approved source roots "
                         f"({', '.join(str(b) for b in APPROVED_SOURCES)})")


def assert_dest_allowed(dst: Path) -> None:
    if not _within(dst, root()):
        raise SystemExit(f"refused: {dst} escapes the artifact root {root()}")


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


# ---------------------------------------------------------------- taxonomy

def default_taxonomy() -> dict[str, Any]:
    return {
        "version": 1,
        "root": str(root()),
        "inbox": INBOX,
        "themes": [{"name": n, "description": d, "keywords": k} for n, d, k in THEMES],
        "formats": [{"name": n, "description": d, "suffixes": list(s)} for n, d, s in FORMATS],
        "clients": ["PwC", "upGrad", "Deloitte", "Wipro", "Accenture", "TCS", "Infosys", "IBM",
                    "Microsoft", "AWS", "Google", "BNP Paribas", "Barclays", "JPMorgan", "HDFC",
                    "ICICI", "Airtel", "Tata", "Morgan Stanley", "SAP", "Oracle", "Salesforce",
                    "IBM Consulting", "Capgemini", "Cognizant", "HCL", "Tech Mahindra", "Hexaware"],
        "notes": ("Clients and keywords are editable; the engine reads this file on every run. "
                  "A new theme needs a matching folder under the root."),
    }


def load_taxonomy() -> dict[str, Any]:
    path = taxonomy_path()
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default_taxonomy()


def theme_dirs(tax: dict[str, Any]) -> list[str]:
    return [t["name"] for t in tax.get("themes", [])]


def format_for(suffix: str) -> str:
    suffix = suffix.lower()
    for name, _desc, suffixes in FORMATS:
        if suffix in suffixes:
            return name
    return "Other"


# ---------------------------------------------------------------- classification

def _hits(text: str, keyword: str) -> int:
    """Word-boundary count. Plain substring counting made 'ai' fire inside 'training' and 'pan' inside
    'Japan', which is how a keyword scorer quietly lies."""
    kw = keyword.strip().lower()
    if not kw:
        return 0
    pattern = r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])"
    return len(re.findall(pattern, text))


def _normalise(text: str) -> str:
    return re.sub(r"[_\-/.]", " ", text.lower())


def classify(path: Path, tax: dict[str, Any], deep: bool = False) -> dict[str, Any]:
    """Theme + client + format, with the evidence that produced them."""
    parts = [p for p in path.parts]
    name = path.stem
    haystack_parts = [p.lower() for p in parts[-4:]]          # near context, not the whole drive path
    context = _normalise(" ".join(haystack_parts))
    filename = _normalise(name)

    scores: dict[str, float] = {t["name"]: 0.0 for t in tax.get("themes", [])}
    weights: dict[str, float] = {t["name"]: 0.0 for t in tax.get("themes", [])}
    reasons: dict[str, list[str]] = {t["name"]: [] for t in tax.get("themes", [])}
    for theme in tax.get("themes", []):
        for kw in theme.get("keywords", []):
            k = kw.lower()
            f_name = _hits(filename, k)
            f_ctx = _hits(context, k)
            if f_name:
                scores[theme["name"]] += 2.0 * f_name
                weights[theme["name"]] += len(k) * f_name      # longer match = more specific
                reasons[theme["name"]].append(f"name:{kw}")
            if f_ctx > f_name:
                scores[theme["name"]] += 0.5 * (f_ctx - f_name)
                weights[theme["name"]] += 0.25 * len(k) * (f_ctx - f_name)
                reasons[theme["name"]].append(f"path:{kw}")

    client = None
    for candidate in sorted(tax.get("clients", []), key=len, reverse=True):
        c = candidate.lower()
        if _hits(filename, c) or any(_hits(p, c) for p in haystack_parts):
            client = candidate
            break

    fmt = format_for(path.suffix)
    lowered = (context + " " + filename)
    sensitive = any(_hits(lowered, h) for h in SENSITIVE_HINTS) or "80 personal" in context

    # Deep mode reads the head of text files and lets the prose vote. It runs before the theme is
    # chosen; a bonus computed after the choice would be decoration.
    if deep and path.suffix.lower() in {".md", ".txt", ".rst", ".csv", ".json", ".jsonl"}:
        try:
            head = _normalise(path.read_text(encoding="utf-8", errors="ignore")[:4000])
            for theme in tax.get("themes", []):
                for kw in theme.get("keywords", []):
                    n = _hits(head, kw.lower())
                    if n:
                        scores[theme["name"]] += 0.25 * min(n, 8)
                        weights[theme["name"]] += 0.1 * len(kw)
                        reasons[theme["name"]].append(f"text:{kw}")
        except Exception:
            pass

    best = max(scores.items(), key=lambda kv: (kv[1], weights.get(kv[0], 0.0))) if scores else ("", 0.0)
    theme, score = best[0], best[1]

    # Anything under an explicit theme folder keeps it, whatever the keywords say.
    pinned = None
    for t in theme_dirs(tax):
        if t.lower() in haystack_parts:
            pinned = t
            theme, score = t, max(score, 3.0)
            reasons[t].append("path:theme")
            break

    # A named client is the strongest single signal there is: client work is theme 10 by definition,
    # and the destination earns a <Client>/ level. It does not outrank an explicit theme folder or a
    # personal-identity hit, both of which are stronger statements than a name in the filename.
    if client and not pinned and not sensitive:
        theme = "10 Client and Engagements"
        score = max(score, 3.0)
        reasons[theme].append(f"client:{client}")

    if sensitive:
        theme = "80 Personal and Identity"
        score = max(score, 3.0)
        reasons[theme].append("name:sensitive")

    confidence = "high" if score >= 3.0 else ("medium" if score >= 1.5 else "low")
    if score <= 0:
        theme = INBOX                        # no evidence is not a theme; say so rather than mislabel
        reasons[INBOX] = []

    return {
        "theme": theme,
        "score": round(score, 2),
        "confidence": confidence,
        "reasons": sorted(set(reasons.get(theme, [])))[:6],
        "client": client,
        "format": fmt,
        "sensitive": sensitive,
    }


def destination_for(path: Path, verdict: dict[str, Any], tax: dict[str, Any]) -> Path:
    base = root() / verdict["theme"]
    if verdict["theme"].startswith("10 ") and verdict.get("client"):
        base = base / verdict["client"]
    return base / verdict["format"] / path.name


def safe_name(dst: Path, digest: str) -> Path:
    """Never overwrite: an existing path with a different hash gets a stable suffix."""
    if not dst.exists():
        return dst
    if dst.is_file() and sha256_file(dst) == digest:
        return dst                      # identical: caller treats this as a duplicate
    stem, suffix = dst.stem, dst.suffix
    for i in range(2, 200):
        candidate = dst.with_name(f"{stem} ({i}){suffix}")
        if not candidate.exists():
            return candidate
    return dst.with_name(f"{stem} [{digest[:8]}]{suffix}")


# ---------------------------------------------------------------- ledger

SCHEMA = """
CREATE TABLE IF NOT EXISTS files (
    id TEXT PRIMARY KEY, sha256 TEXT, size INTEGER, mtime TEXT,
    original_path TEXT, current_path TEXT, theme TEXT, format_class TEXT,
    client TEXT, sensitivity TEXT, confidence TEXT, status TEXT,
    first_seen TEXT, last_seen TEXT
);
CREATE TABLE IF NOT EXISTS moves (
    seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, file_id TEXT, action TEXT,
    src TEXT, dst TEXT, manifest TEXT, verified INTEGER, note TEXT
);
CREATE INDEX IF NOT EXISTS idx_files_path ON files(current_path);
CREATE INDEX IF NOT EXISTS idx_files_theme ON files(theme);
CREATE INDEX IF NOT EXISTS idx_moves_file ON moves(file_id);
"""


def connect() -> sqlite3.Connection:
    registry_dir().mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(ledger_path()))
    conn.executescript(SCHEMA)
    return conn


def record_file(conn: sqlite3.Connection, item: dict[str, Any], status: str) -> str:
    digest = item["sha256"]
    file_id = item.get("id") or digest[:16]
    ts = now_iso()
    row = conn.execute("SELECT first_seen FROM files WHERE id=?", (file_id,)).fetchone()
    first_seen = row[0] if row else ts
    conn.execute(
        "INSERT INTO files (id, sha256, size, mtime, original_path, current_path, theme, format_class,"
        " client, sensitivity, confidence, status, first_seen, last_seen)"
        " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        " ON CONFLICT(id) DO UPDATE SET current_path=excluded.current_path, theme=excluded.theme,"
        " format_class=excluded.format_class, client=excluded.client, status=excluded.status,"
        " last_seen=excluded.last_seen",
        (file_id, digest, item.get("size"), item.get("mtime"), item.get("original_path") or item["src"],
         item.get("dst"), item.get("theme"), item.get("format"), item.get("client"),
         "high" if item.get("sensitive") else "normal", item.get("confidence"), status, first_seen, ts))
    conn.commit()
    return file_id


def journal(entry: dict[str, Any]) -> None:
    registry_dir().mkdir(parents=True, exist_ok=True)
    with journal_path().open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- init

def cmd_init(_args: argparse.Namespace) -> int:
    r = root()
    r.mkdir(parents=True, exist_ok=True)
    for name in [INBOX] + theme_dirs(load_taxonomy()):
        (r / name).mkdir(parents=True, exist_ok=True)
        for sub in {f[0] for f in FORMATS}:
            (r / name / sub).mkdir(parents=True, exist_ok=True)
    registry_dir().mkdir(parents=True, exist_ok=True)
    plans_dir().mkdir(parents=True, exist_ok=True)
    if not taxonomy_path().exists():
        taxonomy_path().write_text(json.dumps(default_taxonomy(), indent=2), encoding="utf-8")
    registry_dir().joinpath("README.md").write_text(
        "# _REGISTRY\n\nNot a document folder — the machinery of organization.\n\n"
        "- `taxonomy.json` — themes, keywords, client names, format classes. Edit freely; the engine\n"
        "  reads it every run.\n"
        "- `ledger.db` — one row per artifact: hash, original path, current path, theme, format, client,\n"
        "  sensitivity, confidence, status. Plus an append-only `moves` table.\n"
        "- `journal.jsonl` — append-only record of every applied move.\n"
        "- `move-plans/` — the plan you approved and the manifest you can roll back from.\n",
        encoding="utf-8")
    connect().close()
    print(f"artifact root : {r}")
    print(f"themes        : {len(theme_dirs(load_taxonomy()))}")
    print(f"formats       : {len(FORMATS)}")
    print(f"registry      : {registry_dir()}")
    return 0


# ---------------------------------------------------------------- scan / plan

def iter_candidates(targets: Iterable[str], limit: int = 0) -> Iterable[Path]:
    seen = 0
    for target in targets:
        p = Path(target)
        if p.is_file():
            yield p
            seen += 1
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if not child.is_file():
                    continue
                if REGISTRY in child.parts or child.name.startswith("~$") or child.name == "desktop.ini":
                    continue
                if any(part in SKIP_DIRS for part in child.parts):
                    continue
                yield child
                seen += 1
                if limit and seen >= limit:
                    return
        if limit and seen >= limit:
            return


def build_items(targets: Iterable[str], tax: dict[str, Any], limit: int = 0,
                deep: bool = False, record: bool = True) -> tuple[list[dict[str, Any]], dict[str, int]]:
    items: list[dict[str, Any]] = []
    counts = {"candidates": 0, "move": 0, "review": 0, "skip_duplicate": 0, "skip_inside": 0,
              "skip_repo": 0}
    conn = connect()
    try:
        for path in iter_candidates(targets, limit):
            counts["candidates"] += 1
            if _within(path, root()):
                counts["skip_inside"] += 1        # already in the artifact tree: never re-classify
                continue
            verdict = classify(path, tax, deep=deep)
            size = path.stat().st_size
            if in_repository(path):
                items.append({
                    "src": str(path), "sha256": None, "size": size,
                    "mtime": datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat(),
                    **verdict, "action": "skip_repo", "dst": None,
                    "reason": "inside a repository — structure belongs to its tooling, not to this engine",
                })
                counts["skip_repo"] = counts.get("skip_repo", 0) + 1
                continue
            if verdict["confidence"] == "low":
                # Nothing is going to move, so nothing needs hashing: on a 40k-file tree the digest
                # pass is what makes a scan feel broken.
                items.append({
                    "src": str(path), "sha256": None, "size": size,
                    "mtime": datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat(),
                    **verdict, "action": "review", "dst": None,
                    "reason": "low confidence — original retained in place, flagged for review",
                })
                counts["review"] += 1
                continue
            digest = sha256_file(path)
            item = {
                "src": str(path), "sha256": digest, "size": size,
                "mtime": datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat(),
                **verdict,
            }
            dst = destination_for(path, verdict, tax)
            final = safe_name(dst, digest)
            if final.exists() and final.is_file() and sha256_file(final) == digest:
                item.update(action="skip_duplicate", dst=str(final),
                            reason="identical file already present at the destination; source left untouched")
                counts["skip_duplicate"] += 1
            else:
                item.update(action="move", dst=str(final), reason="classified")
                counts["move"] += 1
            if record:
                record_file(conn, item, "planned")
            items.append(item)

        # Identical content proposed twice in one run: file the best-named copy, report the rest as
        # duplicates and leave those sources where they are. Deleting a copy is not ours to do.
        groups: dict[str, list[dict[str, Any]]] = {}
        for item in items:
            if item.get("action") == "move":
                groups.setdefault(item["sha256"], []).append(item)
        for group in groups.values():
            if len(group) < 2:
                continue
            group.sort(key=lambda it: (-float(it.get("score") or 0), -len(Path(it["src"]).name)))
            keep = group[0]
            for dup in group[1:]:
                dup["action"] = "skip_duplicate"
                dup["reason"] = f"identical content already being filed as {keep['dst']}"
                dup["dst"] = keep["dst"]
                counts["move"] -= 1
                counts["skip_duplicate"] += 1
        return items, counts
    finally:
        conn.close()


def cmd_scan(args: argparse.Namespace) -> int:
    tax = load_taxonomy()
    items, counts = build_items(args.targets, tax, limit=args.limit, deep=args.deep, record=False)
    by_theme: dict[str, int] = {}
    by_format: dict[str, int] = {}
    for it in items:
        by_theme[it["theme"]] = by_theme.get(it["theme"], 0) + 1
        by_format[it["format"]] = by_format.get(it["format"], 0) + 1
    if args.json:
        print(json.dumps({"counts": counts, "by_theme": by_theme, "by_format": by_format,
                          "items": items}, indent=2))
        return 0
    print(f"candidates      : {counts['candidates']}")
    print(f"would move      : {counts['move']}")
    print(f"needs review    : {counts['review']}")
    print(f"already there   : {counts['skip_duplicate']}")
    print(f"in repositories : {counts.get('skip_repo', 0)}   (left alone: tooling owns that structure)")
    print(f"already in tree : {counts['skip_inside']}")
    print("\nby theme:")
    for name, n in sorted(by_theme.items()):
        print(f"  {name:<38} {n}")
    print("\nby format:")
    for name, n in sorted(by_format.items(), key=lambda kv: -kv[1]):
        print(f"  {name:<20} {n}")
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    tax = load_taxonomy()
    items, counts = build_items(args.targets, tax, limit=args.limit, deep=args.deep)
    plan = {"created": now_iso(), "root": str(root()), "sources": list(args.targets),
            "counts": counts, "items": items}
    plans_dir().mkdir(parents=True, exist_ok=True)
    out = Path(args.out) if args.out else plans_dir() / f"plan-{datetime.now():%Y%m%dT%H%M%S}.json"
    out.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"plan written: {out}")
    print(f"  move {counts['move']} · review {counts['review']} · duplicate {counts['skip_duplicate']}")
    print("  nothing has been moved. Apply with: python organize.py apply \"<plan>\" --yes")
    return 0


# ---------------------------------------------------------------- apply / rollback

def cmd_review(args: argparse.Namespace) -> int:
    """Emit the files the rules could not justify, as a TSV waiting for a judgement."""
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    pending = [i for i in plan.get("items", []) if i.get("action") == "review"]
    out = Path(args.out) if args.out else plans_dir() / f"review-{datetime.now():%Y%m%dT%H%M%S}.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as fh:
        fh.write("src\ttheme\tclient\tformat\tnote\n")
        for item in pending:
            fh.write(f"{item['src']}\t\t{item.get('client') or ''}\t{item['format']}\t\n")
    print(f"{len(pending)} file(s) awaiting a theme -> {out}")
    print("Fill the `theme` column with an exact theme folder name, then:")
    print(f"  python organize.py merge \"{args.plan}\" \"{out}\"")
    return 0


def cmd_merge(args: argparse.Namespace) -> int:
    """Fold judged themes back into the plan, so one apply covers both kinds of decision."""
    import csv

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    tax = load_taxonomy()
    valid = set(theme_dirs(tax))
    decisions: dict[str, dict[str, str]] = {}
    with Path(args.review).open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            theme = (row.get("theme") or "").strip()
            if theme:
                decisions[row["src"]] = row

    changed, rejected = 0, 0
    for item in plan.get("items", []):
        row = decisions.get(item["src"])
        if not row:
            continue
        theme = row["theme"].strip()
        if theme not in valid:
            print(f"  rejected {Path(item['src']).name}: {theme!r} is not a theme folder")
            rejected += 1
            continue
        client = (row.get("client") or "").strip() or item.get("client")
        item["theme"] = theme
        item["client"] = client
        item["confidence"] = "judged"
        item["score"] = 3.0
        item["sha256"] = item.get("sha256") or sha256_file(Path(item["src"]))
        item["action"] = "move"
        item["reason"] = "theme supplied by the operator"
        item["dst"] = str(destination_for(Path(item["src"]),
                                          {"theme": theme, "client": client, "format": item["format"]}, tax))
        changed += 1

    counts = plan.setdefault("counts", {})
    counts["move"] = sum(1 for i in plan["items"] if i.get("action") == "move")
    counts["review"] = sum(1 for i in plan["items"] if i.get("action") == "review")
    out = Path(args.out) if args.out else Path(args.plan).with_name(Path(args.plan).stem + "-judged.json")
    out.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"merged {changed} decision(s), rejected {rejected} -> {out}")
    print(f"  move {counts['move']} · review {counts['review']}")
    print(f"  apply with: python organize.py apply \"{out}\" --yes")
    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    plan_file = Path(args.plan)
    if not plan_file.exists():
        raise SystemExit(f"no plan at {plan_file}")
    plan = json.loads(plan_file.read_text(encoding="utf-8"))
    todo = [i for i in plan.get("items", []) if i.get("action") == "move"]
    print(f"plan  : {plan_file}")
    print(f"root  : {plan.get('root')}")
    print(f"moves : {len(todo)}")
    if not args.yes:
        for i in todo[:20]:
            print(f"  {i['src']}\n    -> {i['dst']}  [{i['theme']} / {i['format']}] {i['confidence']}")
        if len(todo) > 20:
            print(f"  ... and {len(todo) - 20} more")
        print("\nDry preview. Re-run with --yes to execute.")
        return 0

    manifest: dict[str, Any] = {"created": now_iso(), "plan": str(plan_file), "root": plan.get("root"),
                               "applied": [], "skipped": [], "failed": []}
    conn = connect()
    try:
        for item in todo:
            src, dst = Path(item["src"]), Path(item["dst"])
            try:
                assert_source_allowed(src)
                assert_dest_allowed(dst)
                if not src.exists():
                    manifest["skipped"].append({**item, "why": "source disappeared"})
                    continue
                digest = sha256_file(src)
                if digest != item["sha256"]:
                    manifest["skipped"].append({**item, "why": "content changed since the plan was made"})
                    continue
                dst.parent.mkdir(parents=True, exist_ok=True)
                final = safe_name(dst, digest)
                if final.exists() and sha256_file(final) == digest:
                    manifest["skipped"].append({**item, "why": "identical file already at destination"})
                    continue
                shutil.move(str(src), str(final))
                after = sha256_file(final) if final.exists() else ""
                ok = after == digest
                manifest["applied"].append({**item, "dst": str(final), "verified": ok,
                                            "moved_at": now_iso()})
                file_id = record_file(conn, {**item, "dst": str(final)}, "organized" if ok else "verify_failed")
                conn.execute(
                    "INSERT INTO moves (ts, file_id, action, src, dst, manifest, verified, note)"
                    " VALUES (?,?,?,?,?,?,?,?)",
                    (now_iso(), file_id, "move", str(src), str(final), str(plan_file), int(ok), ""))
                conn.commit()
                journal({"ts": now_iso(), "action": "move", "src": str(src), "dst": str(final),
                         "sha256": digest, "verified": ok, "plan": str(plan_file)})
                print(f"  moved  {src.name} -> {final.relative_to(root())}" + ("" if ok else "  [HASH MISMATCH]"))
            except SystemExit as exc:
                manifest["failed"].append({**item, "why": str(exc)})
                print(f"  refused {src}: {exc}")
            except Exception as exc:
                manifest["failed"].append({**item, "why": repr(exc)})
                print(f"  failed {src}: {exc}")
    finally:
        conn.close()

    plans_dir().mkdir(parents=True, exist_ok=True)
    manifest_path = plans_dir() / f"manifest-{datetime.now():%Y%m%dT%H%M%S}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    journal({"ts": now_iso(), "action": "apply", "manifest": str(manifest_path),
             "applied": len(manifest["applied"]), "skipped": len(manifest["skipped"]),
             "failed": len(manifest["failed"])})
    print(f"\napplied {len(manifest['applied'])} · skipped {len(manifest['skipped'])} · failed {len(manifest['failed'])}")
    print(f"manifest: {manifest_path}")
    print(f"rollback: python organize.py rollback \"{manifest_path}\"")
    return 0 if not manifest["failed"] else 1


def cmd_rollback(args: argparse.Namespace) -> int:
    path = Path(args.manifest)
    if not path.exists():
        raise SystemExit(f"no manifest at {path}")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    undo = list(reversed(manifest.get("applied", [])))
    print(f"rolling back {len(undo)} move(s) from {path.name}")
    restored = 0
    for item in undo:
        src, dst = Path(item["src"]), Path(item["dst"])
        if not dst.exists():
            print(f"  skip   {dst} (missing)")
            continue
        if src.exists():
            print(f"  skip   {src} (original path occupied again)")
            continue
        src.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(dst), str(src))
        ok = src.exists() and sha256_file(src) == item["sha256"]
        restored += 1 if ok else 0
        journal({"ts": now_iso(), "action": "rollback", "src": str(dst), "dst": str(src), "verified": ok})
        print(f"  back   {dst.name} -> {src}" + ("" if ok else "  [HASH MISMATCH]"))
    print(f"restored {restored}/{len(undo)}")
    return 0 if restored == len(undo) else 1


# ---------------------------------------------------------------- status

def cmd_status(_args: argparse.Namespace) -> int:
    r = root()
    if not r.exists():
        print(f"artifact root missing: {r}  (run: python organize.py init)")
        return 1
    print(f"artifact root: {r}\n")
    for theme in theme_dirs(load_taxonomy()) + [INBOX]:
        base = r / theme
        if not base.exists():
            continue
        n, size = 0, 0
        for p in base.rglob("*"):
            if p.is_file():
                n += 1
                size += p.stat().st_size
        print(f"  {theme:<38} {n:>6} files  {size / 1048576:>8.1f} MB")
    if ledger_path().exists():
        conn = sqlite3.connect(str(ledger_path()))
        try:
            files = conn.execute("SELECT COUNT(*) FROM files").fetchone()[0]
            moves = conn.execute("SELECT COUNT(*) FROM moves").fetchone()[0]
            dupes = conn.execute("SELECT COUNT(*) FROM files WHERE status='planned'").fetchone()[0]
            recent = conn.execute("SELECT ts, action, src, dst FROM moves ORDER BY seq DESC LIMIT 5").fetchall()
        finally:
            conn.close()
        print(f"\nledger : {files} artifacts · {moves} moves · {dupes} planned-not-applied")
        for ts, action, src, dst in recent:
            print(f"  {ts}  {action:<8} {Path(src).name} -> {Path(dst).parent.name}/{Path(dst).name}")
    return 0


# ---------------------------------------------------------------- cli

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="organize", description="Classify and safely organize artifacts.")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="create the artifact tree, taxonomy and registry").set_defaults(fn=cmd_init)
    sub.add_parser("status", help="counts by theme, ledger totals, recent moves").set_defaults(fn=cmd_status)

    s = sub.add_parser("scan", help="report what a path would become (no writes)")
    s.add_argument("targets", nargs="+")
    s.add_argument("--limit", type=int, default=0)
    s.add_argument("--deep", action="store_true", help="also read the head of text files")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_scan)

    s = sub.add_parser("plan", help="write a move plan (no moves)")
    s.add_argument("targets", nargs="+")
    s.add_argument("--out", default=None)
    s.add_argument("--limit", type=int, default=0)
    s.add_argument("--deep", action="store_true")
    s.set_defaults(fn=cmd_plan)

    s = sub.add_parser("apply", help="execute an approved plan")
    s.add_argument("plan")
    s.add_argument("--yes", action="store_true")
    s.set_defaults(fn=cmd_apply)

    s = sub.add_parser("review", help="export the undecided files as a TSV for judgement")
    s.add_argument("plan")
    s.add_argument("--out", default=None)
    s.set_defaults(fn=cmd_review)

    s = sub.add_parser("merge", help="fold judged themes back into the plan")
    s.add_argument("plan")
    s.add_argument("review")
    s.add_argument("--out", default=None)
    s.set_defaults(fn=cmd_merge)

    s = sub.add_parser("rollback", help="undo every move in a manifest")
    s.add_argument("manifest")
    s.set_defaults(fn=cmd_rollback)
    return p


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.fn(args)


def main(argv: list[str] | None = None) -> int:
    return run(sys.argv[1:] if argv is None else argv)


if __name__ == "__main__":
    raise SystemExit(main())
