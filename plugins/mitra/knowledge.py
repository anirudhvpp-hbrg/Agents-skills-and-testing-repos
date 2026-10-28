#!/usr/bin/env python3
"""knowledge.py — turn the graph into pages a person can read, and keep them compounding.

Why pages and not more chunks: second-brain-os makes the argument that RAG does its work at query time, every
time, from scratch, while a wiki does it once at ingest and reuses it — so the tenth document improves the page
the first nine built, contradictions become visible instead of hiding in unretrieved chunks, and every answer
carries a source a reader can open. This brain had chunks and an entity index; it had no pages.

    python knowledge.py build [--min-mentions 5]   write Knowledge/entities/**/*.md + Knowledge/INDEX.md
    python knowledge.py reflect                      co-mention edges, contradictions, dormancy, REFLECTIONS.md
    python knowledge.py all

Design rules taken from the research:
  · identity ≠ mention ≠ node (GraphRAG entity resolution): a page is a canonical record, mentions stay evidence.
  · resolve conservatively. A merge needs alias or exact-name evidence, and every page keeps its evidence lines.
  · measure the delta, not the prose: `reflect` appends counts to REFLECTIONS.md every run.
  · generated files say so at the top; nothing here is meant to be hand-edited except the "Notes" section.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sqlite3
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = Path(__import__("os").environ.get("MITRA_BRAIN_ROOT")
            or (Path.home() / "Dropbox" / "0. AP Persistent AI Brain" / "Memory SQLite+Vec DB"))
OUT = BASE.parent / "Knowledge"
ENT = OUT / "entities"
INDEX = OUT / "INDEX.md"
REFLECT = OUT / "REFLECTIONS.md"
DEFAULT_MIN = 5
DORMANT_DAYS = 90
NAMES: dict[str, str] = {}   # key -> display name, filled by build()


NOISE_START = ("and ", "the ", "what ", "key ", "how ", "when ", "this ", "that ", "all ", "no ", "yes ",
               "it ", "we ", "they ", "if ", "but ", "so ", "then ", "which ", "who ", "why ")
NOISE_WORDS = {"identified", "actions", "summary", "notes", "details", "table", "figure", "appendix",
               "unknown", "unidentified", "none", "null", "n a", "etc"}


def is_real_entity(name: str) -> bool:
    """The graph was built by regex extraction, so it carries phrases as if they were entities.

    'And Anirudh', 'What Ani', 'Key Actions Identified' are not things that can own evidence, and a page for
    them teaches a reader to distrust the index. Reject anything that fails a name test rather than ranking
    around it later.
    """
    n = " ".join((name or "").split())
    if not (2 <= len(n) <= 60):
        return False
    low = n.lower()
    if low.startswith(NOISE_START):
        return False
    if any(w in NOISE_WORDS for w in low.replace("-", " ").split()):
        return False
    if "\\" in n or "/" in n or n.startswith("C:"):
        return False
    if not n[0].isupper():
        return False
    if n.replace(".", "").replace("-", "").isdigit():
        return False
    return True


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-") or "untitled"


def conn(name: str) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{BASE / name}?mode=ro", uri=True)


def entities(min_mentions: int) -> list[dict]:
    c = conn("graph/entities.db")
    rows = c.execute(
        "select key, name, type, coalesce(aliases,''), coalesce(summary,''), first_ts, last_ts, coalesce(mentions,0) "
        "from entities where coalesce(mentions,0) >= ? order by mentions desc", (min_mentions,)).fetchall()
    c.close()
    out = []
    for r in rows:
        if not is_real_entity(r[1]):
            continue
        out.append({"key": r[0], "name": r[1], "type": r[2] or "concept", "aliases": r[3], "summary": r[4],
                    "first": r[5], "last": r[6], "mentions": r[7]})
    return out


def load_graph() -> tuple[dict[str, list[dict]], dict[str, list[tuple[str, int]]]]:
    """One pass over relations: evidence per entity, and co-mention counts.

    The first version ran a join per entity and did not finish inside seven minutes on 17k relations. Both
    lookups want the same rows, so read them once.
    """
    c = conn("graph/relations.db")
    rows = c.execute("select src, memory_hash, evidence, ts from relations").fetchall()
    c.close()
    evidence: dict[str, list[dict]] = defaultdict(list)
    by_memory: dict[str, set[str]] = defaultdict(set)
    seen: dict[str, set[str]] = defaultdict(set)
    for src, h, ev, ts in rows:
        if not src:
            continue
        by_memory[str(h)].add(src)
        if ev:
            norm = " ".join(str(ev).split())[:400]
            k = norm.lower()
            if k in seen[src]:
                continue
            seen[src].add(k)
            evidence[src].append({"text": norm, "hash": h, "ts": ts})
    for _src, items in evidence.items():
        items.sort(key=lambda e: -(float(e["ts"] or 0)))
    co: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for _h, srcs in by_memory.items():
        s = sorted(srcs)
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                co[s[i]][s[j]] += 1
                co[s[j]][s[i]] += 1
    return evidence, {k: sorted(v.items(), key=lambda kv: -kv[1]) for k, v in co.items()}


CHUNK_SHARDS = sorted((BASE / "chunks").glob("*.db")) if (BASE / "chunks").exists() else []


def sentence_around(text: str, name: str, width: int = 150) -> str | None:
    m = re.search(re.escape(name), text or "", re.IGNORECASE)
    if not m:
        return None
    start = max(0, m.start() - width // 2)
    end = min(len(text), m.end() + width)
    frag = " ".join(text[start:end].split())
    # trim to the nearest sentence edges inside the window
    frag = re.sub(r"^[^.!?\n]{0,40}[.!?]\s+", "", frag) if frag[:40].count(" ") > 3 else frag
    return frag[:300]


def snippet_evidence(name: str, limit: int = 5) -> list[dict]:
    """What the entity actually appears in, quoted — the point of a page is readable evidence."""
    out, seen = [], set()
    q = '"' + name.replace('"', "") + '"'
    for db in CHUNK_SHARDS:
        if len(out) >= limit:
            break
        try:
            c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            rows = c.execute(
                "select chunks.text, chunks.ref from chunks_fts join chunks on chunks.id = chunks_fts.rowid "
                "where chunks_fts match ? limit 4", (q,)).fetchall()
            c.close()
        except Exception:
            continue
        for text, ref in rows:
            frag = sentence_around(text, name)
            if not frag or frag.lower() in seen:
                continue
            seen.add(frag.lower())
            out.append({"text": frag, "ref": ref, "db": db.stem})
            if len(out) >= limit:
                break
    return out


def day(ts) -> str:
    try:
        return time.strftime("%Y-%m-%d", time.localtime(float(ts)))
    except Exception:
        return "unknown"


def page(e: dict, min_mentions: int, evidence: dict, co_map: dict) -> tuple[Path, str]:
    ev = evidence.get(e["key"], [])[:8]
    co = co_map.get(e["key"], [])[:8]
    snips = snippet_evidence(e["name"], limit=5)
    age = (time.time() - float(e["last"] or 0)) / 86400 if e["last"] else 9999
    status = "dormant" if age > DORMANT_DAYS else "active"
    parts = [
        "---", "generated: true", "generator: knowledge.py v1", f"key: {e['key']}", f'name: "{e["name"]}"',
        f"type: {e['type']}", f"mentions: {e['mentions']}", f"first_seen: {day(e['first'])}",
        f"last_seen: {day(e['last'])}", f"status: {status}",
        f'aliases: "{e["aliases"]}"', "---", "",
        f"# {e['name']}", "",
        f"**Type** {e['type']} · **mentions** {e['mentions']} · **first** {day(e['first'])} · "
        f"**last** {day(e['last'])} · **status** {status}", "",
        "## What this is", "",
        (e["summary"] or
         f"No summary yet. This page is built from {e['mentions']} mentions across the estate; it exists so the "
         f"evidence about {e['name']} accumulates in one place instead of scattering into retrievals."), "",
        "## Evidence", "",
    ]
    if snips:
        for s in snips:
            parts.append(f"- “{s['text']}”  \n  `{Path(str(s['ref'])).name[:60]}`")
    elif ev:
        for item in ev:
            parts.append(f"- {item['text']}  \n  `{str(item['hash'])[:12]}` · {day(item['ts'])}")
    else:
        parts.append("- none recorded yet")
    parts += ["", "## Related", ""]
    parts += [f"- [[{NAMES.get(k, k)}]] — co-mentioned in {n} memories" for k, n in co] or ["- none yet"]
    parts += ["", "## Conflicts", "",
              "_Nothing detected. `knowledge.py reflect` writes here when two live claims contradict._", "",
              "## Notes", "",
              "_Hand-written additions go below this line and survive regeneration of the sections above._", ""]
    path = ENT / e["type"] / f"{slug(e['key'])}.md"
    return path, "\n".join(parts)


def build(min_mentions: int) -> dict:
    rows = entities(min_mentions)
    evidence, co_map = load_graph()
    NAMES.clear()
    NAMES.update({r["key"]: r["name"] for r in entities(0)})
    written = 0
    for e in rows:
        path, text = page(e, min_mentions, evidence, co_map)
        path.parent.mkdir(parents=True, exist_ok=True)
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        # A sustaining page is knowledge. Regenerating it would replace the
        # understanding with a mention card. Leave it untouched.
        head = old.split("---", 2)[1] if old.startswith("---") and old.count("---") >= 2 else ""
        if "sustaining: true" in head:
            continue
        notes = ""
        if "## Notes" in old:
            notes = old.split("## Notes", 1)[1]
        if notes.strip(" _\n"):
            text = text.split("## Notes", 1)[0] + "## Notes" + notes
        if text != old:
            path.write_text(text, encoding="utf-8")
            written += 1
    # index / MOC
    by_type: dict[str, list[dict]] = defaultdict(list)
    for e in rows:
        by_type[e["type"]].append(e)
    lines = ["# Knowledge index", "",
             f"Generated by `knowledge.py build` at {time.strftime('%Y-%m-%dT%H:%M')}. "
             f"Pages exist for entities with **{min_mentions}+ mentions**; everything else is still only in the graph.",
             "", f"{len(rows)} pages across {len(by_type)} types.", ""]
    for t in sorted(by_type, key=lambda k: -len(by_type[k])):
        lines += [f"## {t} ({len(by_type[t])})", ""]
        for e in by_type[t]:
            lines.append(f"- [[{e['name']}]] — {e['mentions']} mentions · last {day(e['last'])}")
        lines.append("")
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"pages_considered": len(rows), "pages_written": written, "types": len(by_type), "index": str(INDEX)}


def reflect(min_mentions: int = DEFAULT_MIN) -> dict:
    """Add co-mention edges to the graph, report contradictions and dormancy, append a delta record."""
    rel = sqlite3.connect(str(BASE / "graph/relations.db"))
    rel.execute("create table if not exists relations_extra (src text, rel text, dst text, weight integer, ts real)")
    # 1. co-mention edges (pairs sharing >= 3 memories)
    pairs = rel.execute(
        "select a.src, b.src, count(distinct a.memory_hash) n from relations a join relations b "
        "on a.memory_hash=b.memory_hash and a.src < b.src group by 1,2 having n >= 3").fetchall()
    rel.executemany("insert into relations_extra (src,rel,dst,weight,ts) values (?,?,?,?,?)",
                    [(s, "co_mentioned", d, n, time.time()) for s, d, n in pairs])
    rel.commit()

    # 2. contradictions: two active memories on the same subject that share content but differ in polarity
    mem = conn("core/memories.db")
    rows = mem.execute("select id, subject, text from memories where status='active' and length(text) > 60 "
                       "limit 4000").fetchall()
    mem.close()
    conflicts = []
    by_subject: dict[str, list[tuple]] = defaultdict(list)
    for rid, subj, text in rows:
        by_subject[(subj or "").lower()].append((rid, text))
    for subj, group in by_subject.items():
        if not subj:            # a conflict needs a subject; '—' produced 150 false positives on run one
            continue
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i][1].lower(), group[j][1].lower()
                ta, tb = set(re.findall(r"[a-z]{4,}", a)), set(re.findall(r"[a-z]{4,}", b))
                if len(ta & tb) < 6:
                    continue
                na = set(re.findall(r"\b\d[\d,.]{1,}\b", a))
                nb = set(re.findall(r"\b\d[\d,.]{1,}\b", b))
                # two figures that disagree on a claim that is otherwise the same claim: a real candidate.
                # Polarity alone flagged 150 non-conflicts, so numbers are the discriminator now.
                if not (na and nb and na != nb):
                    continue
                conflicts.append({"a": group[i][0], "b": group[j][0], "subject": subj,
                                  "a_text": group[i][1][:120], "b_text": group[j][1][:120]})
                if len(conflicts) >= 10:
                    break
            if len(conflicts) >= 10:
                break

    # 3. dormancy
    ent = conn("graph/entities.db")
    dormant = ent.execute("select count(*) from entities where ? - last_ts > ?",
                          (time.time(), DORMANT_DAYS * 86400)).fetchone()[0]
    live = ent.execute("select count(*) from entities").fetchone()[0]
    ent.close()

    rec = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "co_mention_edges": len(pairs),
           "conflicts": len(conflicts), "entities_total": live, "entities_dormant": dormant}
    head = "" if REFLECT.exists() else "# Reflections — what each pass changed\n\nAppend-only. One block per run.\n"
    body = [f"\n## {rec['at']}\n", f"- co-mention edges (>=3 shared memories): {rec['co_mention_edges']}\n",
            f"- contradiction candidates (same subject, disagreeing figures, unverified): {rec['conflicts']}\n",
            f"- entities {rec['entities_total']}, dormant >{DORMANT_DAYS}d: {rec['entities_dormant']}\n"]
    for c in conflicts[:8]:
        body.append(f"  - subject `{c['subject'] or '—'}`: `{c['a']}` vs `{c['b']}` — "
                    f"\"{c['a_text'][:70]}\" / \"{c['b_text'][:70]}\"\n")
    REFLECT.parent.mkdir(parents=True, exist_ok=True)
    with open(REFLECT, "a", encoding="utf-8") as fh:
        if head:
            fh.write(head)
        fh.writelines(body)
    rel.close()
    return rec


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "reflect", "all"])
    ap.add_argument("--min-mentions", type=int, default=DEFAULT_MIN)
    a = ap.parse_args()
    out = {}
    if a.cmd in ("build", "all"):
        out["build"] = build(a.min_mentions)
    if a.cmd in ("reflect", "all"):
        out["reflect"] = reflect(a.min_mentions)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
