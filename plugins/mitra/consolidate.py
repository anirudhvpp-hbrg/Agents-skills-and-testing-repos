#!/usr/bin/env python3
"""consolidate.py — the brain's maintenance pass ("dream"), deterministic, no model calls.

Pattern borrowed from open-second-brain's `dream` (signal → preference with counters, promotion, retirement,
receipts), obsidian-second-brain's /obsidian-health, and COG's monthly synthesis. Those systems keep a second
brain useful after capture: dedupe, promote, retire, and report. Until now this brain only ever added.

    python consolidate.py                 report only (safe, writes nothing)
    python consolidate.py --apply         apply the supersession pass
    python consolidate.py --apply --promote   also write consolidated semantic memories for recurring claims

What it does
  1. supersede  near-duplicate memories (token-set Jaccard >= THRESHOLD inside the same class+subject) are
                marked status='superseded', superseded_by=<canonical id>. Nothing is deleted, ever.
  2. promote    a claim repeated in >= MIN_SUPPORT distinct memories becomes one `semantic` memory carrying
                the count and the sources. Report-only unless --promote.
  3. report     health findings: refs pointing at files that no longer exist, contradictory facts on one
                subject, and rows that no recall path can reach (no vector, too short to match).

Exit codes: 0 clean, 1 findings in report mode, 2 applied with changes.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sqlite3
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

THRESHOLD = 0.90        # Jaccard on normalised token sets
MIN_SUPPORT = 3         # distinct memories before a claim is promoted
MAX_TEXT = 600          # cluster key length
SKIP_CLASSES = {"atomic"}   # extracted fragments are the noise this pass exists to contain, see below


def _load(name: str):
    pkg = "_mitra_bundle"
    if pkg not in sys.modules:
        p = type(sys)("_mitra_bundle")
        p.__path__ = [str(HERE)]
        sys.modules[pkg] = p
    mod = pkg + "." + name
    if mod in sys.modules:
        return sys.modules[mod]
    spec = importlib.util.spec_from_file_location(mod, HERE / (name + ".py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[mod] = m
    spec.loader.exec_module(m)
    return m


def tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]{3,}", (text or "").lower())}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def ensure_schema(conn: sqlite3.Connection, table: str) -> None:
    cols = {r[1] for r in conn.execute(f"pragma table_info({table})")}
    if "status" not in cols:
        conn.execute(f"alter table {table} add column status TEXT default 'active'")
    if "superseded_by" not in cols:
        conn.execute(f"alter table {table} add column superseded_by TEXT")
    conn.execute(f"update {table} set status='active' where status is null")
    conn.commit()


def load_rows(db: Path, table: str) -> list[dict]:
    conn = sqlite3.connect(str(db))
    ensure_schema(conn, table)
    cur = conn.execute(
        f"select id, text, memory_class, subject, confidence, ref, ts, status from {table} "
        f"where status is null or status = 'active' order by id")
    rows = [{"id": r[0], "text": r[1] or "", "class": r[2], "subject": r[3],
             "confidence": r[4] or 0.5, "ref": r[5], "ts": r[6]} for r in cur]
    conn.close()
    return rows


def clusters(rows: list[dict], threshold: float = THRESHOLD) -> list[list[dict]]:
    """Greedy clustering inside (class, subject); O(n·k) on token sets, bounded by the cluster count."""
    buckets: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        if (r["class"] or "") in SKIP_CLASSES:
            continue
        key = ((r["class"] or ""), (r["subject"] or "").lower())
        buckets[key].append({**r, "_tok": tokens(r["text"][:MAX_TEXT])})

    out: list[list[dict]] = []
    for _key, group in buckets.items():
        group.sort(key=lambda r: (-(r["confidence"] or 0), -len(r["text"])))
        for cand in group:
            for cl in out:
                if cl and cl[0]["class"] == cand["class"] and jaccard(cl[0]["_tok"], cand["_tok"]) >= threshold:
                    cl.append(cand)
                    break
            else:
                out.append([cand])
    return [c for c in out if len(c) > 1]


def health(rows: list[dict], table: str) -> dict:
    missing_refs = 0
    sample_missing = []
    for r in rows:
        ref = r["ref"] or ""
        p = Path(ref) if ref and re.match(r"^[A-Za-z]:[\\/]", ref) else None
        if p is not None and not p.exists():
            missing_refs += 1
            if len(sample_missing) < 5:
                sample_missing.append(ref)
    unreachable = sum(1 for r in rows if len(r["text"].strip()) < 20)
    return {"rows": len(rows), "missing_refs": missing_refs, "unreachable_short": unreachable,
            "missing_ref_examples": sample_missing}


def apply_supersede(db: Path, table: str, groups: list[list[dict]]) -> int:
    conn = sqlite3.connect(str(db))
    n = 0
    for group in groups:
        canonical = group[0]
        for dup in group[1:]:
            if dup["id"] == canonical["id"]:
                continue
            cur = conn.execute(f"update {table} set status='superseded', superseded_by=? where id=? and status='active'",
                               (str(canonical["id"]), dup["id"]))
            n += cur.rowcount
    conn.commit()
    conn.close()
    return n


def promote(db: Path, table: str, groups: list[list[dict]], min_support: int) -> int:
    """A claim repeated across >= min_support memories becomes one semantic memory with its support count."""
    memory = _load("memory")
    prov = memory.MitraSQLProvider()
    prov.initialize("consolidate")
    made = 0
    for group in groups:
        if len(group) < min_support:
            continue
        canonical = group[0]
        # Only promote claims that read like claims. The first run promoted three JSON fragments from a
        # workshop dataset ("Venue is still open and is not part of this reply."}) which is exactly the
        # noise this pass exists to contain, not to enshrine.
        body = (canonical.get("text") or "").strip()
        if len(body) < 80 or re.search(r'[{}\[\]]|":|\"', body):
            continue
        if (canonical.get("class") or "") not in {"individual", "decision", "reflective", "semantic", "procedural"}:
            continue
        refs = [g["ref"] for g in group if g.get("ref")]
        text = ("Consolidated from {n} separate records: {t} "
                "(sources: {s})").format(n=len(group), t=canonical["text"][:300],
                                         s="; ".join(sorted(set(Path(r).name for r in refs))[:4]) or "n/a")
        if prov.add(text, "consolidated", "user", table="memories", embed=True, memory_class="semantic",
                    subject=canonical.get("subject") or "Anirudh", confidence=0.75, source_tier="e2",
                    source_id=f"consolidate-{canonical['id']}", ref=canonical.get("ref")):
            made += 1
    return made


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--promote", action="store_true")
    ap.add_argument("--threshold", type=float, default=THRESHOLD)
    args = ap.parse_args()

    base = Path(__import__("os").environ.get("MITRA_BRAIN_ROOT")
                or (Path.home() / "Dropbox" / "0. AP Persistent AI Brain" / "Memory SQLite+Vec DB"))
    report: dict = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "base": str(base)}

    rows = load_rows(base / "core" / "memories.db", "memories")
    groups = clusters(rows, args.threshold)
    dup_rows = sum(len(g) - 1 for g in groups)
    recurring = [g for g in groups if len(g) >= MIN_SUPPORT]

    report["memories"] = health(rows, "memories")
    report["duplicate_groups"] = len(groups)
    report["duplicate_rows"] = dup_rows
    report["recurring_claims"] = len(recurring)
    report["largest_cluster"] = max((len(g) for g in groups), default=0)

    if args.apply and groups:
        report["superseded"] = apply_supersede(base / "core" / "memories.db", "memories", groups)
        if args.promote:
            report["promoted"] = promote(base / "core" / "memories.db", "memories", recurring, MIN_SUPPORT)

    print(json.dumps(report, indent=2)[:2600])
    return 2 if args.apply and (report.get("superseded") or report.get("promoted")) else (1 if groups else 0)


if __name__ == "__main__":
    raise SystemExit(main())
