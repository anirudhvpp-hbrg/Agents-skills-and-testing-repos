---
learn_run:
  idempotency_key: <date>|<target>|<mode>
  date: <YYYY-MM-DD>
  target: <what AEGIS tested>
  verdict: <GO|CONDITIONAL GO|NO-GO|INSUFFICIENT EVIDENCE>
---

# AEGIS learn ledger: <target>

## 1. Input Registry
| ID | Type | Content | Source | Effect on the work | Sensitivity |
|---|---|---|---|---|---|

## 2. Heuristic Register
### H1: <rule, one sentence>
- **Label:** durable | provisional
- **Confidence:** high | medium | low
- **Evidence:** <ledger run IDs or defect IDs; executed, not proposed>
- **Invalidation:** <what would make this rule wrong>
- **Transfer:** <where else it applies>

## 3. Delta Log
| ID | Axis | BEFORE | AFTER | Evidence |
|---|---|---|---|---|

## 4. Action Chronicle
| ID | Actor | Action | Artifact | Outcome |
|---|---|---|---|---|

## 5. What changed and why

## 6. Next load
<which test, rule or fixture to load first next time>

## 7. Do-not-promote
- <one-off facts, session-local quirks, anything provisional or unverified>
