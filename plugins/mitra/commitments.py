"""Commitments ledger: an instruction the user gave cannot silently disappear.

Why it exists: an agent that holds the user's instructions only in its own context can lose one (a rewritten plan, a compacted
conversation, a large item put behind smaller ones) and then report the omission as a "limitation". Here every directive found in a
user message is written to disk, comes back in every prompt until it is closed, and a closing report is checked against it.

Rules the code enforces (they are the point; do not soften them):
  * Only the USER can drop a directive (``waive``). The agent can close one as ``done`` (with evidence), park it as ``blocked`` (with
    what is needed from the user) or reclassify it as ``not_actionable`` (with a reason). Never as "skipped".
  * ``blocked`` and ``not_actionable`` items must be named in the closing report, or the report fails the gate.
  * An open item fails the gate outright: "nothing was skipped" cannot be said while one is open.
Extraction is deterministic and deliberately over-inclusive: a false positive costs one line to reclassify in view of the user; a
miss is the failure this module exists to prevent.
"""
from __future__ import annotations

import os
import re
import sqlite3
import json
import logging
import socket
import threading
import time
import uuid
from pathlib import Path
from typing import Any

from .guard import InFlight, guarded

FLAG = "MITRA_COMMITMENTS"          # on unless set to 0
STATES = ("open", "done", "blocked", "not_actionable", "waived")
SETTLED = ("done", "waived")

_VERBS = (
    "add|apply|ask|assess|audit|automate|backup|build|call|change|check|clean|commit|compare|connect|convert|create|decide|delete|deploy|"
    "design|diagnose|document|download|enable|ensure|evaluate|explain|extend|find|fix|generate|give|harden|implement|improve|install|"
    "integrate|investigate|keep|learn|list|log|make|measure|merge|migrate|monitor|move|optimi[sz]e|plan|prepare|print|prove|publish|"
    "read|rebuild|record|refactor|remove|rename|report|research|resolve|review|rewrite|run|save|scan|search|send|set|show|simulate|"
    "start|stop|study|summari[sz]e|take|tell|test|track|train|update|upgrade|use|validate|verify|wire|write|"
    "cover|confirm|continue|finish|handle|include|reproduce|exercise|inspect|launch|stress|soak|watch"
)
_MODAL = (r"(?:make sure|ensure|must|should|need(?:s)? to|have to|i want|i need|we need|don'?t|do not|never|always|please|can you|could you|will you|"
          r"i (?:told|asked) you to|i said)")
# Learned from the user's real corrections: "recheck" and "re-run" are imperatives, and a stated limit ("only two files",
# "every 1 hour, not 5 minutes") is a requirement even without a verb. Missing these is how an instruction gets dropped.
_START = re.compile(rf"^(?:and |also |then |now |next |please |just )*(?:re-?(?:check|run|test|do|try|verify|read|build|start|apply|make|visit|open)|{_VERBS})\b", re.IGNORECASE)
_CONSTRAINT = re.compile(r"\b(?:only (?:\d+|one|two|three|four|five)|exactly \d+|at (?:least|most) \d+|every \d+|not \d+ ?\w+|no more than|no fewer than)\b", re.IGNORECASE)
_HAS_MODAL = re.compile(rf"\b{_MODAL}\b", re.IGNORECASE)
_SPLIT = re.compile(rf"(?<=[.!?])\s+|\n+|;\s+|,?\s+(?:and then|and also|then also|also)\s+|,\s+(?=re-?\w+\b|(?:{_VERBS})\b)", re.IGNORECASE)
_WAIVE = re.compile(r"\b(?:drop|skip|forget|cancel|ignore|no longer need|not now|leave out|never mind|don'?t bother with)\b", re.IGNORECASE)


NL = chr(10)


def enabled() -> bool:
    return os.environ.get(FLAG, "1") != "0"


def ledger_path() -> Path:
    explicit = os.environ.get("MITRA_COMMITMENTS_PATH")
    return Path(explicit) if explicit else Path(os.environ.get("HERMES_HOME") or Path.home()) / "mitra-commitments.db"


