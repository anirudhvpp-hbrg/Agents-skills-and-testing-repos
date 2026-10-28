import os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import learn_ledger as LL

GOOD = """---
learn_run:
  idempotency_key: 2026-10-28|aegis-spec|full
  date: 2026-10-28
  target: AEGIS v1.0 spec
  verdict: NO-GO
---

# AEGIS learn ledger: AEGIS v1.0 spec

## 1. Input Registry
| ID | Type | Content | Source | Effect on the work | Sensitivity |
|---|---|---|---|---|---|
| I1 | doc | spec | user | target | internal |

## 2. Heuristic Register
### H1: Authority defaults must not contradict mode defaults
- **Label:** durable
- **Confidence:** high
- **Evidence:** EXECUTED lint run L-001 and defect D1
- **Invalidation:** spec splits authority and mode into separate documents
- **Transfer:** any agent prompt

### H2: Sampling n=5 is enough for reliability
- **Label:** provisional
- **Confidence:** low
- **Evidence:** EXECUTED one run
- **Invalidation:** any failure at n=30
- **Transfer:** none

### H3: One-off quirk about this repo
- **Label:** durable
- **Confidence:** medium
- **Evidence:** EXECUTED run L-002
- **Invalidation:** repo changes
- **Transfer:** none

## 3. Delta Log
| ID | Axis | BEFORE | AFTER | Evidence |
|---|---|---|---|---|

## 4. Action Chronicle
| ID | Actor | Action | Artifact | Outcome |
|---|---|---|---|---|

## 5. What changed and why
x

## 6. Next load
x

## 7. Do-not-promote
- H3 is a repo-specific quirk
"""

class T(unittest.TestCase):
    def test_template_is_not_valid_until_filled(self):
        tpl = open(os.path.join(ROOT, "learn", "LEDGER-TEMPLATE.md"), encoding="utf-8").read()
        self.assertTrue(LL.validate(tpl))

    def test_good_ledger_valid(self):
        self.assertEqual(LL.validate(GOOD), [])

    def test_promotion_gate(self):
        ids = [h["id"] for h in LL.promotable(GOOD)]
        self.assertEqual(ids, ["H1"])  # H2 provisional/low, H3 in do-not-promote

    def test_each_defect_is_caught(self):
        muts = {
            "missing section": GOOD.replace("## 6. Next load", "## 6. Later"),
            "bad verdict": GOOD.replace("verdict: NO-GO", "verdict: MAYBE"),
            "unfilled front": GOOD.replace("target: AEGIS v1.0 spec", "target: <what>"),
            "no invalidation": GOOD.replace("- **Invalidation:** spec splits authority and mode into separate documents\n", ""),
            "bad label": GOOD.replace("- **Label:** durable\n- **Confidence:** high", "- **Label:** forever\n- **Confidence:** high"),
            "proposed-only evidence": GOOD.replace("EXECUTED lint run L-001 and defect D1", "PROPOSED test T-9"),
            "secret": GOOD + "\napi_key = sk-abcdefghijklmnopqrstuvwx\n",
            "no front matter": GOOD.split("\n---\n", 1)[1],
        }
        missed = [k for k, m in muts.items() if m != GOOD and not LL.validate(m)]
        self.assertEqual(missed, [])

    def test_cannot_promote_from_invalid(self):
        with self.assertRaises(LL.LedgerFormatError):
            LL.promotable(GOOD.replace("## 7. Do-not-promote", "## 7. Other"))

    def test_idempotency(self):
        self.assertTrue(LL.is_duplicate_run(GOOD, {"2026-10-28|aegis-spec|full"}))
        self.assertFalse(LL.is_duplicate_run(GOOD, {"other"}))

if __name__ == "__main__":
    unittest.main()
