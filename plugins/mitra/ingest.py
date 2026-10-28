# Bulk ingest for the MITRA brain: GB-scale documents in, classified memories and a graph out.
#
#   python ingest.py "D:/corpus/**" --corpus mitra-docs [--client PwC] [--embed] [--limit 500]
#
# Three layers per document:
#   chunks    verbatim passages, FTS-indexed, so any sentence can be found again by its wording
#   atomic    one-claim sentences lifted out of those passages, with a ref back to the file
#   graph     entities seen in the text, linked to the chunk that mentions them
#
# Idempotent: every row is keyed by a hash of its text, so a re-run over the same tree inserts nothing.
# Embedding is off by default because a CPU embedder costs ~10 ms per row; turn it on for the small
# high-value sets (memories, decisions) and leave bulk chunks lexical.

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
import time
import types
from pathlib import Path
from typing import Any, Iterable

HERE = Path(__file__).resolve().parent
TEXT_SUFFIXES = {".md", ".txt", ".markdown", ".rst", ".csv", ".json", ".jsonl", ".html", ".htm"}
MAX_FILE_BYTES = 40 * 1024 * 1024

_ORG_SUFFIX = re.compile(r"\b([A-Z][\w&.]+(?:\s+[A-Z][\w&.]+){0,4}\s+(?:Inc|Ltd|LLC|Pvt|Private|Corporation|Corp|Group|Technologies|Solutions|Consulting|Bank|University))\b")
_PROPER = re.compile(r"\b([A-Z][A-Za-z&.]{2,}(?:\s+[A-Z][A-Za-z&.]{2,}){1,3})\b")
_PERSON_HINT = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})\s+(?:is|was|leads|led|joined|owns|runs|manages|works for|reports to)\b")
_DATE = re.compile(r"\b(?:19|20)\d{2}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2}\b")
_NUMBER = re.compile(r"\b\d[\d,]*(?:\.\d+)?%?\b")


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


def iter_files(targets: Iterable[str]) -> Iterable[Path]:
    for target in targets:
        path = Path(target)
        if path.is_dir():
            for p in sorted(path.rglob("*")):
                if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES:
                    yield p
        elif path.is_file():
            yield path


def read_text(path: Path) -> str:
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            return ""
        raw = path.read_bytes()
    except Exception:
        return ""
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            text = raw.decode(enc)
            break
        except Exception:
            continue
    else:
        return ""
    if path.suffix.lower() in (".html", ".htm"):
        text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r"<[^>]+>", " ", text)
    return text


def chunks_of(text: str, size: int = 1200, overlap: int = 150) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    out: list[str] = []
    buf = ""
    for para in paras:
        if len(buf) + len(para) + 2 <= size:
            buf = (buf + "\n\n" + para).strip()
            continue
        if buf:
            out.append(buf)
        while len(para) > size:
            out.append(para[:size])
            para = para[size - overlap:]
        buf = para
    if buf:
        out.append(buf)
    return out


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [" ".join(p.split()) for p in parts if p.strip()]


def atomic_claims(text: str, limit: int = 400) -> list[str]:
    """Sentences that stand alone as a fact: a date, a number, or a named person saying something."""
    out: list[str] = []
    for sent in sentences(text):
        if not 30 <= len(sent) <= 320:
            continue
        if sent.endswith("?"):
            continue
        if not (_DATE.search(sent) or _NUMBER.search(sent) or _PERSON_HINT.search(sent)):
            continue
        out.append(sent)
        if len(out) >= limit:
            break
    return out


def classify(sentence: str) -> str:
    if _PERSON_HINT.search(sentence):
        return "individual"
    if _DATE.search(sentence) and _NUMBER.search(sentence):
        return "atomic"
    return "atomic"


_NAME_DENY = set("""this that these those there here it its they them we us you your he she his her
i me my what which who whom when where why how and but or if then than also such other another
good fit example output below above note see using use used can could should would will may
the a an of to in on for with as at by from""".split())


def _all_name_denied(name: str) -> bool:
    words = [w for w in name.lower().replace("-", " ").split() if w]
    return bool(words) and all(w in _NAME_DENY for w in words)


def clean_name(raw: str) -> str:
    """A name is one line, no trailing sentence punctuation, no sentence fragments."""
    name = raw.replace("\r", " ").replace("\n", " ").strip()
    name = re.sub(r"\s+", " ", name)
    name = name.strip(" .,;:'\"()[]-")
    if ". " in name or "  " in name or not name:
        return ""
    if len(name.split()) > 5:
        return ""
    if name.lower() in _NAME_DENY or _all_name_denied(name):
        return ""
    return name


