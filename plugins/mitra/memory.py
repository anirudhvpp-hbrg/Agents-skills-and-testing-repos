# MitraSQL memory provider (sharded SQLite brain).
#
# Memory is a set of SQLite shards, not one file: core/memories.db for durable facts, core/decisions.db,
# core/skills.db, sessions/<year>.db for conversation turns and chunks/<corpus>.db for corpus material.
# A query touches only the shards it can match, so retrieval stays fast as the store grows, and each
# shard syncs on its own in Dropbox instead of rewriting one ever-larger file.
#
# Recall is hybrid: FTS5 BM25 rank blended with the 256-d embedder cosine. Writes are idempotent on
# `hash`, so re-indexing the same text is a no-op.

from __future__ import annotations

import hashlib
import json
import functools
import logging
import sqlite3
import math
import os
import re
import threading
import time
from pathlib import Path
from typing import Any

from . import commitments, depth_wiring
from .graph import GraphStore
from .shards import DEFAULT_ROOT, MEMORY_CLASSES, ShardStore, blob_to_vec, vec_to_blob

logger = logging.getLogger("mitra_hermes.memory")

ENVELOPE = ("device", "source", "source_id", "hash", "ts", "scope", "kind", "text", "vector")
DEFAULT_TABLES = ("memories", "decisions", "skills", "sessions", "chunks", "enterprise")

# Recall prior by memory class. Curated classes outrank raw fragment extraction; the margins are small
# enough that a strong lexical or semantic hit still wins, and atomic rows are not hidden, only demoted.
CLASS_WEIGHT = {
    "individual": 1.25,
    "decision": 1.20,
    "procedural": 1.20,
    "enterprise": 1.15,
    "reflective": 1.10,
    "semantic": 1.00,
    "episodic": 1.00,
    "atomic": 0.60,
}

# Per-shard candidate window for the semantic half of recall. Bounded on purpose: this is a linear scan
# over the newest rows, not an ANN index, so a large window costs latency rather than correctness.
SCAN_LIMIT = 20000

# Fusion strategy: "rrf" (rank fusion, default) or "blend" (the older weighted sum, kept for A/B).
FUSION = (os.environ.get("MITRA_FUSION") or "rrf").lower()
K_RRF = 60

# Recall is budgeted in characters, not in memories. Anirudh asked for the 200-memory cap to go: a count cap
# silently drops short, high-value memories while letting three long ones crowd out thirty, and it makes the
# injected context size depend on how chatty the writers happened to be. The prompt budget is the real limit;
# the candidate pool is deliberately far larger than anyone will read.
RECALL_CANDIDATES = int(os.environ.get("MITRA_RECALL_CANDIDATES") or 8000)
RECALL_CHARS = int(os.environ.get("MITRA_RECALL_CHARS") or 75000)
RECALL_ITEM_CHARS = int(os.environ.get("MITRA_RECALL_ITEM_CHARS") or 900)

_STOP = set("""a an the and or of to in on for with is are was were be been being do does did
i me my you your it its this that these those what which who whom how when where why can could
should would will just about from at by as if not no but so then than there here have has had
get got any all some more most also very much many""".split())


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:32]


def _device() -> str:
    return (os.environ.get("MITRA_DEVICE") or os.environ.get("COMPUTERNAME")
            or os.environ.get("HOSTNAME") or "device")


def _tokens(query: str) -> list[str]:
    cleaned = "".join(ch if ch.isalnum() else " " for ch in query.lower())
    words = [tok for tok in cleaned.split() if tok]
    meaningful = [tok for tok in words if tok not in _STOP and len(tok) > 1]
    return (meaningful or words)[:16]


@functools.lru_cache(maxsize=4)
def _superseded_ids(root: str, _ttl_bucket: int = 0) -> frozenset[int]:
    """Ids marked superseded in the core shards. Cached per root; rebuilt when the process restarts."""
    out: set[int] = set()
    for table in ("memories", "decisions"):
        db = Path(root) / "core" / f"{table}.db"
        if not db.exists():
            continue
        try:
            c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            out.update(r[0] for r in c.execute(
                f"select id from {table} where status = 'superseded'"))
            c.close()
        except Exception:
            continue
    return frozenset(out)


