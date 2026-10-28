# Shard router for the MITRA brain store (v2: typed memories).
#
# One SQLite file per shard instead of one giant file: retrieval touches only the shards a query can
# match, writes stay small, and each shard syncs independently in Dropbox. The registry lives in
# index.db, so the layout is discoverable without scanning the folder.
#
# Layout under <brain>/Memory SQLite+Vec DB:
#   index.db                    registry: shard -> table, rows, last write
#   core/memories.db            durable facts and preferences
#   core/decisions.db           decisions, constraints and their reasoning
#   core/skills.db              learned procedures
#   enterprise/<client>.db      client/engagement work: deliverables, outcomes, stakeholders
#   sessions/<YYYY>.db          conversation turns, one shard per year
#   chunks/<corpus>.db          retrieved corpus chunks, one shard per source
#   graph/entities.db           the knowledge graph: nodes
#   graph/relations.db          the knowledge graph: edges
#
# Every row carries its memory class (episodic, atomic, individual, enterprise, semantic, procedural,
# reflective, decision) plus provenance, so a query can ask for "only enterprise memories about
# client X" instead of relying on embedding luck.

from __future__ import annotations

import array
import re
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any

from .guard import InFlight, guarded, serialized


INDEX_FILE = "index.db"


def looks_like_brain(p: Path) -> bool:
    """True only for a directory that actually holds memory.

    An empty directory — or one whose shards were archived elsewhere — is not a default worth
    inheriting: pointing at it makes recall return nothing while every status command still says
    the provider is available.
    """
    try:
        if not p.is_dir():
            return False
        if (p / INDEX_FILE).exists():
            return True
        core = p / "core"
        return core.is_dir() and any(core.glob("*.db"))
    except OSError:
        return False


def _default_root() -> Path:
    """Where the shards live when MITRA_BRAIN_ROOT is unset.

    The estate path is kept for this machine, but it is not a default a macOS or Linux install can use:
    hard-coded, it made the provider create a directory literally named `C:/Users/...` under the home.
    So: the estate path when it still holds a brain, the same folder under a Dropbox home next, then
    the per-user local paths.

    Every candidate must pass :func:`looks_like_brain`. The Dropbox store became an archive with no
    shard at its top level on 2026-10-20 (the live brain moved to local disk); before this check the
    auto-detection kept selecting it, so a fresh install started empty and recall silently returned
    nothing.
    """
    candidates = (
        Path(r"C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\Memory SQLite+Vec DB"),
        Path.home() / "Dropbox" / "0. AP Persistent AI Brain" / "Memory SQLite+Vec DB",
        Path.home() / "Documents" / "MitraHermes" / "brain",
    )
    for candidate in candidates:
        if looks_like_brain(candidate):
            return candidate
    return Path.home() / ".mitra" / "brain"


DEFAULT_ROOT = _default_root()
TABLES = ("memories", "decisions", "skills", "sessions", "chunks", "enterprise")

MEMORY_CLASSES = ("episodic", "atomic", "individual", "enterprise", "semantic",
                  "procedural", "reflective", "decision")

_ROW_COLUMNS = (
    ("memory_class", "TEXT"),
    ("subject", "TEXT"),
    ("confidence", "REAL"),
    ("source_tier", "TEXT"),
    ("ref", "TEXT"),
    ("salience", "REAL"),
)

_ROW_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS {t} ("
    " id INTEGER PRIMARY KEY AUTOINCREMENT, device TEXT, source TEXT, source_id TEXT,"
    " hash TEXT UNIQUE, ts REAL, scope TEXT, kind TEXT, text TEXT, vector BLOB,"
    " memory_class TEXT, subject TEXT, confidence REAL, source_tier TEXT, ref TEXT, salience REAL)",
    "CREATE VIRTUAL TABLE IF NOT EXISTS {t}_fts USING fts5(text, content='{t}', content_rowid='id')",
)

_INDEXES = (
    "CREATE INDEX IF NOT EXISTS {t}_kind_idx ON {t}(kind)",
    "CREATE INDEX IF NOT EXISTS {t}_ts_idx ON {t}(ts)",
    "CREATE INDEX IF NOT EXISTS {t}_class_idx ON {t}(memory_class)",
    "CREATE INDEX IF NOT EXISTS {t}_subject_idx ON {t}(subject)",
)

_INDEX_SCHEMA = [
    "CREATE TABLE IF NOT EXISTS shards (path TEXT PRIMARY KEY, table_name TEXT, rows INTEGER,"
    " updated REAL, note TEXT)",
    "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)",
]


