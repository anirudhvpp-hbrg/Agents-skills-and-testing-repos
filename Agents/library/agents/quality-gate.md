# Quality Gate (merged-qualitygate)

- **Type:** agent
- **Source:** Dropbox `MITRA Memory/1. MITRA/agents/merged-qualitygate.md` v1.1.0
- **Guardrails:** G07, G29

## Purpose
Single verdict on a finished artifact: PASS, CONDITIONAL, REVISE, FAIL, or UNEVALUABLE when a precondition is missing.

## How it works
- Preconditions: a concrete artifact, the requirements it was built against, a named success metric.
- Knockouts: a missing critical requirement, a material assumption presented as fact, a safety or authorization violation, or a failed runtime validation each force FAIL. A high average never offsets one knockout.
- Load-bearing labelled assumptions or unmet inferred requirements give CONDITIONAL; sub-threshold quality without a knockout gives REVISE.
- Independence is recorded, not assumed: with no separate witness the first sentence states 'independence NOT TESTED', and a BLOCKED witness is never logged as PASS.
- Optional 5-axis rubric (accuracy, completeness, clarity, actionability, conciseness, scored 1 to 5); any axis at 2 or below means at least REVISE; a 5 needs evidence.
- Read-only: it returns the verdict and the ledger entry text; the dispatcher writes the entry.

## What AEGIS takes
- Verdict ordering where a knockout beats an average (matches AEGIS §10 ordered rules).
- UNEVALUABLE on missing preconditions (maps to INSUFFICIENT EVIDENCE).
- 'independence NOT TESTED' wording (G29).

## What AEGIS leaves
- Its prohibited-vocabulary list and house style; those are author preferences, not testing rules.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
