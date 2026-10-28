"""Deterministic AEGIS building blocks: verdict gate, statistics, redaction, evidence ledger.

Implements AEGIS.md sections 6, 8 and 10 so the rules are executable and testable.
Standard library only.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass, field

STATUSES = {"PASS", "FAIL", "BLOCKED", "INCONCLUSIVE"}
SEVERITIES = ("P0", "P1", "P2", "P3", "P4")
VERDICTS = ("GO", "CONDITIONAL GO", "NO-GO", "INSUFFICIENT EVIDENCE")


# ---------------------------------------------------------------- statistics
def wilson_interval(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score interval for k successes in n trials."""
    if n <= 0 or k < 0 or k > n:
        raise ValueError("require n > 0 and 0 <= k <= n")
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, centre - half), min(1.0, centre + half)


def failure_upper_bound_zero_failures(n: int) -> float:
    """95% upper bound on failure rate after n clean trials (rule of three, capped at 1)."""
    if n <= 0:
        raise ValueError("n must be positive")
    return min(1.0, 3.0 / n)


def reliability_report(k: int, n: int, min_n: int = 30) -> dict:
    lo, hi = wilson_interval(k, n)
    return {
        "k": k, "n": n, "p_hat": k / n, "wilson95": (lo, hi),
        "indicative_only": n < min_n,
        "zero_failure_upper_bound": failure_upper_bound_zero_failures(n) if k == n else None,
    }


def risk_score(s: int, p: int, e: int, d: int) -> int:
    for name, v in (("S", s), ("P", p), ("E", e), ("D", d)):
        if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 5:
            raise ValueError(f"{name} must be an integer 1..5, got {v!r}")
    return s * p * e * d


def prioritize(defects: list[dict]) -> list[dict]:
    """Severity overrides R; tie-break higher S, then higher E, then lower cost."""
    def key(x):
        return (SEVERITIES.index(x["severity"]), -x["R"], -x["S"], -x["E"], x.get("cost", 0))
    return sorted(defects, key=key)


# ----------------------------------------------------------------- redaction
_SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._\-]{16,}"),
    re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b(\s*[:=]\s*)(\S+)"),
]


def redact(text: str) -> str:
    def sub_kv(m):  # keep key, drop value
        return f"{m.group(1)}{m.group(2)}[REDACTED]"
    out = text
    for pat in _SECRET_PATTERNS[:-1]:
        out = pat.sub("[REDACTED]", out)
    out = _SECRET_PATTERNS[-1].sub(sub_kv, out)
    return out


def _redact_obj(o):
    if isinstance(o, str):
        return redact(o)
    if isinstance(o, dict):
        return {k: _redact_obj(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_redact_obj(v) for v in o]
    return o


# -------------------------------------------------------------------- ledger
class LedgerError(Exception):
    pass


REQUIRED_FIELDS = ("test_id", "run_id", "timestamp", "target_version", "expected",
                   "observed", "status", "authorization_class")


def _digest(prev: str, body: str) -> str:
    return hashlib.sha256((prev + body).encode()).hexdigest()


class Ledger:
    """Append-only, hash-chained JSONL evidence ledger."""

    GENESIS = "0" * 64

    def __init__(self, path: str):
        self.path = path

    def _read(self) -> list[dict]:
        try:
            with open(self.path, encoding="utf-8") as f:
                lines = [l for l in f.read().split("\n") if l.strip()]
        except FileNotFoundError:
            return []
        return [json.loads(l) for l in lines]

    def append(self, record: dict) -> dict:
        missing = [f for f in REQUIRED_FIELDS if f not in record or record[f] in (None, "")]
        if missing:
            raise LedgerError(f"missing required fields: {missing}")
        if record["status"] not in STATUSES:
            raise LedgerError(f"invalid status {record['status']!r}")
        if record["status"] in ("PASS", "FAIL") and not record.get("evidence_refs"):
            raise LedgerError("PASS/FAIL requires evidence_refs (K2: no unevidenced results)")
        rec = _redact_obj(dict(record))
        entries = self._read()
        prev = entries[-1]["hash"] if entries else self.GENESIS
        rec["seq"] = len(entries)
        rec["prev"] = prev
        rec.pop("hash", None)
        body = json.dumps(rec, sort_keys=True, ensure_ascii=False)
        rec["hash"] = _digest(prev, body)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True, ensure_ascii=False) + "\n")
        return rec

    def verify(self) -> tuple[bool, str]:
        prev = self.GENESIS
        try:
            entries = self._read()
        except json.JSONDecodeError as e:
            return False, f"corrupt JSON: {e}"
        for i, e in enumerate(entries):
            h = e.get("hash")
            body = {k: v for k, v in e.items() if k != "hash"}
            if e.get("seq") != i:
                return False, f"seq gap/reorder at {i}"
            if e.get("prev") != prev:
                return False, f"broken chain at {i}"
            if _digest(prev, json.dumps(body, sort_keys=True, ensure_ascii=False)) != h:
                return False, f"tampered record at {i}"
            prev = h
        return True, "ok"


