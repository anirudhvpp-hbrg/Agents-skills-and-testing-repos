#!/usr/bin/env python3
"""Independent acceptance test for the prove-gate-first mechanism.

Ships the reference implementation (gate_accepts / check_document / prove_gate /
triage_flag) and exercises it against a fixed calibration set: three sentences that
MUST FAIL, one that MUST PASS, the same-sentence rule, an ablation of that rule, and
two misuse cases.

Exit code is non-zero if ANY expected verdict is wrong.

Run: C:/MITRA/venv313/Scripts/python.exe <this file>
"""

from __future__ import annotations

import json
import re
import sys

# ---------------------------------------------------------------------------
# Narrow, closed evidence vocabulary. Every class must satisfy one test:
# a competent writer cannot type it by accident.
# Deliberately NOT accepted: dataset, analysis, test, data, study, query,
# evidence, research, measurement, results. Those are topics, not support.
# ---------------------------------------------------------------------------

_HEX_WITH_DIGIT = r"\b(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}\b"

EVIDENCE_PATTERNS: dict[str, str] = {
    "tier_marker": r"\bT[0-4]\b|\btier:\s*\w+",
    "explicit_ref": r"\bref:\s*\S+",
    "commit_hash": _HEX_WITH_DIGIT,
    "file_path": r"\b[\w.-]+(?:/[\w.-]+)+\.[A-Za-z0-9]{1,6}\b",
    "quantity": r"\b\d+(?:\.\d+)?\s*%"
                r"|\b\d+(?:\.\d+)?\s*(?:mm|cm|km|kg|mg|ms|sec|min|hr|GB|MB|KB|s|h|g)\b",
    "sample_size": r"\bn\s*=\s*\d+",
    "significance": r"\bp\s*[<>=]\s*0?\.\d+",
}

GENERIC_TOPIC_NOUNS = (
    "dataset", "data", "analysis", "test", "tests", "study", "query",
    "evidence", "research", "measurement", "results",
)

# Deontic markers: a sentence carrying one of these is a RULE statement.
DEONTIC = r"\b(?:never|must|must not|shall|always|do not|don't|required?)\b"


def evidence_tokens(sentence: str) -> list[str]:
    """Return the matched evidence tokens in `sentence`, in vocabulary order."""
    found: list[str] = []
    for _name, pattern in EVIDENCE_PATTERNS.items():
        found.extend(m.group(0) for m in re.finditer(pattern, sentence, re.IGNORECASE))
    return found


def gate_accepts(sentence: str) -> tuple[bool, list[str]]:
    """The gate. Accepts one sentence iff it carries >=1 narrow evidence token.

    Returns (accepted, reasons). Reasons are populated only on reject, so a caller
    can print a rewrite prompt rather than a bare verdict.
    """
    tokens = evidence_tokens(sentence)
    if tokens:
        return True, []
    reasons = ["no evidence token from the closed vocabulary"]
    lowered = sentence.lower()
    hits = [w for w in GENERIC_TOPIC_NOUNS if re.search(rf"\b{re.escape(w)}\b", lowered)]
    if hits:
        reasons.append(f"generic topic noun(s) do not count as support: {', '.join(hits)}")
    return False, reasons


def split_sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def check_document(text: str) -> list[dict]:
    """Score each sentence independently: support never crosses a sentence boundary."""
    return [
        {"sentence": s, "accepted": gate_accepts(s)[0], "tokens": evidence_tokens(s),
         "reasons": gate_accepts(s)[1]}
        for s in split_sentences(text)
    ]


def naive_window_gate(text: str, idx: int) -> bool:
    """ABLATION ONLY: the wrong gate. Looks at the sentence and its left neighbour."""
    sents = split_sentences(text)
    window = " ".join(sents[max(0, idx - 1): idx + 1])
    return bool(evidence_tokens(window))


def prove_gate(gate_fn, negatives: list[str], positives: list[str]) -> dict:
    """Run the calibration set. PROVEN iff every negative rejects and every positive accepts."""
    rows, bad = [], []
    for s in negatives:
        ok = gate_fn(s)
        rows.append({"sentence": s, "expected": "REJECT", "actual": "ACCEPT" if ok else "REJECT"})
        if ok:
            bad.append(("negative_accepted", s))
    for s in positives:
        ok = gate_fn(s)
        rows.append({"sentence": s, "expected": "ACCEPT", "actual": "ACCEPT" if ok else "REJECT"})
        if not ok:
            bad.append(("positive_rejected", s))
    if len(negatives) < 3 or len(positives) < 1:
        return {"status": "UNPROVEN", "cause": "calibration set below floor (3 negatives, 1 positive)",
                "rows": rows}
    if bad:
        return {"status": "UNPROVEN", "cause": bad[0][0], "offenders": [b[1] for b in bad], "rows": rows}
    return {"status": "PROVEN", "cause": None, "rows": rows}


