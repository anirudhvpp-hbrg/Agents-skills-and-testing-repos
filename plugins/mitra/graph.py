# Knowledge graph for the MITRA brain: entities and the relations between them.
#
# Two shards, kept separate from the memory shards so a graph walk never loads document text:
#   graph/entities.db   nodes: people, organisations, projects, engagements, skills, concepts, artifacts
#   graph/relations.db  edges: works_for, delivered, attended, owns, blocks, supersedes, mentioned_in, ...
#
# Entities are keyed by a normalised slug, so "PwC", "pwc" and "PricewaterhouseCoopers" collapse into one
# node with aliases. Relations carry the hash of the memory row that asserted them, so every edge is
# traceable back to a sentence.

from __future__ import annotations

import re
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any

from .guard import InFlight, guarded, serialized

RELATION_TYPES = (
    "works_for", "worked_with", "led", "attended", "delivered", "commissioned", "owns", "part_of",
    "depends_on", "blocks", "supersedes", "mentioned_in", "about", "has_role", "located_in",
    "preceded_by", "learned_from", "approved", "escalated_to",
)

ENTITY_TYPES = ("person", "organisation", "project", "engagement", "deliverable", "skill",
                "concept", "artifact", "location", "event")

_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS entities ("
    " id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT UNIQUE, name TEXT, type TEXT,"
    " aliases TEXT, summary TEXT, first_ts REAL, last_ts REAL, mentions INTEGER DEFAULT 0,"
    " confidence REAL, source_tier TEXT)",
    "CREATE INDEX IF NOT EXISTS entities_type_idx ON entities(type)",
    "CREATE INDEX IF NOT EXISTS entities_name_idx ON entities(name)",
    "CREATE TABLE IF NOT EXISTS relations ("
    " id INTEGER PRIMARY KEY AUTOINCREMENT, src TEXT, rel TEXT, dst TEXT,"
    " memory_hash TEXT, confidence REAL, ts REAL, evidence TEXT)",
    "CREATE UNIQUE INDEX IF NOT EXISTS relations_unique ON relations(src, rel, dst, memory_hash)",
    "CREATE INDEX IF NOT EXISTS relations_src_idx ON relations(src)",
    "CREATE INDEX IF NOT EXISTS relations_dst_idx ON relations(dst)",
    "CREATE INDEX IF NOT EXISTS relations_rel_idx ON relations(rel)",
)


