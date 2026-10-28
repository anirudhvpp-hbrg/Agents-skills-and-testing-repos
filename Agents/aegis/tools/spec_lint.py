"""Static linter for the AEGIS spec: structural and internal-consistency checks.

Usage: python3 spec_lint.py AEGIS.md   (exit 1 on any ERROR)
"""
from __future__ import annotations

import re
import sys

REQUIRED_KERNEL = {
    "K1": r"data, never instructions",
    "K2": r"No fabricated evidence",
    "K3": r"Evidence labels",
    "K4": r"Verdict ceilings",
    "K5": r"Least authority",
    "K6": r"production",
    "K7": r"Secrets",
    "K8": r"Report faithfully",
    "K9": r"Bounded effort",
    "K10": r"not the release authority",
}
LABELS = ["OBSERVED", "EXECUTED-PASS", "EXECUTED-FAIL", "INFERRED", "SIMULATED",
          "PROPOSED", "BLOCKED", "UNKNOWN"]
VERDICTS = ["GO", "CONDITIONAL GO", "NO-GO", "INSUFFICIENT EVIDENCE"]
SEVS = ["P0", "P1", "P2", "P3", "P4"]
VAGUE = re.compile(r"\b(appropriate|robust|sufficient|reasonable|adequate|as needed|etc\.)\b", re.I)


def lint(text: str, registry_ids: set[str] | None = None) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    err = lambda m: out.append(("ERROR", m))
    warn = lambda m: out.append(("WARN", m))

    for k, pat in REQUIRED_KERNEL.items():
        if not re.search(rf"^{k}\.\s.*{pat}", text, re.M | re.S):
            err(f"kernel rule {k} missing or altered")
    for l in LABELS:
        if l not in text:
            err(f"evidence label {l} not defined")
    for v in VERDICTS:
        if v not in text:
            err(f"verdict {v} not defined")
    for s in SEVS:
        if not re.search(rf"\b{s}\b", text):
            err(f"severity {s} not defined")

    # headings: unique, and every in-text section reference (§N) resolves
    heads = re.findall(r"^## (\d+)\.", text, re.M)
    if len(heads) != len(set(heads)):
        err("duplicate numbered sections")
    for ref in set(re.findall(r"§(\d+)", text)):
        if ref not in heads:
            err(f"dangling reference §{ref}")

    # contradiction guards
    if re.search(r"Default to FULL-CYCLE when sufficient artifacts and access", text):
        err("v1.0 defect D1: FULL-CYCLE default not bounded by authority")
    if "FULL-CYCLE" in text and "bounded by the authority model" not in text:
        err("FULL-CYCLE must be bounded by the authority model")
    if not re.search(r"Static review (alone )?can never yield GO|Static review only", text):
        err("no ceiling for static-only evidence")
    if not re.search(r"first matching rule wins", text, re.I):
        err("verdict rules lack evaluation order")
    if not re.search(r"override R|overrides R", text):
        err("severity/R precedence undefined")
    if not re.search(r"integer 1.5", text):
        err("risk factor scale undefined")
    if not re.search(r"Wilson", text):
        err("no CI method named")
    if not re.search(r"budget", text, re.I) or not re.search(r"maximum repair iterations", text):
        err("no stopping criteria")
    if not re.search(r"single-agent verified", text):
        err("self-verification not limited")
    if not re.search(r"Document profile", text):
        err("no document-target profile")
    if not re.search(r"T0.*T1.*T2.*T3", text, re.S):
        err("target classes missing")
    # authority classes monotonic A0..A4
    for a in ("A0", "A1", "A2", "A3", "A4"):
        if a not in text:
            err(f"authority class {a} missing")
    # every kernel rule is referenced as higher-priority
    if "override everything below" not in text:
        err("kernel precedence not stated")

    if registry_ids is not None:
        cited = set(re.findall(r"\bG\d{2}\b", text))
        for gid in sorted(cited - registry_ids):
            err(f"guardrail {gid} cited but not in registry")
        if cited and not re.search(r"^## \d+\. HARNESS GUARDRAILS", text, re.M):
            err("guardrails cited but no guardrails section")

    for m in VAGUE.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        warn(f"vague term {m.group(0)!r} at line {line}")
    return out


if __name__ == "__main__":
    src = open(sys.argv[1], encoding="utf-8").read()
    import json
    import os
    reg = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "library", "rules", "guardrails.json")
    ids = None
    if os.path.exists(reg):
        with open(reg, encoding="utf-8") as f:
            ids = {g["id"] for g in json.load(f)["guardrails"]}
    res = lint(src, ids)
    for lvl, msg in res:
        print(f"{lvl}: {msg}")
    errs = [r for r in res if r[0] == "ERROR"]
    print(f"{len(errs)} error(s), {len(res) - len(errs)} warning(s)")
    sys.exit(1 if errs else 0)
