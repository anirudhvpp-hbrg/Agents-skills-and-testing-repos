# internalize — one command that turns old material into brain memory.
#
#   python internalize.py --list
#   python internalize.py --source meetings
#   python internalize.py --all
#   python internalize.py "<folder or file>" --corpus my-corpus [--client "Client Name"]
#
# Pipeline per source: ingest (chunks + atomic/individual memories + graph) -> classify anything
# unclassified -> graph hygiene -> regenerate MANIFEST -> record the run in sources.json.
# Idempotent throughout: re-running a source adds nothing and only refreshes the graph.

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def _load(name: str):
    pkg_name = "_mitra_bundle"
    if pkg_name not in sys.modules:
        pkg = types.ModuleType(pkg_name)
        pkg.__path__ = [str(HERE)]
        sys.modules[pkg_name] = pkg
    mod_name = pkg_name + "." + name
    if mod_name in sys.modules:
        return sys.modules[mod_name]
    spec = importlib.util.spec_from_file_location(mod_name, HERE / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def registry_path() -> Path:
    shards = _load("shards")
    return Path(shards.DEFAULT_ROOT) / "sources.json"


def default_sources() -> dict:
    home = Path.home() / "Dropbox"
    return {
        "deep-capabilities": {"path": str(home / "1. Deep Capabilities"), "corpus": "deep-capabilities",
                              "client": None, "note": "codex docs, standards, capability specs"},
        "meetings": {"path": str(home / "Meeting, Transcripts and Recordings"), "corpus": "meetings",
                     "client": None, "note": "meeting notes and transcripts"},
        "key-docs": {"path": str(home / "All key docs"), "corpus": "key-docs",
                     "client": None, "note": "the standing reference set"},
        "prompts": {"path": str(home / "2. Mitra & AP Prompts & Capabilities"), "corpus": "prompts",
                    "client": None, "note": "prompt and capability library"},
    }


def load_registry() -> dict:
    path = registry_path()
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    reg = default_sources()
    path.write_text(json.dumps(reg, indent=2), encoding="utf-8")
    return reg


def save_registry(reg: dict) -> None:
    registry_path().write_text(json.dumps(reg, indent=2), encoding="utf-8")


def _stored_counts(corpus: str, client: str | None) -> dict:
    """Rows that actually exist for this corpus/client now, not just what this run inserted."""
    import sqlite3

    shards = _load("shards")
    root = Path(shards.DEFAULT_ROOT)
    out = {"chunks": 0, "memories": 0}

    def count(db: Path, table: str) -> int:
        try:
            conn = sqlite3.connect(str(db))
            value = int(conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
            conn.close()
            return value
        except Exception:
            return 0

    out["chunks"] = count(root / "chunks" / (shards.slug(corpus) + ".db"), "chunks")
    if client:
        out["memories"] = count(root / "enterprise" / (shards.slug(client) + ".db"), "enterprise")
    else:
        out["memories"] = count(root / "core" / "memories.db", "memories")
    return out


def internalize(name: str, entry: dict, embed: bool = False, limit: int = 0,
                dry_run: bool = False) -> dict:
    ingest = _load("ingest")
    path = Path(entry["path"])
    if not path.exists():
        print(f"[{name}] missing path: {path}")
        return {}
    print(f"[{name}] {path} -> corpus={entry.get('corpus', name)} client={entry.get('client')}")
    started = time.time()
    counts = ingest.run_ingest([str(path)], entry.get("corpus", name), client=entry.get("client"),
                               embed=embed, limit=limit, dry_run=dry_run, quiet=False)
    if dry_run:
        return counts

    try:
        _load("classify_existing").run()
    except Exception as exc:
        print(f"[{name}] classify step failed: {exc}")
    try:
        _load("cleanup_graph").run()
    except Exception as exc:
        print(f"[{name}] graph cleanup failed: {exc}")
    shards_mod = _load("shards")
    build = _load("build_shards")
    store = shards_mod.ShardStore()
    build.write_manifest(store)
    store.close()

    stored = _stored_counts(entry.get("corpus", name), entry.get("client"))
    entry["stored"] = stored
    entry["last_run"] = time.strftime("%Y-%m-%d %H:%M")
    entry["last_counts"] = counts
    entry["seconds"] = round(time.time() - started, 1)
    reg = load_registry()
    reg[name] = entry
    save_registry(reg)
    print(f"[{name}] done in {entry['seconds']}s: {json.dumps(counts)}")
    return counts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Internalize old material into the brain")
    ap.add_argument("target", nargs="?", help="a file or directory, or a source name with --source")
    ap.add_argument("--source", default=None, help="a named source from sources.json")
    ap.add_argument("--all", action="store_true", help="run every source in sources.json")
    ap.add_argument("--list", action="store_true", help="show known sources and their last run")
    ap.add_argument("--corpus", default=None)
    ap.add_argument("--client", default=None)
    ap.add_argument("--embed", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    reg = load_registry()

    if args.list or (not args.all and not args.source and not args.target):
        print(f"{'source':<22}{'last run':<18}{'rows':<22}path")
        for key, entry in reg.items():
            stored = entry.get("stored") or {}
            rows = f"c{stored.get('chunks', 0)}/a{stored.get('memories', 0)}"
            print(f"{key:<22}{entry.get('last_run', '-'):<18}{rows:<22}{entry.get('path', '')}")
        return 0

    if args.all:
        for key, entry in reg.items():
            internalize(key, dict(entry), embed=args.embed, limit=args.limit, dry_run=args.dry_run)
        return 0

    if args.source:
        if args.source not in reg:
            print("unknown source:", args.source, "known:", ", ".join(reg))
            return 2
        internalize(args.source, dict(reg[args.source]), embed=args.embed, limit=args.limit,
                    dry_run=args.dry_run)
        return 0

    if not args.corpus:
        print("--corpus is required when internalizing an arbitrary path")
        return 2
    internalize(Path(args.target).name, {"path": args.target, "corpus": args.corpus,
                                         "client": args.client}, embed=args.embed,
                limit=args.limit, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