def slug(value: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", str(value or "").lower()).strip("-")
    return (cleaned or "misc")[:40]


def vec_to_blob(vec: Any) -> bytes | None:
    if vec is None:
        return None
    try:
        values = [float(x) for x in vec]
    except Exception:
        return None
    return array.array("f", values).tobytes() if values else None


def blob_to_vec(blob: Any) -> list[float] | None:
    if not blob:
        return None
    try:
        arr = array.array("f")
        arr.frombytes(bytes(blob))
        return list(arr)
    except Exception:
        return None


class ShardStore:
    """Finds, opens and writes the shards that make up the brain."""

    def __init__(self, root: str | Path | None = None) -> None:
        self._root = Path(root or DEFAULT_ROOT).expanduser()
        self._lock = threading.RLock()
        self._conns: dict[str, sqlite3.Connection] = {}
        self._inflight = InFlight()
        self._index_path_ready = 0
        self._ready: set[tuple[int, str]] = set()

    @property
    def root(self) -> Path:
        return self._root

    @property
    def index_path(self) -> Path:
        return self._root / INDEX_FILE

    # ---------------------------------------------------------------- plumbing
    def _connect(self, path: Path) -> sqlite3.Connection:
        key = str(path)
        with self._lock:
            conn = self._conns.get(key)
            if conn is not None:
                return conn
            path.parent.mkdir(parents=True, exist_ok=True)
            # When the last connection to a WAL database closes, SQLite deletes its -wal/-shm files; an open that lands in that
            # window fails with "unable to open database file" (seen under a session ending while another starts). It is transient.
            for attempt in range(6):
                try:
                    conn = sqlite3.connect(key, check_same_thread=False, timeout=30)
                    conn.execute("PRAGMA journal_mode=WAL")
                    break
                except sqlite3.OperationalError as exc:
                    if "unable to open" not in str(exc) or attempt == 5:
                        raise sqlite3.OperationalError(f"{exc} [{key}, exists={path.exists()}]") from exc
                    time.sleep(0.05 * (attempt + 1))
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("PRAGMA busy_timeout=30000")
            self._conns[key] = conn
            return conn

    def index(self) -> sqlite3.Connection:
        """The index connection. The schema is created once per connection: running DDL and commit() on every call, from several threads
        sharing this connection, made concurrent readers see each other's rows (shards() returned another table's shards and the brain folder)."""
        with self._lock:
            conn = self._connect(self.index_path)
            if self._index_path_ready != id(conn):
                for stmt in _INDEX_SCHEMA:
                    conn.execute(stmt)
                conn.commit()
                self._index_path_ready = id(conn)
            return conn

    def table_conn(self, path: Path, table: str) -> sqlite3.Connection:
        with self._lock:
            conn = self._connect(path)
            if (id(conn), table) in self._ready:
                return conn
            self._prepare_table(conn, table)
            self._ready.add((id(conn), table))
            return conn

    def _prepare_table(self, conn: sqlite3.Connection, table: str) -> None:
        for stmt in _ROW_SCHEMA:
            conn.execute(stmt.format(t=table))
        self._upgrade_columns(conn, table)
        for stmt in _INDEXES:
            try:
                conn.execute(stmt.format(t=table))
            except Exception:
                continue
        conn.commit()

    @staticmethod
    def _upgrade_columns(conn: sqlite3.Connection, table: str) -> None:
        """Add the typed-memory columns to a shard created before they existed."""
        try:
            existing = {row[1] for row in conn.execute("PRAGMA table_info(" + table + ")")}
        except Exception:
            return
        for name, kind in _ROW_COLUMNS:
            if name not in existing:
                try:
                    conn.execute("ALTER TABLE " + table + " ADD COLUMN " + name + " " + kind)
                except Exception:
                    continue

    def close(self, wait_s: float = 10.0) -> None:
        """Close every connection once no operation is running on them (see guard.py). New operations wait meanwhile and reopen lazily."""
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
            self._ready.clear()
            self._index_path_ready = 0

    # ---------------------------------------------------------------- routing
    def shard_for(self, table: str, ts: float | None = None, scope: str | None = None,
                  kind: str | None = None, subject: str | None = None) -> Path:
        if table == "sessions":
            year = time.localtime(ts or time.time()).tm_year
            return self._root / "sessions" / f"{year}.db"
        if table == "chunks":
            return self._root / "chunks" / (slug(scope or kind or "misc") + ".db")
        if table == "enterprise":
            return self._root / "enterprise" / (slug(subject or scope or "unassigned") + ".db")
        if table in ("memories", "decisions", "skills"):
            return self._root / "core" / f"{table}.db"
        return self._root / "misc" / (slug(table) + ".db")

    @guarded
    @serialized
    def register(self, path: Path, table: str) -> None:
        rows = 0
        conn = self._conns.get(str(path))
        if conn is not None:
            try:
                rows = int(conn.execute("SELECT COUNT(*) FROM " + table).fetchone()[0])
            except Exception:
                rows = 0
        self.index().execute(
            "INSERT INTO shards (path, table_name, rows, updated, note) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(path) DO UPDATE SET rows = excluded.rows, updated = excluded.updated",
            (str(path.relative_to(self._root)), table, rows, time.time(), ""))
        self.index().commit()

    @guarded
    @serialized
    def shards(self, table: str) -> list[Path]:
        found: list[Path] = []
        try:
            cur = self.index().execute("SELECT path FROM shards WHERE table_name = ? ORDER BY path", (table,))
            for (rel,) in cur.fetchall():
                p = self._root / rel
                if p.exists():
                    found.append(p)
        except Exception:
            found = []
        if not found:
            p = self.shard_for(table)
            if p.exists():
                found.append(p)
        return found

    # ---------------------------------------------------------------- writes
    @guarded
    @serialized
    def add(self, table: str, device: str, source: str, source_id: str, text_hash: str,
            ts: float, scope: str, kind: str, text: str, vector_blob: bytes | None,
            memory_class: str | None = None, subject: str | None = None,
            confidence: float | None = None, source_tier: str | None = None,
            ref: str | None = None, salience: float | None = None) -> tuple[bool, Path]:
        path = self.shard_for(table, ts=ts, scope=scope, kind=kind, subject=subject)
        conn = self.table_conn(path, table)
        try:
            if conn.execute("SELECT 1 FROM " + table + " WHERE hash = ?", (text_hash,)).fetchone():
                return False, path
            cur = conn.execute(
                "INSERT INTO " + table + " (device, source, source_id, hash, ts, scope, kind, text, vector,"
                " memory_class, subject, confidence, source_tier, ref, salience)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (device, source, source_id, text_hash, ts, scope, kind, text, vector_blob,
                 memory_class, subject, confidence, source_tier, ref, salience))
            conn.execute("INSERT INTO " + table + "_fts (rowid, text) VALUES (?, ?)",
                         (cur.lastrowid, text))
            conn.commit()
        except Exception:
            try:
                conn.rollback()
            except Exception:
                pass
            return False, path
        return True, path

    @guarded
    @serialized
    def has(self, table: str, text_hash: str) -> bool:
        for path in self.shards(table):
            conn = self.table_conn(path, table)
            try:
                if conn.execute("SELECT 1 FROM " + table + " WHERE hash = ?", (text_hash,)).fetchone():
                    return True
            except Exception:
                continue
        return False

    # ---------------------------------------------------------------- reads
    @guarded
    @serialized
    def fts(self, table: str, match: str, limit: int, scope: str | None = None,
            memory_class: str | None = None) -> list[tuple]:
        scored: list[tuple[float, tuple]] = []
        for path in self.shards(table):
            conn = self.table_conn(path, table)
            if scope or memory_class:
                sql = ("SELECT m.id, m.text, m.kind, m.scope, m.ts, m.vector, m.memory_class, m.subject,"
                       " -bm25(" + table + "_fts), m.ref "
                       "FROM " + table + "_fts JOIN " + table + " m ON m.id = " + table + "_fts.rowid "
                       "WHERE " + table + "_fts MATCH ?")
                params: list[Any] = [match]
                if scope:
                    sql += " AND m.scope = ?"
                    params.append(scope)
                if memory_class:
                    sql += " AND m.memory_class = ?"
                    params.append(memory_class)
                sql += " ORDER BY bm25(" + table + "_fts) LIMIT ?"
            else:
                # Rank inside FTS first, then fetch only the top `limit` rows. The joined form above loads
                # every matching row (text + vector blob) before sorting: 1-3 s per big shard, same results.
                sql = ("SELECT m.id, m.text, m.kind, m.scope, m.ts, m.vector, m.memory_class, m.subject,"
                       " -f.s, m.ref FROM (SELECT rowid AS rid, bm25(" + table + "_fts) AS s FROM "
                       + table + "_fts WHERE " + table + "_fts MATCH ? ORDER BY s LIMIT ?) f "
                       "JOIN " + table + " m ON m.id = f.rid ORDER BY f.s")
                params = [match]
            params.append(limit)
            try:
                for row in conn.execute(sql, params).fetchall():
                    scored.append((float(row[8] or 0.0), row[:8] + (path.name, row[9] if len(row) > 9 else None)))
            except Exception:
                continue
        scored.sort(key=lambda item: item[0], reverse=True)
        return [row for _, row in scored]

    @guarded
    def vec_topk(self, tables: tuple[str, ...], qvec: list[float], k: int, scope: str | None = None,
                 memory_class: str | None = None, corpus: str | None = None) -> list[tuple[str, tuple]]:
        """Best-k rows by cosine over EVERY row of every shard, via the native layer (Rust).

        scan() only sees the newest SCAN_LIMIT rows per shard, so an old memory that matches by meaning
        alone was invisible. Returns [(table, fts-shaped row)]; [] when the native layer is unavailable,
        which tells the caller to use scan(). *corpus* limits the search to that corpus' shard file BEFORE
        the top-k is taken: filtering afterwards could leave nothing when the corpus' best rows rank below
        the global top-k.
        """
        from .native import layer
        blob = vec_to_blob(qvec)
        wanted = (corpus + ".db") if corpus else None
        pairs = [(str(p), t) for t in tables for p in self.shards(t) if wanted is None or p.name == wanted]
        if not blob or not pairs or not layer.available():
            return []
        hits = layer.vec_topk(pairs, blob, int(k), scope, memory_class)
        if hits is None:
            return []
        out: list[tuple[str, tuple]] = []
        # Hits carry their own table: one database file may hold several vector tables, so the path alone
        # cannot say which table a row id belongs to.
        for path, table, rid, _sim in hits:
            p = Path(path)
            try:
                row = self.table_conn(p, table).execute(
                    "SELECT id, text, kind, scope, ts, vector, memory_class, subject, ref FROM " + table
                    + " WHERE id = ?", (rid,)).fetchone()
            except Exception:
                continue
            if row:
                out.append((table, row[:8] + (p.name, row[8])))
        return out

    @guarded
    @serialized
    def scan(self, table: str, limit: int = 3000, scope: str | None = None,
             memory_class: str | None = None, subject: str | None = None) -> list[tuple]:
        rows: list[tuple] = []
        for path in self.shards(table):
            conn = self.table_conn(path, table)
            sql = "SELECT id, text, kind, scope, ts, vector, memory_class, subject, confidence FROM " + table
            where: list[str] = []
            params: list[Any] = []
            if scope:
                where.append("scope = ?")
                params.append(scope)
            if memory_class:
                where.append("memory_class = ?")
                params.append(memory_class)
            if subject:
                where.append("subject = ?")
                params.append(subject)
            if where:
                sql += " WHERE " + " AND ".join(where)
            sql += " ORDER BY ts DESC LIMIT ?"
            params.append(limit)
            try:
                rows.extend(conn.execute(sql, params).fetchall())
            except Exception:
                continue
        rows.sort(key=lambda r: float(r[4] or 0.0), reverse=True)
        return rows[:limit]

    # ---------------------------------------------------------------- reporting
    @guarded
    @serialized
    def stats(self) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for path in sorted(self._root.rglob("*.db")):
            if path.name == INDEX_FILE:
                continue
            info: dict[str, Any] = {"path": str(path.relative_to(self._root)), "bytes": path.stat().st_size}
            try:
                conn = sqlite3.connect(str(path))
                names = [r[0] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                    " AND name NOT LIKE '%_fts%' AND name NOT LIKE '%_data' AND name NOT LIKE '%_idx'"
                    " AND name NOT LIKE '%_config' AND name NOT LIKE '%_docsize' AND name NOT LIKE '%_content'")]
                for name in names:
                    try:
                        info["table"] = name
                        info["rows"] = int(conn.execute("SELECT COUNT(*) FROM " + name).fetchone()[0])
                        info["min_ts"], info["max_ts"] = conn.execute(
                            "SELECT MIN(ts), MAX(ts) FROM " + name).fetchone()
                    except Exception:
                        continue
                conn.close()
            except Exception as exc:
                info["error"] = str(exc)
            out.append(info)
        return out