def _overlap(query_terms: list[str], text: str) -> float:
    if not query_terms:
        return 0.0
    cleaned = "".join(ch if ch.isalnum() else " " for ch in text.lower())
    words = set(cleaned.split())
    return sum(1 for term in query_terms if term in words) / float(len(query_terms))


def _cosine(a: list[float] | None, b: list[float] | None) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = na = nb = 0.0
    for x, y in zip(a, b):
        dot += x * y
        na += x * x
        nb += y * y
    if na <= 0.0 or nb <= 0.0:
        return 0.0
    return dot / math.sqrt(na * nb)


def _cosines_batch(query_vec: list[float] | None, blobs: list[Any]) -> list[float]:
    """Cosine of every stored row vector against *query_vec*, as one matrix-vector product.

    The scalar ``_cosine`` loop cost ~20 s on a broad scan (tens of thousands of 256-d rows through
    interpreter arithmetic), which is the real ceiling on how much a recall pass can look at. numpy
    returns the same numbers in milliseconds, so breadth is now a budget decision, not a latency one.
    """
    if not query_vec or not blobs:
        return [0.0] * len(blobs)
    try:
        import numpy as np

        q = np.asarray(query_vec, dtype=np.float32)
        width = int(q.shape[0])
        out = [0.0] * len(blobs)
        live_idx: list[int] = []
        block = np.empty((len(blobs), width), dtype=np.float32)
        for i, blob in enumerate(blobs):
            if not blob:
                continue
            v = np.frombuffer(bytes(blob), dtype=np.float32)
            if v.shape[0] != width:
                continue
            block[i] = v
            live_idx.append(i)
        if not live_idx:
            return out
        sub = block[live_idx]
        denom = np.linalg.norm(sub, axis=1) * float(np.linalg.norm(q))
        sims = np.divide(sub @ q, denom, out=np.zeros(sub.shape[0], dtype=np.float32), where=denom > 0)
        for i, sim in zip(live_idx, sims.tolist()):
            out[i] = float(sim)
        return out
    except Exception:
        logger.debug("batched cosine unavailable; falling back to the scalar path", exc_info=True)
        return [_cosine(query_vec, blob_to_vec(b)) for b in blobs]


try:
    from agent.memory_provider import MemoryProvider, RecallStatus
except Exception:
    class MemoryProvider:
        pass

    class RecallStatus:
        def __init__(self, provider_label: str = "", count: int = 0, glyph: str = "") -> None:
            self.provider_label, self.count, self.glyph = provider_label, count, glyph


