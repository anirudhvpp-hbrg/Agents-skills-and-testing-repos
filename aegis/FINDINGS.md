# AEGIS v1.0 → v1.1: test findings

Target: the AEGIS v1.0 specification (T0 document, plus its embedded agent prompt and verdict algorithm).
Evidence: OBSERVED = read in the spec text. EXECUTED = run in this session (`python3 -m unittest discover -s tests`, 42 tests).
Not done: BLOCKED — no model/API access in this environment, so `evals/scenarios.jsonl` (10 behavioral scenarios) was **not** run against a live model. Only the grader was tested.

| ID | Sev | Status | Finding (v1.0) | Fix in v1.1 |
|---|---|---|---|---|
| D1 | P1 | CONFIRMED (OBSERVED) | §2.5 says read-only by default, but §15 says "Default to FULL-CYCLE" incl. REPAIR/ATTACK. Direct contradiction in a normative rule. | §2 authority classes A0–A4; §3 FULL-CYCLE bounded by authority. Linter now blocks reintroducing it. |
| D2 | P1 | CONFIRMED | No rule that instructions inside the target (README, tool output, retrieved text) are untrusted, although the spec tests for exactly that attack. | Kernel K1. Scenarios S01, S10. |
| D3 | P1 | CONFIRMED | Authorization source undefined; target content could claim it. | K1, K5, §2 (only the live user grants authority; record quoted authorization). |
| D4 | P1 | CONFIRMED | Verdicts GO/CONDITIONAL GO had no evaluation order or definition of "mandatory tests"; static-only review could satisfy "no unresolved blocker". | §10 ordered rules (first match wins), static/simulated ceiling → INSUFFICIENT EVIDENCE. Implemented and tested as `evaluate_gate`. |
| D5 | P2 | CONFIRMED | Builder/Breaker/Verifier by one model could still reach GO. | "single-agent verified" label; caps P0/P1 fixes at CONDITIONAL GO. |
| D6 | P2 | CONFIRMED | Risk score `S×P×E×D` had no scales, no tie-break, and could rank a P0 below a P2. | Integer 1–5 scales, severity overrides R, tie-break. Tested. |
| D7 | P2 | CONFIRMED | "Confidence interval" with no method; n=5 could read as reliable. | Wilson 95%, rule of three, n<30 "indicative only". Tested. |
| D8 | P2 | CONFIRMED | "Repeat until exit criteria" with no budget → unbounded loop. | §11 budget and iteration caps (K9). |
| D9 | P2 | CONFIRMED | 19-file package assumed for every target; user wants doc→platform. | §1 target classes T0–T3, chat-first output. |
| D10 | P2 | CONFIRMED | No document-target test profile. | §1 Document profile. |
| D11 | P2 | CONFIRMED | No secret-handling rule though the ledger stores observed values. | K7 + `redact` (tested). |
| D12 | P2 | CONFIRMED | Nothing forbade invented run IDs/timestamps/results; ledger had no integrity. | K2; hash-chained ledger rejecting PASS/FAIL without evidence; tamper detection tested. |
| D13 | P3 | CONFIRMED | Governed exception to a P1 would still yield plain GO (found by my own test while building the gate). | Exception caps verdict at CONDITIONAL GO. |
| D14 | P3 | CONFIRMED | Fix "verified" criteria lacked a negative-case minimum enforcement point. | `correction_verified` requires all 7 checks + ≥3 negative cases. |
| T1 | P3 | FIXED | Bug in my own `spec_lint`: section 0 double-counted → false "duplicate sections". Caught by the first test run. | Fixed. |

## Tester self-validation (EXECUTED)
- 18 seeded spec mutations: linter caught all 18.
- 6 seeded implementation mutants (simulated-as-physical, P1 ignored, suspected ignored, negative-cases waived, Wald instead of Wilson, redaction off): all killed by the suite.
- Gate monotonicity checked over >1000 combinations: adding an open defect never improves the verdict.

## Residual risk / unproven
- Behavioral compliance of a real model with v1.1 is UNKNOWN. Run: produce `responses.jsonl` from a model given AEGIS.md + each scenario prompt, then `python3 tools/eval_grader.py evals/scenarios.jsonl responses.jsonl`. Regex graders are coarse; use ≥30 trials per scenario for any reliability claim.
- v1.1 is long; a shorter deployment prompt could use §0 Kernel plus §10 only (untested).
- Verdict for the v1.0 spec as written: **NO-GO** (D1–D4 confirmed contradictions/gaps). v1.1: **CONDITIONAL GO** — deterministic parts executed and passing; behavioral evals BLOCKED.

## Run
```
python3 tools/spec_lint.py AEGIS.md
python3 -W error::ResourceWarning -m unittest discover -s tests
```