def entity_key(name: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", str(name or "").strip().lower()).strip("-")
    return cleaned[:80]


class GraphStore:
    def __init__(self, root: str | Path) -> None:
        self._root = Path(root) / "graph"
        self._lock = threading.RLock()
        self._conns: dict[str, sqlite3.Connection] = {}
        self._inflight = InFlight()

    def _conn(self, name: str) -> sqlite3.Connection:
        with self._lock:
            if name in self._conns:
                return self._conns[name]
            self._root.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(str(self._root / f"{name}.db"), check_same_thread=False, timeout=30)
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            for stmt in _SCHEMA:
                if name == "entities" and "relations" in stmt:
                    continue
                if name == "relations" and "entities" in stmt:
                    continue
                conn.execute(stmt)
            conn.commit()
            self._conns[name] = conn
            return conn

    def close(self, wait_s: float = 10.0) -> None:
        """Close once nothing is querying (see guard.py); a close under a running statement crashes the process."""
        self._inflight.close_when_idle(self._close_all, wait_s)

    def _close_all(self) -> None:
        with self._lock:
            for conn in self._conns.values():
                try:
                    conn.commit()
                    conn.close()
                except Exception:
                    pass
            self._conns.clear()

    @guarded
    @serialized
    def upsert(self, name: str, entity_type: str = "concept", alias: str | None = None,
               summary: str | None = None, ts: float | None = None,
               confidence: float | None = None, source_tier: str | None = None,
               bump: bool = True) -> str:
        key = entity_key(name)
        if not key:
            return ""
        conn = self._conn("entities")
        now = float(ts or time.time())
        row = conn.execute("SELECT id, aliases, summary, mentions FROM entities WHERE key = ?",
                           (key,)).fetchone()
        if row:
            aliases = set((row[1] or "").split("|")) - {""}
            if alias:
                aliases.add(alias)
            summary_out = row[2] or summary
            conn.execute(
                "UPDATE entities SET last_ts = ?, mentions = COALESCE(mentions, 0) + ?, aliases = ?,"
                " summary = COALESCE(summary, ?) WHERE key = ?",
                (now, 1 if bump else 0, "|".join(sorted(aliases)), summary_out, key))
        else:
            conn.execute(
                "INSERT INTO entities (key, name, type, aliases, summary, first_ts, last_ts, mentions,"
                " confidence, source_tier) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (key, name.strip(), entity_type, alias or "", summary, now, now, 1, confidence, source_tier))
        conn.commit()
        return key

    @guarded
    @serialized
    def get(self, name: str) -> dict[str, Any] | None:
        key = entity_key(name)
        conn = self._conn("entities")
        row = conn.execute("SELECT key, name, type, aliases, summary, first_ts, last_ts, mentions"
                           " FROM entities WHERE key = ?", (key,)).fetchone()
        if not row:
            return None
        return dict(zip(("key", "name", "type", "aliases", "summary", "first_ts", "last_ts", "mentions"), row))

    @guarded
    @serialized
    def find(self, text: str, limit: int = 10) -> list[dict[str, Any]]:
        conn = self._conn("entities")
        like = "%" + text.strip() + "%"
        rows = conn.execute(
            "SELECT key, name, type, mentions FROM entities WHERE name LIKE ? OR aliases LIKE ?"
            " ORDER BY mentions DESC LIMIT ?", (like, like, max(1, limit))).fetchall()
        return [dict(zip(("key", "name", "type", "mentions"), r)) for r in rows]

    # ---------------------------------------------------------------- edges
    @guarded
    @serialized
    def relate(self, src: str, rel: str, dst: str, memory_hash: str = "", evidence: str = "",
               confidence: float | None = None, ts: float | None = None) -> bool:
        src_key, dst_key = entity_key(src), entity_key(dst)
        if not src_key or not dst_key or not rel:
            return False
        self.upsert(src, ts=ts)
        # the object of an edge is not "mentioned" by the edge itself; only the subject is
        self.upsert(dst, ts=ts, bump=False)
        conn = self._conn("relations")
        try:
            conn.execute(
                "INSERT OR IGNORE INTO relations (src, rel, dst, memory_hash, confidence, ts, evidence)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (src_key, rel, dst_key, memory_hash, confidence, float(ts or time.time()), evidence[:600]))
            conn.commit()
            return True
        except Exception:
            return False

    @guarded
    @serialized
    def neighbors(self, name: str, rel: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        key = entity_key(name)
        conn = self._conn("relations")
        sql = ("SELECT src, rel, dst, memory_hash, confidence, ts FROM relations"
               " WHERE (src = ? OR dst = ?)")
        params: list[Any] = [key, key]
        if rel:
            sql += " AND rel = ?"
            params.append(rel)
        sql += " ORDER BY ts DESC LIMIT ?"
        params.append(max(1, limit))
        rows = conn.execute(sql, params).fetchall()
        names = {r[0]: r[1] for r in self._conn("entities").execute("SELECT key, name FROM entities")}
        out = []
        for src, relation, dst, memory_hash, confidence, ts in rows:
            other = dst if src == key else src
            out.append({"from": names.get(src, src), "rel": relation, "to": names.get(dst, dst),
                        "other": names.get(other, other), "memory_hash": memory_hash,
                        "confidence": confidence, "ts": ts})
        return out

    # ---------------------------------------------------------------- reporting
    @guarded
    @serialized
    def stats(self) -> dict[str, int]:
        entities = self._conn("entities").execute("SELECT COUNT(*) FROM entities").fetchone()[0]
        relations = self._conn("relations").execute("SELECT COUNT(*) FROM relations").fetchone()[0]
        return {"entities": int(entities), "relations": int(relations)}