def extract(message: str) -> list[str]:
    """Directive clauses in a user message, in order. Over-inclusive on purpose."""
    found: list[str] = []
    for raw in _SPLIT.split(message or ""):
        clause = re.sub(r"\s+", " ", (raw or "").strip(" -*•\t"))
        if len(clause) < 5 or clause.endswith("?") and not _HAS_MODAL.search(clause):
            continue
        if _START.match(clause) or _HAS_MODAL.search(clause) or _CONSTRAINT.search(clause):
            found.append(clause[:400])
    return found


logger = logging.getLogger(__name__)


def events_dir(db_path: Path) -> Path:
    explicit = os.environ.get("MITRA_EVENTS_DIR")
    return (Path(explicit) if explicit else db_path.parent / "mitra-events") / "commitments"


class Commitments:
    """The database is a cache. Every change is also appended to a per-day, per-machine JSONL event file (safe to sync through
    Dropbox: no shared mutable file), and ``rebuild`` restores the ledger from those events alone."""

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path else ledger_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.events = events_dir(self.path)
        self._lock = threading.RLock()
        self._inflight = InFlight()
        self._db = sqlite3.connect(self.path, timeout=5, check_same_thread=False)
        self._db.execute("pragma journal_mode=WAL")
        self._db.execute(
            "create table if not exists commitments(id integer primary key autoincrement, session text, text text not null, "
            "state text not null default 'open', note text not null default '', created real not null, updated real not null)")
        if "uid" not in {r[1] for r in self._db.execute("pragma table_info(commitments)")}:
            self._db.execute("alter table commitments add column uid text")
        for cid, session, text, state, note, created in self._db.execute(
                "select id,session,text,state,note,created from commitments where uid is null").fetchall():
            uid = uuid.uuid4().hex                      # rows from before the event log existed are written into it once
            self._db.execute("update commitments set uid=? where id=?", (uid, cid))
            self._emit({"ev": "add", "uid": uid, "session": session, "text": text, "ts": created})
            if state != "open":
                self._emit({"ev": "state", "uid": uid, "state": state, "note": note, "ts": time.time()})
        self._db.commit()

    def _emit(self, event: dict[str, Any]) -> None:
        try:
            day = time.strftime("%Y/%m/%d", time.gmtime(event["ts"]))
            target = self.events / day / f"{socket.gethostname()}.jsonl"
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + NL)
        except OSError:
            logger.warning("could not append to the commitments event log", exc_info=True)

    @classmethod
    def rebuild(cls, events: str | Path, path: str | Path) -> Commitments:
        """A new ledger at ``path`` reconstructed from event files alone (the cache can be deleted and restored)."""
        found = []
        for f in Path(events).rglob("*.jsonl"):
            for line in f.read_text(encoding="utf-8").splitlines():
                try:
                    found.append(json.loads(line))
                except ValueError:
                    continue
        found.sort(key=lambda e: (e["ts"], e["ev"] != "add"))
        led = cls.__new__(cls)
        led.path = Path(path)
        led.path.parent.mkdir(parents=True, exist_ok=True)
        led.events = Path(events)
        led._lock = threading.RLock()
        led._inflight = InFlight()
        led._db = sqlite3.connect(led.path, timeout=5, check_same_thread=False)
        led._db.execute(
            "create table if not exists commitments(id integer primary key autoincrement, session text, text text not null, "
            "state text not null default 'open', note text not null default '', created real not null, updated real not null, uid text)")
        for e in found:
            if e["ev"] == "add":
                if not led._db.execute("select 1 from commitments where uid=?", (e["uid"],)).fetchone():
                    led._db.execute("insert into commitments(session,text,created,updated,uid) values(?,?,?,?,?)",
                                    (e.get("session", ""), e["text"], e["ts"], e["ts"], e["uid"]))
            elif e["ev"] == "state":
                led._db.execute("update commitments set state=?, note=?, updated=? where uid=?", (e["state"], e.get("note", ""), e["ts"], e["uid"]))
        led._db.commit()
        return led

    def close(self) -> None:
        self._inflight.close_when_idle(self._db.close)

    # ------------------------------------------------------------------ capture
    @guarded
    def capture(self, message: str, session: str = "") -> list[int]:
        """Record every directive in a user message; a message that waives something closes the matching items instead."""
        ids: list[int] = []
        with self._lock:
            if _WAIVE.search(message or ""):
                self._waive_matching(message)
            for clause in extract(message):
                if _WAIVE.search(clause):
                    continue
                dup = self._db.execute("select id from commitments where text=? and state not in ('done','waived')", (clause,)).fetchone()
                if dup:
                    ids.append(dup[0])
                    continue
                now, uid = time.time(), uuid.uuid4().hex
                cur = self._db.execute("insert into commitments(session,text,created,updated,uid) values(?,?,?,?,?)", (session, clause, now, now, uid))
                self._emit({"ev": "add", "uid": uid, "session": session, "text": clause, "ts": now})
                ids.append(cur.lastrowid)
            self._db.commit()
        return ids

    @guarded
    def add_raw(self, text: str, session: str = "") -> int:
        """Record text exactly as given (the agent noticed an instruction the extractor did not)."""
        if not (text or "").strip():
            raise ValueError("text required")
        with self._lock:
            now, uid = time.time(), uuid.uuid4().hex
            cur = self._db.execute("insert into commitments(session,text,created,updated,uid) values(?,?,?,?,?)", (session, text.strip()[:400], now, now, uid))
            self._db.commit()
            self._emit({"ev": "add", "uid": uid, "session": session, "text": text.strip()[:400], "ts": now})
            return cur.lastrowid

    def _waive_matching(self, message: str) -> None:
        words = {w for w in re.findall(r"[a-z]{5,}", message.lower())} - {"about", "please", "which", "should", "these", "those", "there"}
        for row in self._db.execute("select id,text,uid from commitments where state not in ('done','waived')").fetchall():
            overlap = words & set(re.findall(r"[a-z]{5,}", row[1].lower()))
            if len(overlap) >= 2:
                note, now = f"user waived: {message[:160]}", time.time()
                self._db.execute("update commitments set state='waived', note=?, updated=? where id=?", (note, now, row[0]))
                self._emit({"ev": "state", "uid": row[2], "state": "waived", "note": note, "ts": now})

    # ------------------------------------------------------------------ agent actions
    def done(self, cid: int, evidence: str) -> None:
        if not (evidence or "").strip():
            raise ValueError("done needs evidence: what was run or produced")
        self._set(cid, "done", evidence)

    def block(self, cid: int, needs: str) -> None:
        if not (needs or "").strip():
            raise ValueError("blocked needs what is required from the user")
        self._set(cid, "blocked", needs)

    def not_actionable(self, cid: int, reason: str) -> None:
        if not (reason or "").strip():
            raise ValueError("reclassifying needs a reason; it will be shown to the user")
        self._set(cid, "not_actionable", reason)

    def reopen(self, cid: int) -> None:
        self._set(cid, "open", "")

    def waive(self, cid: int, by_user_quote: str) -> None:
        """Only for a quoted user instruction; the agent has no other way to drop an item."""
        if not (by_user_quote or "").strip():
            raise ValueError("waive needs the user's words")
        self._set(cid, "waived", by_user_quote)

    @guarded
    def _set(self, cid: int, state: str, note: str) -> None:
        with self._lock:
            row = self._db.execute("select uid from commitments where id=?", (cid,)).fetchone()
            if not row:
                raise ValueError(f"no commitment C{cid}")
            now = time.time()
            self._db.execute("update commitments set state=?, note=?, updated=? where id=?", (state, note, now, cid))
            self._db.commit()
            self._emit({"ev": "state", "uid": row[0], "state": state, "note": note, "ts": now})

    # ------------------------------------------------------------------ read
    @guarded
    def rows(self, states: tuple[str, ...] | None = None) -> list[dict[str, Any]]:
        q = "select id,session,text,state,note,created from commitments"
        args: tuple = ()
        if states:
            q += " where state in ({})".format(",".join("?" * len(states)))
            args = states
        keys = ("id", "session", "text", "state", "note", "created")
        return [dict(zip(keys, r, strict=True)) for r in self._db.execute(q + " order by id", args).fetchall()]

    def _scoped(self, states: tuple[str, ...], session: str | None) -> tuple[list[dict[str, Any]], int]:
        """Rows for one conversation (plus global ones with no session) and the count of unresolved rows belonging to others.
        ``session=None`` means no scoping (command line, doctor)."""
        rows = self.rows(states)
        if session is None:
            return rows, 0
        mine = [r for r in rows if r["session"] in (session, "")]
        return mine, len(rows) - len(mine)

    def render_open(self, session: str | None = None) -> str:
        """Block for the system prompt / recall: survives compaction because it is rebuilt from disk every turn.
        With a session, only that conversation's instructions are shown in full; other conversations' are counted, so an
        unrelated chat is not cluttered but nothing is hidden (``commitments_list`` shows everything)."""
        items, elsewhere = self._scoped(("open", "blocked", "not_actionable"), session)
        if not items and not elsewhere:
            return ""
        lines = []
        if items:
            lines += ["Standing user instructions still unresolved (do not report the task finished while any is OPEN; "
                      "only the user can drop one; name BLOCKED and NOT_ACTIONABLE items in your final report as [C<id>]):"]
            lines += [f"- [C{r['id']}] {r['state'].upper()}: {r['text']}" + (f" -- {r['note']}" if r["note"] else "") for r in items]
        if elsewhere:
            lines.append(f"({elsewhere} unresolved instruction(s) from other conversations; `commitments_list` shows them.)")
        return "\n".join(lines)

    # ------------------------------------------------------------------ gate
    def gate(self, final_report: str, session: str | None = None) -> dict[str, Any]:
        """Check a closing report against the ledger (one conversation's items when ``session`` is given).
        ok=False means it must not be sent as it stands."""
        problems: list[str] = []
        for r in self._scoped(("open",), session)[0]:
            problems.append(f"C{r['id']} is still OPEN: {r['text'][:120]}")
        for r in self._scoped(("blocked", "not_actionable"), session)[0]:
            if not re.search(rf"\[?C{r['id']}\]?(?!\d)", final_report or ""):
                problems.append(f"C{r['id']} is {r['state']} but the report does not name it")
        for r in self._scoped(("done",), session)[0]:
            if not r["note"].strip():
                problems.append(f"C{r['id']} is marked done without evidence")
        return {"ok": not problems, "problems": problems}


