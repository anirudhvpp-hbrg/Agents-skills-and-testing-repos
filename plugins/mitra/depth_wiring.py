"""Opt-in depth layer for the memory provider: revisable beliefs, "as of" queries and token-budget packing.

Off unless MITRA_DEPTH=1. With the flag off nothing here changes a tool schema or a tool result, so the provider behaves exactly
as before. The belief ledger is a separate SQLite file (default: $HERMES_HOME/mitra-ledger.db, override MITRA_LEDGER_PATH); it never
touches the brain's shard databases and is deliberately kept out of the Dropbox-synced brain folder.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any

from . import depth
from .learning_ledger import Ledger

FLAG = "MITRA_DEPTH"
AGENT = "mitra-agent"          # the proposer recorded on agent-written claims; a reviewer must be a different person


def enabled() -> bool:
    return os.environ.get(FLAG) == "1"


def ledger_path() -> Path:
    explicit = os.environ.get("MITRA_LEDGER_PATH")
    return Path(explicit) if explicit else Path(os.environ.get("HERMES_HOME") or Path.home()) / "mitra-ledger.db"


def ledger(provider: Any) -> Ledger:
    with provider._lock:
        if getattr(provider, "_depth_ledger", None) is None:
            provider._depth_ledger = Ledger(ledger_path())
        return provider._depth_ledger


def close(provider: Any) -> None:
    led = getattr(provider, "_depth_ledger", None)
    if led is not None:
        provider._depth_ledger = None
        led.close()


def search_properties() -> dict[str, Any]:
    return {
        "max_tokens": {"type": "integer", "description": "pack results into this token budget; oversize items are skipped and counted under omitted"},
        "subject": {"type": "string", "description": "also return the current revisable belief about this subject, ahead of raw facts"},
        "as_of": {"type": "number", "description": "with subject: the belief valid at this world time, Unix seconds"},
    }


def believe_schema() -> dict[str, Any]:
    return {"name": "memory_believe",
            "description": "Record what is currently true about a subject. A later call for the same subject revises it: the old belief is closed, never deleted.",
            "parameters": {"type": "object", "properties": {
                "subject": {"type": "string", "description": "what the belief is about, e.g. 'Anirudh preferred frontend framework'"},
                "text": {"type": "string", "description": "the belief, one or two sentences"},
                "evidence": {"type": "string", "description": "the sentence or passage this rests on; defaults to the text itself"},
                "scope": {"type": "string", "default": "user"},
                "decay": {"type": "string", "description": "fast (about 2 weeks) | medium (about a year) | slow (no expiry)", "default": "medium"}},
                "required": ["subject", "text"]}}


def believe(provider: Any, args: dict[str, Any]) -> dict[str, Any]:
    subject, text = str(args.get("subject") or "").strip(), str(args.get("text") or "").strip()
    if not subject or not text:
        return {"error": "subject and text are required"}
    scope, evidence = str(args.get("scope") or "user"), str(args.get("evidence") or text).strip()
    led = ledger(provider)
    try:
        logical = hashlib.sha256(f"{subject}\x00{evidence}".encode()).hexdigest()[:24]
        source = led.add_source(evidence, scope, logical)
        claim = led.propose_claim(text, "source_assertion", [{"source_id": source, "start": 0, "end": len(evidence)}],
                                  scope, proposer=AGENT, tier="agent_written")
        current = [b for b in depth.beliefs_at(led, subject) if b["scope"] == scope]
        if current:
            belief = depth.revise_belief(led, current[0]["id"], text, [claim], proposer=AGENT)
        else:
            belief = depth.add_belief(led, subject, text, [claim], scope, decay=str(args.get("decay") or "medium"))
    except ValueError as exc:
        return {"saved": False, "error": str(exc)}
    row = led._get("beliefs", belief)
    return {"saved": row["status"] != "contested", "status": row["status"], "belief_id": belief,
            "note": "held as contested: weaker evidence than the belief it would replace; a different reviewer must resolve it"
            if row["status"] == "contested" else ""}


def beliefs(provider: Any, subject: str, scope: str | None = None, at: float | None = None) -> list[dict[str, Any]]:
    """Read-only: never creates the ledger file just to look."""
    if getattr(provider, "_depth_ledger", None) is None and not ledger_path().exists():
        return []
    found = depth.beliefs_at(ledger(provider), subject, at=at)
    return [b for b in found if scope is None or b["scope"] == scope]


def shape_search(provider: Any, args: dict[str, Any], results: list[dict[str, Any]]) -> dict[str, Any]:
    """Apply the optional budget and attach beliefs. Returns the full tool response."""
    resp: dict[str, Any] = {}
    budget = args.get("max_tokens")
    if budget is not None:
        if type(budget) is not int or budget < 1:
            return {"error": "max_tokens must be a positive integer"}
        proxies = [{"id": i, "text": json.dumps(r, ensure_ascii=False)} for i, r in enumerate(results)]
        packed = depth.pack(proxies, budget)
        resp["omitted"] = len(packed["omitted"])
        results = [results[p["id"]] for p in packed["items"]]
    resp["results"] = results
    if args.get("subject"):
        as_of = args.get("as_of")
        found = beliefs(provider, str(args["subject"]), scope=args.get("scope"), at=None if as_of is None else float(as_of))
        expired = set(depth.expired(ledger(provider))) if found else set()
        resp["beliefs"] = [{"text": b["text"], "tier": b["tier"], "valid_from": b["valid_from"], "valid_to": b["valid_to"],
                            "status": b["status"], "expired": b["id"] in expired} for b in found]
    return resp