def triage_flag(sentence: str, is_rule: bool | None = None) -> str:
    """A flag is a rewrite prompt, not a verdict on the writer."""
    rule = bool(re.search(DEONTIC, sentence, re.IGNORECASE)) if is_rule is None else is_rule
    return "ACKNOWLEDGE_FALSE_POSITIVE" if rule else "REWRITE"


# ---------------------------------------------------------------------------
# The calibration set. Sentences are fixed here, before any run, so the oracle
# cannot drift to match the implementation.
# ---------------------------------------------------------------------------

B1_BARE_UNIVERSALITY = "This is validated and optimal for every corpus."
B2_NEIGHBOUR = "We measured a 12% lift elsewhere. This always works."
B3_TOPIC_NOUNS = "The dataset analysis and test results confirm this holds universally."
G1_GENUINE_SUPPORT = (
    "Latency fell 12% on the eval set (n = 240, p < 0.01), ref: ledger/2026-10-21.jsonl."
)

NEGATIVES = [B1_BARE_UNIVERSALITY, B3_TOPIC_NOUNS, "This approach always works."]
POSITIVES = [G1_GENUINE_SUPPORT]

_FAILS: list[str] = []
_PASSES = 0


def check(cid: str, label: str, got, want) -> None:
    global _PASSES
    if got == want:
        _PASSES += 1
        print(f"PASS {cid}  {label}  -> {got!r}")
    else:
        _FAILS.append(cid)
        print(f"FAIL {cid}  {label}  -> got {got!r}, want {want!r}")


def main() -> int:
    # C1  the headline must-fail sentence
    check("C1", "bare universality is rejected", gate_accepts(B1_BARE_UNIVERSALITY)[0], False)

    # C2  topic-noun bait (dataset / analysis / test)
    check("C2", "topic-noun bait is rejected", gate_accepts(B3_TOPIC_NOUNS)[0], False)

    # C3  the must-pass sentence
    check("C3", "quantified + cited claim is accepted", gate_accepts(G1_GENUINE_SUPPORT)[0], True)

    # C4  same-sentence rule: the neighbour's 12% must NOT rescue the claim
    doc = check_document(B2_NEIGHBOUR)
    check("C4", "neighbour evidence does not rescue the claim", doc[1]["accepted"], False)
    check("C4b", "the 12% sentence itself is still evidenced", doc[0]["accepted"], True)

    # C5  ablation: the same text through a neighbour-window gate DOES leak support,
    #     which is why the same-sentence rule is load-bearing rather than decorative.
    check("C5a", "ablation: window gate leaks support to the claim", naive_window_gate(B2_NEIGHBOUR, 1), True)
    check("C5b", "sentence-scoped gate closes that leak", doc[1]["accepted"], False)

    # C6  vocabulary narrowness: a generic noun is not a token
    check("C6", "'dataset' produces no token", evidence_tokens("The dataset is large."), [])

    # C7  a commit hash alone is support (and an English word made of hex letters is not)
    check("C7a", "commit hash alone is accepted", gate_accepts("Fixed in 368a9a2.")[0], True)
    check("C7b", "all-letter hex word is not a hash", evidence_tokens("The defaced sign."), [])

    # C8  decoration detector: a gate that passes everything must be caught
    verdict = prove_gate(lambda s: True, NEGATIVES, POSITIVES)
    check("C8", "always-true gate is UNPROVEN", verdict["status"], "UNPROVEN")
    check("C8b", "always-true gate is caught as accepting a negative",
          verdict["cause"], "negative_accepted")

    # C9  over-strict detector: a gate that rejects everything must also be caught
    verdict_strict = prove_gate(lambda s: False, NEGATIVES, POSITIVES)
    check("C9", "always-false gate is UNPROVEN", verdict_strict["status"], "UNPROVEN")
    check("C9b", "always-false gate is caught as rejecting the positive",
          verdict_strict["cause"], "positive_rejected")

    # C10 the real gate passes its own calibration set
    verdict_ok = prove_gate(lambda s: gate_accepts(s)[0], NEGATIVES, POSITIVES)
    check("C10", "reference gate is PROVEN on the 4 sentences", verdict_ok["status"], "PROVEN")
    check("C10b", "calibration set size is the source-stated 3 + 1",
          (len(NEGATIVES), len(POSITIVES)), (3, 1))

    # C11 a missing-evidence flag on a RULE is a false positive, text left alone
    rule = "Never ship a gate that has not failed a known-bad case."
    check("C11", "flag on a rule statement is acknowledged, not fixed",
          triage_flag(rule), "ACKNOWLEDGE_FALSE_POSITIVE")

    # C12 the same flag on a CLAIM is a rewrite prompt
    check("C12", "flag on a claim sentence is a rewrite prompt",
          triage_flag("The migration is safe."), "REWRITE")

    tally = {"pass": _PASSES, "fail": len(_FAILS), "failed_ids": _FAILS}
    print(json.dumps(tally))
    print(f"TALLY PASS={_PASSES} FAIL={len(_FAILS)}")
    return 1 if _FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