class MitraSQLProvider(MemoryProvider):
    INDICATOR = "\u25c8"
    PREFETCH_TABLES = ("memories", "decisions", "enterprise")

    def __init__(self, root: str | Path | None = None) -> None:
        base = (root or os.environ.get("MITRA_BRAIN_ROOT") or os.environ.get("MITRA_LANCE_ROOT")
                or DEFAULT_ROOT)
        self._root = Path(base).expanduser()
        self._store = ShardStore(self._root)
        self._graph = GraphStore(self._root)
        self._session_id = ""
        self._lock = threading.RLock()
        self._last_recall = ""
        self._last_count = 0
        self._last_status: Any = None
        self._closed = False
        self._commit: commitments.Commitments | None = None
        self._gate_failure: list[str] = []

    # ---------------------------------------------------------------- identity
    @property
    def name(self) -> str:
        return "mitrasql"

    def is_available(self) -> bool:
        try:
            self._store.index()
            return True
        except Exception:
            return False

    def unavailable_reason(self) -> str:
        return "memory shards not accessible: " + str(self._root)

    # ---------------------------------------------------------------- lifecycle
    def initialize(self, session_id: str, **kwargs: Any) -> None:
        self._session_id = session_id or ""
        self._store.index()
        # Load the Rust vector cache in the background (~25 s cold, once per process) so the first real
        # recall does not pay for it. No-op without the native layer; later calls only top up new rows.
        threading.Thread(target=self._warm_vectors, name="mitra-vec-warm", daemon=True).start()

    def _warm_vectors(self) -> None:
        try:
            self._store.vec_topk(DEFAULT_TABLES, [1.0] * 256, 1)
        except Exception:
            logger.debug("vector cache warm-up failed; recall will use the Python scan", exc_info=True)

    def shutdown(self) -> None:
        with self._lock:
            self._closed = True
            self._store.close()
            self._graph.close()
            depth_wiring.close(self)
            if self._commit is not None:
                self._commit.close()
                self._commit = None

    # ---------------------------------------------------------------- prompt
    def system_prompt_block(self) -> str:
        text = ("Persistent memory is available (mitrasql). Use `memory_search` to look things up by "
                "meaning across every session and device, and `memory_add` to save a durable fact. Prefer "
                "searching memory over guessing about the user's earlier work, preferences or decisions.")
        if commitments.enabled():
            text += (" Every instruction the user gives is tracked as a commitment (`commitments_list`). Close one only with evidence, "
                     "park it as blocked with what you need, and never report the work finished while one is open: only the user can drop an instruction.")
        return text + self._open_block()

    # ---------------------------------------------------------------- commitments
    def _commitments(self) -> commitments.Commitments | None:
        if not commitments.enabled():
            return None
        with self._lock:
            if self._commit is None:
                try:
                    self._commit = commitments.Commitments()
                except Exception:
                    logger.warning("commitments ledger unavailable", exc_info=True)
                    return None
            return self._commit

    def _open_block(self) -> str:
        led = self._commitments()
        if led is None:
            return ""
        try:
            block = led.render_open(self._session_id)
        except Exception:
            logger.debug("commitments render failed", exc_info=True)
            return ""
        if self._gate_failure:
            block = commitments.NL.join([block, "Your last report claimed completion but failed the check: " + "; ".join(self._gate_failure[:6])])
        return commitments.NL.join(["", "", block, "", ""]) if block else ""

    _COMPLETION = re.compile('|'.join([
        'all done', 'everything (?:is )?(?:done|complete|finished)', 'nothing (?:was )?skipped', 'task (?:is )?complete',
        'all (?:items|tasks|requests) (?:are )?(?:done|complete)']), re.IGNORECASE)

    def _track(self, user_content: str, assistant_content: str, session_id: str) -> None:
        led = self._commitments()
        if led is None:
            return
        try:
            led.capture(user_content, session_id or self._session_id)
            if self._COMPLETION.search(assistant_content or ""):
                verdict = led.gate(assistant_content, session_id or self._session_id)
                self._gate_failure = verdict["problems"]
                if not verdict["ok"]:
                    logger.warning("report claimed completion with unresolved instructions: %s", "; ".join(verdict["problems"][:6]))
            else:
                if self._gate_failure and not led._scoped(("open",), session_id or self._session_id)[0]:
                    self._gate_failure = []
        except Exception:
            logger.debug("commitments tracking failed", exc_info=True)

    # ---------------------------------------------------------------- recall
    def prefetch(self, query: str, *, session_id: str = "") -> str:
        try:
            hits = self._search(query, RECALL_CANDIDATES, None, self.PREFETCH_TABLES)
            if hits:
                self._last_recall = self._format(hits)
                self._last_count = len(hits)
                self._last_status = RecallStatus(provider_label="mitrasql", count=self._last_count,
                                                 glyph=self.INDICATOR)
                return self._open_block() + self._last_recall
        except Exception as exc:
            logger.debug("inline recall failed: %s", exc)
        self.queue_prefetch(query, session_id=session_id or self._session_id)
        return self._open_block() + self._last_recall

    def queue_prefetch(self, query: str, *, session_id: str = "") -> None:
        if not query.strip() or self._closed:
            return
        worker = threading.Thread(target=self._recall_now, args=(query,), name="mitra-prefetch", daemon=True)
        worker.start()

    def _recall_now(self, query: str) -> None:
        try:
            hits = self._search(query, RECALL_CANDIDATES, None, self.PREFETCH_TABLES)
        except Exception as exc:
            logger.debug("mitra recall failed: %s", exc)
            return
        self._last_recall = self._format(hits)
        self._last_count = len(hits)
        self._last_status = RecallStatus(provider_label="mitrasql", count=self._last_count, glyph=self.INDICATOR)

    def _format(self, hits: list[dict[str, Any]]) -> str:
        """Render recall under a character budget instead of a count cap.

        Every memory is offered until the budget is spent; a memory is trimmed to RECALL_ITEM_CHARS so one long
        note cannot consume the block, and the loop stops on the budget rather than at hit number 200.
        """
        if not hits:
            return ""
        lines = ["Relevant memory (mitrasql):"]
        used = len(lines[0])
        for h in hits:
            text = " ".join(str(h.get("text") or "").split())
            if not text:
                continue
            line = "- " + text[:RECALL_ITEM_CHARS]
            if used + len(line) + 1 > RECALL_CHARS:
                break
            lines.append(line)
            used += len(line) + 1
        return "\n".join(lines)

    def recall_status(self) -> Any:
        return self._last_status

    def search(self, query: str, k: int = 8, scope: str | None = None,
               table: str = "memories", memory_class: str | None = None,
               corpus: str | None = None) -> list[dict[str, Any]]:
        tables = (table,) if isinstance(table, str) else tuple(table)
        return self._search(query, k, scope, tables, memory_class, corpus)

    def search_all(self, query: str, k: int = 8, scope: str | None = None,
                   memory_class: str | None = None, corpus: str | None = None) -> list[dict[str, Any]]:
        return self._search(query, k, scope, DEFAULT_TABLES, memory_class, corpus)

    def _search(self, query: str, k: int, scope: str | None,
                tables: tuple[str, ...], memory_class: str | None = None,
                corpus: str | None = None) -> list[dict[str, Any]]:
        if not query.strip():
            return []
        limit = max(1, int(k))
        terms = _tokens(query)
        qvec = self._query_vector(query)
        rows: list[tuple[str, tuple, float]] = []

        if terms:
            match = " OR ".join('"' + t + '"' for t in terms)
            for name in tables:
                hits = self._store.fts(name, match, limit * 6, scope=scope, memory_class=memory_class)
                total = max(1, len(hits))
                for pos, row in enumerate(hits):
                    rows.append((name, row, 1.0 - (pos / total)))

        # Two ranked lists, fused by reciprocal rank (RRF) when both exist. A fixed weighted sum forces a
        # trade-off between BM25 and cosine that changes with corpus shape; RRF asks only "how highly did each
        # retriever rank this row", which is why the TencentDB memory layer and most hybrid engines use it.
        lex_rank = {id(r[1]): i for i, r in enumerate(rows)}

        if qvec:
            # Always add a vector-scan candidate set. Previously this only ran when the lexical search
            # returned fewer rows than `k`, so once any shard had a busy FTS match the semantic half of
            # "hybrid" never fired and a good memory that did not happen to rank in the top-N of a shard
            # was invisible. Bounded by SCAN_LIMIT per shard (newest rows first).
            seen = {(name, row[0]) for name, row, _ in rows}
            # Rust full-corpus top-k when mitra_rs is installed: every row of every shard in ~0.2 s, so the
            # Python scan below (newest SCAN_LIMIT rows per shard, tens of seconds of row handling) is
            # skipped. Without mitra_rs, or if it returns nothing, the original scan runs unchanged.
            vec_rows = self._store.vec_topk(tables, qvec, max(limit * 8, 64), scope, memory_class, corpus)
            if not vec_rows:
                vec_rows = [(name, row) for name in tables
                            for row in self._store.scan(name, limit=SCAN_LIMIT, scope=scope, memory_class=memory_class)]
            for name, row in vec_rows:
                if (name, row[0]) not in seen:
                    rows.append((name, row, 0.0))
                    seen.add((name, row[0]))

        wanted = (corpus + ".db") if corpus else None

        # ---- gather candidates once, then fuse ------------------------------------------------
        cands: list[dict[str, Any]] = []
        blobs: list[Any] = []
        for name, row, lex in rows:
            if wanted and len(row) > 8 and row[8] != wanted:
                continue
            # a superseded row is kept on disk for audit but must never surface as current truth.
            # The status column exists only in the core memories/decisions shards, so it is read there,
            # not in the shared SELECT — assuming it everywhere broke every chunk shard on 2026-10-20.
            rid, text, kind, scope_v, ts, blob = row[:6]
            if name in ("memories", "decisions") and rid in _superseded_ids(self._root):
                continue
            cands.append({
                "id": rid, "text": text, "kind": kind, "scope": scope_v, "ts": ts, "table": name,
                "class": row[6] if len(row) > 7 else None,
                "subject": row[7] if len(row) > 7 else None,
                "ref": row[9] if len(row) > 9 else None,
                "shard": row[8] if len(row) > 8 else None,
                "lex": lex,
                "overlap": _overlap(terms, str(text or "")),
                "sim": 0.0,
            })
            blobs.append(blob)

        # One batched pass over the whole candidate pool: the old per-row cosine made a 40k-row scan
        # cost ~20 s, which quietly capped how wide recall could reasonably look.
        if qvec and cands:
            for cand, sim in zip(cands, _cosines_batch(qvec, blobs)):
                cand["sim"] = sim

        if qvec and FUSION == "rrf":
            # Reciprocal rank fusion (the TencentDB-Agent-Memory / standard hybrid recipe): score by where
            # each retriever placed the row, not by a weighted sum whose weights have to be retuned whenever
            # the corpus shape changes. A row missing from one list contributes only the other term.
            by_lex = sorted(cands, key=lambda c: (-c["lex"], -c["overlap"]))
            lex_rank = {id(c): i for i, c in enumerate(by_lex)}
            with_vec = sorted([c for c in cands if c["sim"] > 0.0], key=lambda c: -c["sim"])
            vec_rank = {id(c): i for i, c in enumerate(with_vec)}
            kept: list[dict[str, Any]] = []
            for c in cands:
                if c["sim"] < 0.12 and c["lex"] < 0.85:
                    continue
                score = 0.0
                if id(c) in lex_rank:
                    score += 1.0 / (K_RRF + lex_rank[id(c)] + 1)
                if id(c) in vec_rank:
                    score += 1.0 / (K_RRF + vec_rank[id(c)] + 1)
                if score <= 0.0:
                    continue
                c["score"] = score
                kept.append(c)
            cands = kept
        else:
            for c in cands:
                if qvec:
                    c["score"] = 0.7 * c["sim"] + 0.3 * max(c["lex"], c["overlap"])
                    if c["sim"] < 0.12 and c["lex"] < 0.85:
                        c["score"] = 0.0
                else:
                    # No vector for this row, so BM25 rank is the only relevance signal there is; blending it
                    # with overlap stops short table fragments outranking long evidence chunks.
                    c["score"] = 0.6 * c["lex"] + 0.4 * c["overlap"]
            cands = [c for c in cands if c["score"] > 0.0]

        scored: list[dict[str, Any]] = []
        for c in cands:
            # A typed row is a claim someone deliberately made; an atomic row is a fragment extraction
            # produced it. Curated wins by a bounded margin — enough to break ties, not enough to hide a
            # strong lexical or semantic hit.
            c["score"] *= CLASS_WEIGHT.get(str(c["class"] or ""), 1.0)
            if c["subject"] and str(c["subject"]).lower() in query.lower():
                c["score"] *= 1.15
            scored.append(c)

        scored.sort(key=lambda r: r["score"], reverse=True)
        return scored[:limit]

    # ---------------------------------------------------------------- write
    def add(self, text: str, kind: str = "fact", scope: str = "user", table: str = "memories",
            source_id: str = "", embed: bool = True, memory_class: str | None = None,
            subject: str | None = None, confidence: float | None = None,
            source_tier: str | None = None, ref: str | None = None,
            salience: float | None = None) -> bool:
        text = " ".join(text.split()).strip()
        if len(text) < 4:
            return False
        if table == "enterprise":
            memory_class = "enterprise"
            if not subject:
                raise ValueError("enterprise memories need a subject (the client or engagement)")
        if memory_class and memory_class not in MEMORY_CLASSES:
            raise ValueError("unknown memory class: " + memory_class)
        h = _hash(text)
        vec = self._embed(text) if embed else None
        ok, path = self._store.add(table, _device(), table, source_id, h, time.time(), scope, kind,
                                   text, vec_to_blob(vec), memory_class=memory_class, subject=subject,
                                   confidence=confidence, source_tier=source_tier, ref=ref,
                                   salience=salience)
        if ok:
            self._store.register(path, table)
        return ok

    # ---------------------------------------------------------------- graph
    def graph_entity(self, name: str) -> dict[str, Any] | None:
        return self._graph.get(name)

    def graph_neighbors(self, name: str, rel: str | None = None, limit: int = 40) -> list[dict[str, Any]]:
        return self._graph.neighbors(name, rel=rel, limit=limit)

    def graph_find(self, text: str, limit: int = 10) -> list[dict[str, Any]]:
        return self._graph.find(text, limit=limit)

    def graph_relate(self, src: str, rel: str, dst: str, evidence: str = "",
                     memory_hash: str = "", confidence: float | None = None) -> bool:
        return self._graph.relate(src, rel, dst, memory_hash=memory_hash, evidence=evidence,
                                  confidence=confidence, ts=time.time())

    def graph_stats(self) -> dict[str, int]:
        return self._graph.stats()

    # ---------------------------------------------------------------- embedder
    def _embedder(self):
        with self._lock:
            if getattr(self, "_emb", None) is not None:
                return self._emb
            try:
                from .embed import Embedder
            except Exception:
                return None
            try:
                roots = [Path(os.environ.get("MITRA_COMPONENTS", "")) if os.environ.get("MITRA_COMPONENTS") else None,
                         Path.home() / "Documents" / "MitraData" / "mitra" / "components",
                         Path.home() / "Documents" / "MitraData" / "mitra-hermes" / "components",
                         Path.home() / "Documents" / "MitraHermes" / "home" / "components"]
                for root in roots:
                    if not root or not root.is_dir():
                        continue
                    weights = next(iter(sorted(root.glob("decide-embed/**/model.safetensors"))), None)
                    tok = next(iter(sorted(root.glob("decide-tokenizer/**/tokenizer.json"))), None)
                    if weights and tok:
                        self._emb = Embedder(str(weights), str(tok))
                        return self._emb
            except Exception as exc:
                logger.debug("embedder init failed: %s", exc)
            return None

    def _embed(self, text: str) -> list[float] | None:
        emb = self._embedder()
        if emb is None:
            return None
        try:
            v = emb.encode(text)
        except Exception:
            return None
        if v is None:
            return None
        try:
            return [float(x) for x in v]
        except Exception:
            return None

    def _query_vector(self, text: str) -> list[float] | None:
        return self._embed(text)

    # ---------------------------------------------------------------- turn sync
    def sync_turn(self, user_content: str, assistant_content: str, *, session_id: str = "",
                  messages: list[dict[str, Any]] | None = None,
                  turn_author: dict[str, Any] | None = None) -> None:
        if self._closed or not user_content.strip():
            return
        self._track(user_content, assistant_content, session_id)
        row = "User: " + user_content.strip() + "\nAssistant: " + (assistant_content or "").strip()
        worker = threading.Thread(target=self.add,
                                  args=(row, "turn", "session", "sessions", session_id or self._session_id),
                                  name="mitra-sync", daemon=True)
        worker.start()

    # ---------------------------------------------------------------- tools
    def get_tool_schemas(self) -> list[dict[str, Any]]:
        schemas = self._base_tool_schemas()
        if depth_wiring.enabled():
            schemas[0]["parameters"]["properties"].update(depth_wiring.search_properties())
            schemas.append(depth_wiring.believe_schema())
        if commitments.enabled():
            schemas.extend(commitments.schemas())
        return schemas

    def _base_tool_schemas(self) -> list[dict[str, Any]]:
        return [
            {"name": "memory_search",
             "description": "Search the user's persistent memory by meaning, across every session and device.",
             "parameters": {"type": "object", "properties": {
                 "query": {"type": "string", "description": "what to look for"},
                 "k": {"type": "integer", "description": "how many results", "default": 8},
                 "class": {"type": "string", "description": "filter by memory class: episodic|atomic|individual|enterprise|semantic|procedural|reflective|decision"},
                 "corpus": {"type": "string", "description": "restrict to one corpus shard, e.g. meetings-ctx, anirudh-model, deep-capabilities"}},
                 "required": ["query"]}},
            {"name": "memory_add",
             "description": "Save a durable fact, preference or decision to the user's persistent memory.",
             "parameters": {"type": "object", "properties": {
                 "text": {"type": "string", "description": "the memory, one or two sentences"},
                 "kind": {"type": "string", "description": "fact | preference | decision | constraint",
                          "default": "fact"},
                 "class": {"type": "string", "description": "memory class: atomic|individual|enterprise|semantic|procedural|reflective|decision"},
                 "subject": {"type": "string", "description": "entity this memory is about (person, client, project)"}},
                 "required": ["text"]}},
            {"name": "memory_graph",
             "description": "Read the knowledge graph: find an entity, list its relations, or assert a relation between two entities.",
             "parameters": {"type": "object", "properties": {
                 "action": {"type": "string", "description": "find | neighbors | relate"},
                 "name": {"type": "string", "description": "entity name (for find/neighbors)"},
                 "source": {"type": "string", "description": "subject entity (for relate)"},
                 "relation": {"type": "string", "description": "relation verb, e.g. works_for, delivered (for relate)"},
                 "target": {"type": "string", "description": "object entity (for relate)"},
                 "evidence": {"type": "string", "description": "short supporting quote (for relate)"}},
                 "required": ["action"]}},
        ]

    def handle_tool_call(self, tool_name: str, args: dict[str, Any], **kwargs: Any) -> str:
        if tool_name == "memory_search":
            # search_all, not search: search() defaults to the `memories` shard alone, so corpus
            # chunks, session turns, decisions and enterprise rows were unreachable from the tool.
            hits = self.search_all(str(args.get("query") or ""), int(args.get("k") or 8),
                                   memory_class=args.get("class"), corpus=args.get("corpus"))
            out = [{"text": h.get("text"), "kind": h.get("kind"), "scope": h.get("scope"),
                    "ts": h.get("ts"), "class": h.get("class"),
                    "ref": h.get("ref")} for h in hits]
            if depth_wiring.enabled():
                return json.dumps(depth_wiring.shape_search(self, args, out), ensure_ascii=False)
            return json.dumps({"results": out}, ensure_ascii=False)
        if tool_name.startswith("commitments_") and (led := self._commitments()) is not None:
            return json.dumps(commitments.handle(led, tool_name, args), ensure_ascii=False)
        if tool_name == "memory_believe" and depth_wiring.enabled():
            return json.dumps(depth_wiring.believe(self, args), ensure_ascii=False)
        if tool_name == "memory_add":
            ok = self.add(str(args.get("text") or ""), str(args.get("kind") or "fact"),
                          memory_class=args.get("class"), subject=args.get("subject"),
                          confidence=args.get("confidence"), source_tier=args.get("tier"))
            return json.dumps({"saved": ok,
                               "note": "" if ok else "already present, too short, or the store is unavailable"})
        if tool_name == "memory_graph":
            action = str(args.get("action") or "neighbors")
            if action == "find":
                return json.dumps({"entities": self.graph_find(str(args.get("name") or ""))}, ensure_ascii=False)
            if action == "relate":
                ok = self.graph_relate(str(args.get("source") or ""), str(args.get("relation") or ""),
                                       str(args.get("target") or ""), evidence=str(args.get("evidence") or ""))
                return json.dumps({"related": ok})
            name = str(args.get("name") or "")
            out = {"entity": self.graph_entity(name),
                   "relations": self.graph_neighbors(name, rel=args.get("relation"))}
            return json.dumps(out, ensure_ascii=False)
        return json.dumps({"error": "unknown tool " + tool_name})

    def on_session_end(self, messages: list[dict[str, Any]]) -> None:
        try:
            self._store.close()
        except Exception:
            pass


# kept so older imports (tests, tools, scripts) keep working
MemLanceProvider = MitraSQLProvider

PROVIDER = MitraSQLProvider