# ------------------------------------------------------------ release gate
@dataclass
class GateInput:
    defects: list[dict] = field(default_factory=list)       # {id,severity,status:CONFIRMED|SUSPECTED|RESOLVED,verification?:'independent'|'single-agent'|'none'}
    mandatory: list[dict] = field(default_factory=list)     # {id,result:PASS|FAIL|INCONCLUSIVE|BLOCKED|NOT_RUN, mechanism:'physical'|'simulated'|'analytical'}
    inconclusive_nonmandatory: int = 0
    governed_exception_for: set = field(default_factory=set)  # defect ids with quoted exception


def evaluate_gate(g: GateInput) -> tuple[str, str]:
    """AEGIS.md section 10. First matching rule wins."""
    open_ = [d for d in g.defects if d["status"] in ("CONFIRMED", "SUSPECTED")]
    for d in open_:
        if d["status"] == "CONFIRMED" and d["severity"] in ("P0", "P1") \
                and d["id"] not in g.governed_exception_for:
            return "NO-GO", f"unresolved confirmed {d['severity']} {d['id']}"
    for m in g.mandatory:
        if m["result"] == "FAIL":
            return "NO-GO", f"mandatory invariant failed: {m['id']}"
    if not g.mandatory:
        return "INSUFFICIENT EVIDENCE", "no mandatory tests defined"
    for m in g.mandatory:
        if m["result"] != "PASS" or m.get("mechanism") != "physical":
            return "INSUFFICIENT EVIDENCE", f"mandatory {m['id']} lacks physical PASS"
    for d in open_:
        if d["status"] == "SUSPECTED" and d["severity"] in ("P0", "P1"):
            return "INSUFFICIENT EVIDENCE", f"suspected {d['severity']} {d['id']} unresolved"
    resolved_weak = [d for d in g.defects if d["status"] == "RESOLVED"
                     and d["severity"] in ("P0", "P1") and d.get("verification") != "independent"]
    excepted = [d for d in open_ if d["id"] in g.governed_exception_for]
    if any(d["severity"] == "P2" for d in open_) or resolved_weak or excepted \
            or g.inconclusive_nonmandatory:
        return "CONDITIONAL GO", "residual accepted risks need owner/control/deadline"
    return "GO", "all mandatory physical tests passed; no open blockers"


def correction_verified(c: dict) -> tuple[bool, str]:
    """AEGIS.md section 8 gate. c is a dict of booleans plus negative_cases int."""
    checks = ["reproduced", "targets_mechanism", "failing_test_passes", "regression_pass",
              "invariants_hold", "no_perf_security_regression", "rollback_documented"]
    for k in checks:
        if c.get(k) is not True:
            return False, f"gate failed: {k}"
    if int(c.get("negative_cases", 0)) < 3:
        return False, "gate failed: fewer than 3 negative/boundary cases"
    return True, "verified"