def entities_of(text: str) -> list[tuple[str, str]]:
    """(name, type) pairs, deduplicated, longest form first."""
    found: dict[str, str] = {}
    for match in _ORG_SUFFIX.finditer(text):
        name = clean_name(match.group(1))
        if name:
            found.setdefault(name, "organisation")
    for match in _PERSON_HINT.finditer(text):
        name = clean_name(match.group(1))
        if name:
            found.setdefault(name, "person")
    counts: dict[str, int] = {}
    for match in _PROPER.finditer(text):
        name = clean_name(match.group(1))
        if not name or name.lower().startswith(("the ", "this ", "that ")):
            continue
        counts[name] = counts.get(name, 0) + 1
    # a concept earns a node only when the document returns to it; one-off capitalised phrases are noise
    for name, count in counts.items():
        if count >= 2:
            found.setdefault(name, "concept")
    return list(found.items())


def _all_denied(name: str) -> bool:
    words = [w for w in name.lower().replace("-", " ").split() if w]
    return bool(words) and all(w in DENY for w in words)


def run_ingest(targets: list[str], corpus: str, client: str | None = None,
               default_class: str | None = None, embed: bool = False, limit: int = 0,
               dry_run: bool = False, quiet: bool = False) -> dict[str, int]:
    """Ingest a set of files/directories and return the counters. No argument parsing."""
    memory = _load("memory")
    provider = memory.MitraSQLProvider()
    provider.initialize("ingest")

    files = list(iter_files(targets))
    if limit:
        files = files[:limit]
    if not quiet:
        print(f"files: {len(files)}  corpus: {corpus}  client: {client or '-'}  embed: {embed}")

    counts = {"files": 0, "chunks": 0, "atomic": 0, "entities": 0, "relations": 0, "skipped": 0}
    started = time.time()
    for index, path in enumerate(files, 1):
        text = read_text(path)
        if not text.strip():
            counts["skipped"] += 1
            continue
        counts["files"] += 1
        ref = str(path)
        for chunk in chunks_of(text):
            if dry_run or provider.add(chunk, "chunk", corpus, table="chunks", embed=embed,
                              memory_class="semantic", ref=ref, confidence=0.9):
                counts["chunks"] += 1

        seen_entities: set[str] = set()
        for name, kind in entities_of(text):
            if name in seen_entities:
                continue
            seen_entities.add(name)
            if dry_run:
                counts["entities"] += 1
                continue
            provider._graph.upsert(name, kind, ts=time.time())
            if provider._graph.relate(name, "mentioned_in", client or corpus,
                                      memory_hash=memory._hash(ref), evidence=ref,
                                      confidence=0.5, ts=time.time()):
                counts["relations"] += 1
            counts["entities"] += 1

        for sentence in atomic_claims(text):
            cls = default_class or classify(sentence)
            target = "enterprise" if client else "memories"
            subject = client if client else None
            if dry_run:
                counts["atomic"] += 1
                continue
            if provider.add(sentence, cls, "corpus", table=target, embed=embed,
                            memory_class=cls, subject=subject, ref=ref, confidence=0.6,
                            source_tier="e4"):
                counts["atomic"] += 1
        if not quiet and index % 250 == 0:
            rate = counts["chunks"] + counts["atomic"]
            print(f"  {index}/{len(files)} files  chunks={counts['chunks']} atomic={counts['atomic']} "
                  f"entities={counts['entities']}  {rate / max(1, time.time() - started):.0f} rows/s")

    provider.shutdown()
    return counts


def main() -> int:
    ap = argparse.ArgumentParser(description="Ingest documents into classified brain shards")
    ap.add_argument("targets", nargs="+", help="files or directories")
    ap.add_argument("--corpus", required=True, help="chunk shard name, e.g. mitra-docs or pwc-2026")
    ap.add_argument("--client", default=None, help="route atomic/individual memories to enterprise/<client>.db")
    ap.add_argument("--class", dest="default_class", default=None, help="force a class for atomic rows")
    ap.add_argument("--embed", action="store_true", help="compute vectors (slow; off by default)")
    ap.add_argument("--limit", type=int, default=0, help="stop after N files")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    counts = run_ingest(args.targets, args.corpus, client=args.client,
                        default_class=args.default_class, embed=args.embed,
                        limit=args.limit, dry_run=args.dry_run)
    print("done:", json.dumps(counts))
    if not args.dry_run:
        print("refresh the folder summary with: python build_shards.py --manifest-only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