def schemas() -> list[dict[str, Any]]:
    cid = {"type": "integer", "description": "commitment id (the number after C)"}
    return [
        {"name": "commitments_list", "description": "List the user's standing instructions and their state.",
         "parameters": {"type": "object", "properties": {}}},
        {"name": "commitments_add", "description": "Record an instruction the user gave that was not captured automatically.",
         "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
        {"name": "commitments_update", "description": "Close or park an instruction. done needs evidence; blocked needs what you need from the user; "
         "not_actionable needs a reason shown to the user. You cannot skip or drop one: only the user can.",
         "parameters": {"type": "object", "properties": {"id": cid, "state": {"type": "string", "enum": ["done", "blocked", "not_actionable"]},
                                                          "note": {"type": "string"}}, "required": ["id", "state", "note"]}},
        {"name": "commitments_gate", "description": "Check your final report against the standing instructions before sending it.",
         "parameters": {"type": "object", "properties": {"report": {"type": "string"}}, "required": ["report"]}},
    ]


def handle(ledger: Commitments, name: str, args: dict[str, Any]) -> dict[str, Any]:
    try:
        if name == "commitments_list":
            return {"commitments": ledger.rows()}
        if name == "commitments_add":
            text = str(args.get("text") or "")
            return {"ids": ledger.capture(text) or [ledger.add_raw(text)]}
        if name == "commitments_update":
            state, cid, note = str(args.get("state")), int(args["id"]), str(args.get("note") or "")
            {"done": ledger.done, "blocked": ledger.block, "not_actionable": ledger.not_actionable}[state](cid, note)
            return {"ok": True}
        if name == "commitments_gate":
            return ledger.gate(str(args.get("report") or ""))
    except (ValueError, KeyError) as exc:
        return {"error": str(exc)}
    return {"error": "unknown tool " + name}
