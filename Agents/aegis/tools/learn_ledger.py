"""Validate and promote AEGIS learn ledgers (adapted from the Dropbox `2. Learn Residues` /learn format).

A ledger records what a test run taught. Promotion into permanent rules is gated:
only `durable` + `high`/`medium` confidence heuristics with evidence and an invalidation
condition may be promoted; provisional ones and anything under Do-not-promote may not.
"""
from __future__ import annotations

import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from aegis_ledger import redact  # noqa: E402

SECTIONS = ["1. Input Registry", "2. Heuristic Register", "3. Delta Log", "4. Action Chronicle",
            "5. What changed and why", "6. Next load", "7. Do-not-promote"]
VERDICTS = {"GO", "CONDITIONAL GO", "NO-GO", "INSUFFICIENT EVIDENCE"}


class LedgerFormatError(Exception):
    pass


def _front(text: str) -> dict:
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise LedgerFormatError("missing front matter")
    out = {}
    for line in m.group(1).splitlines():
        k = re.match(r"\s+(idempotency_key|date|target|verdict):\s*(.+)$", line)
        if k:
            out[k.group(1)] = k.group(2).strip()
    return out


def parse(text: str) -> dict:
    fm = _front(text)
    for k in ("idempotency_key", "date", "target", "verdict"):
        if not fm.get(k) or fm[k].startswith("<"):
            raise LedgerFormatError(f"front matter field not filled: {k}")
    if fm["verdict"] not in VERDICTS:
        raise LedgerFormatError(f"invalid verdict {fm['verdict']!r}")
    body = text.split("\n---\n", 1)[1]
    for s in SECTIONS:
        if not re.search(rf"^## {re.escape(s)}\s*$", body, re.M):
            raise LedgerFormatError(f"missing section: {s}")
    heur = []
    for m in re.finditer(r"^### (H\d+): (.+?)\n((?:- \*\*.+\n?)+)", body, re.M):
        fields = dict(re.findall(r"- \*\*(\w+):\*\* (.+)", m.group(3)))
        heur.append({"id": m.group(1), "rule": m.group(2).strip(), **{k.lower(): v.strip() for k, v in fields.items()}})
    dnp = body.split("## 7. Do-not-promote", 1)[1]
    return {"front": fm, "heuristics": heur, "do_not_promote": dnp.lower()}


def validate(text: str) -> list[str]:
    """Return a list of problems; empty means the ledger is well-formed."""
    try:
        led = parse(text)
    except LedgerFormatError as e:
        return [str(e)]
    probs = []
    for h in led["heuristics"]:
        for need in ("label", "confidence", "evidence", "invalidation"):
            if not h.get(need) or h[need].startswith("<"):
                probs.append(f"{h['id']}: missing {need}")
        if h.get("label") not in ("durable", "provisional"):
            probs.append(f"{h['id']}: label must be durable|provisional")
        if h.get("confidence") not in ("high", "medium", "low"):
            probs.append(f"{h['id']}: confidence must be high|medium|low")
        if re.search(r"(?i)\bPROPOSED\b", h.get("evidence", "")) and "EXECUTED" not in h.get("evidence", "").upper():
            probs.append(f"{h['id']}: evidence is PROPOSED only (K2: proposed tests have no evidentiary weight)")
    if redact(text) != text:
        probs.append("ledger contains secret-shaped strings; redact before saving")
    return probs


def promotable(text: str) -> list[dict]:
    """Heuristics eligible for promotion into AEGIS rules."""
    led = parse(text)
    if validate(text):
        raise LedgerFormatError("cannot promote from an invalid ledger: " + "; ".join(validate(text)))
    out = []
    for h in led["heuristics"]:
        if h["label"] != "durable" or h["confidence"] == "low":
            continue
        if h["id"].lower() in led["do_not_promote"] or h["rule"].lower() in led["do_not_promote"]:
            continue
        out.append(h)
    return out


def is_duplicate_run(text: str, existing_keys: set[str]) -> bool:
    """Idempotency: the same run key must not be appended twice."""
    return parse(text)["front"]["idempotency_key"] in existing_keys


if __name__ == "__main__":
    src = open(sys.argv[1], encoding="utf-8").read()
    p = validate(src)
    print("\n".join(p) or "ok")
    sys.exit(1 if p else 0)
