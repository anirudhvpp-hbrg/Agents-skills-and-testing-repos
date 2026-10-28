"""Scan one folder and write a plan plus an index. Never moves or deletes."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

SKIP_EXT = {
    ".db", ".sqlite", ".wal", ".db-shm", ".db-wal", ".sqlite-shm", ".sqlite-wal",
}
TEXT_EXT = {".txt", ".md", ".csv", ".json", ".py", ".js", ".ts"}
IDENTITY_TOKENS = ("aadhaar", "aadhar", "pan", "passport", "selfie")
SECRET_NAME = re.compile(r"(api|token|secret|credential)", re.I)
KW = {
    "finance": re.compile(r"\b(finance|financial|salary|invoice|tax|loan|bank|payment)\b", re.I),
    "legal": re.compile(r"\b(legal|affidavit|statute|compliance)\b", re.I),
    "contracts": re.compile(r"\b(contract|agreement|nda)\b", re.I),
    "proposals": re.compile(r"\b(proposal|sow|statement of work)\b", re.I),
    "meetings": re.compile(r"\b(meeting|minutes|agenda|attendees)\b", re.I),
}
DEFAULT_OUT = r"C:\Users\aniru\Downloads\Mitra Artifacts"
REPARSE = 0x400
INVALID = 0xFFFFFFFF


def is_reparse(path: str) -> bool:
    if os.path.islink(path):
        return True
    if os.name != "nt":
        return False
    import ctypes
    attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
    if attrs == INVALID:
        return False
    return bool(attrs & REPARSE)


def is_forbidden(path: str) -> str | None:
    abs_p = os.path.abspath(path)
    home = os.path.abspath(os.path.expanduser("~"))
    profile = os.path.abspath(os.environ.get("USERPROFILE", home))
    if os.path.normcase(abs_p) in {os.path.normcase(home), os.path.normcase(profile)}:
        return "home or profile"
    drive, tail = os.path.splitdrive(abs_p)
    if drive and tail in ("\\", "/"):
        return "drive root"
    if abs_p in ("/", "\\"):
        return "system root"
    return None


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def retain_key(rel: str):
    name = rel.split("/")[-1].lower()
    copyish = 1 if re.search(r"\bcopy\b", name) else 0
    return (copyish, rel.count("/"), len(rel), rel.lower())


def safe_dest(dest: str, taken: set[str]) -> str:
    if dest not in taken:
        taken.add(dest)
        return dest
    base, ext = os.path.splitext(dest)
    n = 2
    while True:
        cand = f"{base} ({n}){ext}"
        if cand not in taken:
            taken.add(cand)
            return cand
        n += 1


def scan(root: str) -> dict:
    files = []
    empty_dirs = []
    skipped = []
    errors = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        kept = []
        for name in dirnames:
            full = os.path.join(dirpath, name)
            if is_reparse(full):
                skipped.append({"path": os.path.relpath(full, root), "reason": "reparse"})
                continue
            kept.append(name)
        dirnames[:] = kept
        visible = []
        for name in filenames:
            full = os.path.join(dirpath, name)
            if is_reparse(full):
                skipped.append({"path": os.path.relpath(full, root), "reason": "reparse"})
                continue
            visible.append(name)
        rel_dir = os.path.relpath(dirpath, root)
        if rel_dir != "." and not kept and not visible:
            empty_dirs.append(rel_dir.replace("\\", "/"))
        for name in visible:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root).replace("\\", "/")
            ext = os.path.splitext(name)[1].lower()
            if ext in SKIP_EXT:
                skipped.append({"path": rel, "reason": "runtime"})
                continue
            try:
                st = os.stat(full, follow_symlinks=False)
                digest = sha256(full)
            except OSError as exc:
                errors.append({"path": rel, "error": str(exc)})
                continue
            files.append({
                "rel": rel,
                "name": name,
                "ext": ext or "(none)",
                "size": st.st_size,
                "sha256": digest,
            })
    return {
        "files": files,
        "empty_dirs": empty_dirs,
        "skipped": skipped,
        "errors": errors,
    }


def keyword_hit(root: str, row: dict):
    if row["ext"] not in TEXT_EXT:
        return None
    if SECRET_NAME.search(row["name"]) or row["name"].startswith("."):
        return "skipped_secret_name"
    if row["size"] > 200_000:
        return "skipped_large"
    path = os.path.join(root, row["rel"].replace("/", os.sep))
    try:
        text = open(path, encoding="utf-8", errors="ignore").read(8000)
    except OSError:
        return "unreadable"
    return [name for name, rx in KW.items() if rx.search(text)]


def build(root: str, scanned: dict) -> dict:
    files = scanned["files"]
    groups: dict[str, list[str]] = {}
    for row in files:
        groups.setdefault(row["sha256"], []).append(row["rel"])
    quarantine = {}
    for digest, paths in groups.items():
        if len(paths) < 2:
            continue
        keep = sorted(paths, key=retain_key)[0]
        for path in paths:
            if path != keep:
                quarantine[path] = {"sha256": digest, "retain": keep}
    hits = {}
    taken = {row["rel"] for row in files}
    moves = []
    index_rows = []
    for row in sorted(files, key=lambda item: item["rel"].lower()):
        rel = row["rel"]
        if rel in quarantine:
            dest = f"_cartographer_quarantine/{quarantine[rel]['sha256']}/{row['name']}"
            kind = "quarantine"
        else:
            # Destinations are a stub. The skill classifies; do not emit _review moves.
            dest, kind = None, "scan_only"
        final = safe_dest(dest, taken) if dest else None
        if final:
            moves.append({
                "from": rel,
                "to": final,
                "kind": kind,
                "sha256": row["sha256"],
                "size": row["size"],
                "retain": quarantine.get(rel, {}).get("retain"),
            })
        index_rows.append({
            "path": rel,
            "ext": row["ext"],
            "size": row["size"],
            "sha256": row["sha256"],
            "action": kind,
            "to": final,
        })
    leaving = {item["from"] for item in moves}
    arriving = [item["to"] for item in moves if item["kind"] != "quarantine"]
    final_files = [row["rel"] for row in files if row["rel"] not in leaving] + arriving
    occupied = set()
    for rel in final_files:
        acc = []
        for part in rel.split("/")[:-1]:
            acc.append(part)
            occupied.add("/".join(acc))
    all_dirs = set(scanned["empty_dirs"])
    for row in files:
        acc = []
        for part in row["rel"].split("/")[:-1]:
            acc.append(part)
            all_dirs.add("/".join(acc))
    projected = sorted(path for path in all_dirs if path not in occupied)
    already = [path for path in scanned["empty_dirs"] if path in projected]
    return {
        "files": files,
        "moves": moves,
        "index": index_rows,
        "projected_empty": projected,
        "already_empty": already,
        "keyword_hits": {key: value for key, value in hits.items() if value},
        "skipped": scanned["skipped"],
        "errors": scanned["errors"],
    }


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: scan_plan.py <folder> [artifacts-dir]")
        return 2
    root = os.path.abspath(argv[1])
    reason = is_forbidden(root)
    if reason:
        print("refused", reason, root)
        return 2
    if not os.path.isdir(root):
        print("refused not a folder", root)
        return 2
    out_dir = argv[2] if len(argv) > 2 else DEFAULT_OUT
    os.makedirs(out_dir, exist_ok=True)
    scanned = scan(root)
    built = build(root, scanned)
    day = datetime.now().strftime("%Y-%m-%d")
    stamp = hashlib.sha256(
        f"{root}|{len(built['files'])}|{sum(row['size'] for row in built['files'])}".encode()
    ).hexdigest()[:8]
    plan_id = f"fo-{day.replace('-', '')}-{stamp}"
    plan_path = os.path.join(out_dir, f"{day} file-organize-plan.json")
    index_path = os.path.join(out_dir, f"{day} file-organize-index.md")
    classify = [m for m in built["moves"] if m["kind"] == "classify"]
    review = [m for m in built["moves"] if m["kind"] == "review"]
    quar = [m for m in built["moves"] if m["kind"] == "quarantine"]
    plan = {
        "plan_id": plan_id,
        "root": root,
        "written_at": datetime.now(timezone.utc).isoformat(),
        "nothing_moved": True,
        "counts": {
            "files_indexed": len(built["files"]),
            "bytes": sum(row["size"] for row in built["files"]),
            "classification_moves": len(classify),
            "review_moves": len(review),
            "exact_duplicate_quarantines": len(quar),
            "empty_folders_to_relocate": len(built["projected_empty"]),
            "already_empty": len(built["already_empty"]),
            "empty_only_after_quarantine": len(built["projected_empty"]) - len(built["already_empty"]),
            "retained_in_place": sum(1 for row in built["index"] if row["action"] == "scan_only"),
        },
        "notes": [
            "Scan only. Do not apply the old classify or review destinations; the skill classifies.",
            "Quarantine is byte-identical SHA-256 only. The copy without 'copy' in the name is retained.",
            "_cartographer_delete is a holding path, not a deletion. Nothing has been moved.",
            "A folder is projected-empty only after arrivals as well as departures. Children before parents.",
        ],
        "classification_moves": classify,
        "review_moves": review,
        "duplicate_quarantines": quar,
        "empty_folders": [
            {"from": path, "to": "_cartographer_delete/" + path} for path in built["projected_empty"]
        ],
        "keyword_hits": built["keyword_hits"],
        "skipped": built["skipped"],
        "errors": built["errors"],
        "index": built["index"],
    }
    with open(plan_path, "w", encoding="utf-8") as handle:
        json.dump(plan, handle, indent=2)
    lines = [
        "# Index",
        "",
        "Plan id: " + plan_id,
        "Root: " + root,
        "Nothing moved.",
        "",
        "path | ext | bytes | action | to | sha256",
        "--- | --- | --- | --- | --- | ---",
    ]
    for row in built["index"]:
        lines.append(" | ".join([
            row["path"], row["ext"], str(row["size"]), row["action"], row["to"] or "", row["sha256"],
        ]))
    with open(index_path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    counts = plan["counts"]
    print("plan_id", plan_id)
    print("classification_moves", counts["classification_moves"])
    print("exact_duplicate_quarantines", counts["exact_duplicate_quarantines"])
    print("empty_folders_to_relocate", counts["empty_folders_to_relocate"])
    print("already_empty", counts["already_empty"])
    print("empty_only_after_quarantine", counts["empty_only_after_quarantine"])
    print("plan", plan_path)
    print("index", index_path)
    print("nothing_moved", True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
