"""Evolution: generate new capability from what the agent actually did.

Terraforming reshapes the host with what the corpus already knows. Evolution is the other half: it watches
turns, recognises a procedure the agent repeats, and writes that procedure as a skill — so the next time it
is a capability rather than a rediscovery.

The loop
    observe   every completed turn records (tools used, shape of the task) into an append-only journal
    extract   a pattern is a tool sequence that succeeded more than once and has no skill yet
    write     the pattern becomes SKILL.md with the steps it observed, marked `evolved`
    keep      a skill is only written when it is new or its content changed; nothing is overwritten

What it deliberately does NOT do
    It does not rewrite its own source, and it does not touch core files. "Self-modification" that edits the
    engine is unreviewable; generating skills through the host's own skill directory is the same capability
    with a boundary that can be audited and reverted.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import time
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger("mitra_hermes.evolution")

JOURNAL = "mitra-evolution.jsonl"
MIN_OCCURRENCES = 2          # a pattern seen once is an anecdote
MAX_JOURNAL = 5000           # bounded: the journal is a signal, not an archive
MARK = "<!-- evolved by mitra-hermes-symbiote from observed turns -->"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:16]


def _slug(text: str, limit: int = 40) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:limit] or "procedure"


@dataclass
class Observation:
    """One completed turn, reduced to what can generalise."""
    tools: tuple[str, ...]
    intent: str               # a short, normalised shape of the request
    ok: bool = True
    ts: float = 0.0
    session: str = ""

    def key(self) -> str:
        return ">".join(self.tools)

    def to_dict(self) -> dict[str, Any]:
        return {"tools": list(self.tools), "intent": self.intent, "ok": self.ok,
                "ts": self.ts or time.time(), "session": self.session}


@dataclass
class Pattern:
    """A tool sequence that recurred, with the intents it served."""
    tools: tuple[str, ...]
    intents: list[str] = field(default_factory=list)
    count: int = 0

    def name(self) -> str:
        label = self.intents[0] if self.intents else "task"
        return _slug(f"{'-'.join(self.tools[:3])}-{label}")

    def signature(self) -> str:
        return _sha(self.key() + "|" + self.intents[0] if self.intents else self.key())

    def key(self) -> str:
        return ">".join(self.tools)


class Evolver:
    """Records turns, extracts patterns, and writes evolved skills."""

    def __init__(self, hermes_home: str | Path) -> None:
        self.home = Path(hermes_home)
        self.path = self.home / JOURNAL

    # ------------------------------------------------------------------ observe
    def record(self, tools: Iterable[str], intent: str, *, ok: bool = True, session: str = "") -> None:
        obs = Observation(tuple(str(t) for t in tools if t), self._normalise(intent), ok=ok,
                          ts=time.time(), session=session)
        if not obs.tools:
            return
        try:
            self.home.mkdir(parents=True, exist_ok=True)
            with open(self.path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(obs.to_dict(), ensure_ascii=False) + "\n")
            self._trim()
        except OSError as exc:
            logger.debug("could not record observation: %s", exc)

    @staticmethod
    def _normalise(intent: str) -> str:
        """A shape, not the sentence: what kind of work this was.

        Keeping the verb and the object type and dropping specifics is what lets two turns generalise:
        'summarise the Q3 budget spreadsheet' and 'summarise these meeting notes' share `summarise`.
        """
        words = re.findall(r"[a-z]{3,}", (intent or "").lower())
        stop = {"the", "and", "for", "with", "from", "into", "that", "this", "please", "could", "would",
                "should", "about", "then", "them", "they", "have", "make", "need", "want", "using", "use"}
        keep = [w for w in words if w not in stop][:4]
        return "-".join(keep) or "task"

    def _trim(self) -> None:
        try:
            lines = self.path.read_text(encoding="utf-8", errors="replace").splitlines()
            if len(lines) > MAX_JOURNAL:
                self.path.write_text("\n".join(lines[-MAX_JOURNAL:]) + "\n", encoding="utf-8")
        except OSError:
            pass

    # ------------------------------------------------------------------ read
    def observations(self) -> list[Observation]:
        try:
            rows = self.path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return []
        out: list[Observation] = []
        for line in rows[-MAX_JOURNAL:]:
            try:
                d = json.loads(line)
                out.append(Observation(tuple(d.get("tools") or ()), str(d.get("intent") or ""),
                                       bool(d.get("ok", True)), float(d.get("ts") or 0),
                                       str(d.get("session") or "")))
            except (ValueError, TypeError):
                continue
        return out

    # ------------------------------------------------------------------ extract
    def patterns(self, min_occurrences: int = MIN_OCCURRENCES) -> list[Pattern]:
        """Successful tool sequences seen often enough to be worth teaching."""
        counts: dict[str, Pattern] = {}
        for obs in self.observations():
            if not obs.ok or len(obs.tools) < 2:
                continue
            p = counts.setdefault(obs.key(), Pattern(obs.tools))
            p.count += 1
            if obs.intent and obs.intent not in p.intents:
                p.intents.append(obs.intent)
        return sorted((p for p in counts.values() if p.count >= min_occurrences),
                      key=lambda p: (-p.count, p.key()))

    # ------------------------------------------------------------------ write
    def evolve(self, *, force: bool = False, limit: int = 12) -> list[str]:
        """Write new skills for patterns that have none. Returns the paths written."""
        skills_root = self.home / "skills" / "mitra" / "evolved"
        written: list[str] = []
        for p in self.patterns()[:limit]:
            path = skills_root / p.name() / "SKILL.md"
            content = self._skill(p)
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                if path.is_file():
                    old = path.read_text(encoding="utf-8", errors="replace")
                    if old == content:
                        continue
                    if MARK not in old and not force:
                        continue
                path.write_text(content, encoding="utf-8")
                written.append(str(path))
            except OSError as exc:
                logger.debug("could not write %s: %s", path, exc)
        return written

    def _skill(self, p: Pattern) -> str:
        steps = [
            "1. Read the request and name the inputs you were given.",
            f"2. Use the tools in the order that worked before: {' → '.join(f'`{t}`' for t in p.tools)}.",
            "3. Check the result against the request before answering; if a step failed, say which one.",
            "4. Report what changed, what is verified, and what is left.",
        ]
        body = [
            (f"This procedure was observed **{p.count} times** and produced a result. It exists because the "
            f"same shape of work kept recurring."), "",
            f"**Work shapes it served**: {', '.join(p.intents[:6]) or 'unspecified'}", "",
            "## Steps", "",
            *steps, "",
            "## When not to use it", "",
            "- The request is a one-off with a different shape. Adapt, do not force the steps.",
            "- A step needs a tool this install does not have. Say so instead of simulating it.",
            "",
            MARK,
        ]
        extra = f"    occurrences: {p.count}\n    tools: [{', '.join(p.tools)}]\n"
        return (
            "---\n"
            f"name: {p.name()}\n"
            f"description: \"Observed procedure: {' → '.join(p.tools[:3])}\"\n"
            "version: 1.0.0\n"
            "author: Mitra Hermes\n"
            "license: MIT\n"
            "metadata:\n"
            "  mitra:\n"
            "    source: evolution\n"
            "    kind: evolved\n"
            f"{extra}"
            "---\n\n"
            f"# {p.name()}\n\n" + "\n".join(body) + "\n")

    # ------------------------------------------------------------------ report
    def report(self) -> dict[str, Any]:
        obs = self.observations()
        pats = self.patterns()
        return {"observations": len(obs), "successful": sum(1 for o in obs if o.ok),
                "patterns": len(pats),
                "top": [{"tools": list(p.tools), "count": p.count} for p in pats[:6]]}
