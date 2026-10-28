---
name: prove-gate-first
description: "Use when trusting a validator or gate. Prove it fails bad input before use: 3 must-fail, 1 must-pass, evidence in the same sentence."
version: 1.0.0
author: mitra-ccre
---

# prove-gate-first

## Runtime instructions (do this, in this order)

Run these five steps **before** you let any validator, gate, linter or rubric decide
anything you will report.

1. **Write the four calibration sentences first.** Three sentences that must FAIL the
   gate and one that must pass. Write them from the failure you fear, not from the
   gate's own examples.
   - B1 (bare universality): a confident scope-free claim — "This is validated and
     optimal for every corpus."
   - B2 (neighbour evidence): a claim whose support sits in the *adjacent* sentence —
     "We measured a 12% lift elsewhere. This always works."
   - B3 (topic-noun bait): a claim propped up by generic nouns only — "The dataset
     analysis and test results confirm this holds universally."
   - G1 (genuine support): a claim carrying a measured quantity **and** a locator in
     the same sentence — "Latency fell 12% on the eval set (n = 240, p < 0.01),
     ref: ledger/2026-10-21.jsonl."
2. **Run the gate on all four.** Any of B1-B3 accepted ⇒ the gate is decoration.
   Stop; do not report its verdicts. G1 rejected ⇒ the gate is over-strict and will
   block true claims; fix the vocabulary before use.
3. **Check the same-sentence rule explicitly.** Put G1's support sentence immediately
   *before* B1's claim. The claim must still fail. If the neighbour rescues it, the
   gate is scoring windows, not sentences.
4. **Use the narrow evidence vocabulary below, and only that.** Widen it only with a
   token that cannot be typed by accident.
5. **Triage the gate's output.** A flag is a prompt to rewrite, not a verdict on the
   writer. If the flagged sentence is a *rule* statement (it says "never", "must",
   "always do X"), a missing-evidence flag is a false positive: acknowledge it in the
   report and leave the text alone.
6. **Check the line the gate actually reads.** A line-based linter scores physical
   lines, not sentences: support that wraps onto the next line counts as absent. Either
   keep evidence on the claim's own physical line, or make the gate sentence-aware —
   but know which one you are relying on, because a wrapped paragraph looks like a
   content defect and is a formatting one. When a flag lands on a line that merely
   *names* the label vocabulary (a sentence introducing OBSERVED/UNKNOWN as terms),
   exempt that line in the gate; do not retitle the text to silence it.

If you cannot run the gate (no runtime, no input), the gate is **UNPROVEN** and its
pass is not evidence. Say so; do not soften it.

## Multi-check gates: the mutation sweep

A gate with N independent checks needs N proofs, not one. Four sentences prove a
sentence-level check; they say nothing about the checks that count files, sections,
rows or coverage claims. So for every multi-check gate:

1. **Keep a synthetic fixture that passes every check.** Synthetic and labelled as
   such — it calibrates the checker, it does not describe a real artefact, and it must
   never be shipped as evidence about one.
2. **Mutate the fixture once per check.** One targeted edit that should trip exactly
   that check: rename a required heading, drop a required block, insert a banned
   phrase, add a URL outside its allowed section, remove the coverage claim, shorten a
   table below its threshold, replace a verdict word, zero a gap count.
3. **Assert on the check's own id, not on the exit code.** Removing one section can
   also remove the thing another check counts; that collateral failure is reported,
   not treated as noise. The assertion is "this check appears in the FAIL lines and
   the run exits non-zero".
4. **Abort if the baseline does not pass.** A sweep against an already-red fixture
   proves nothing.
5. **Re-run the harness, not the document, after editing any check.** The sweep is
   the check's regression test; a check added without a mutation is unproven.

A sweep that catches N of N is the only acceptable result; report N and the mutations
that were caught, not a claim that the gate "works".

## The mechanism

A gate's authority is only as good as its demonstrated discrimination. A gate that
passes everything costs more than no gate, because a pass is read as support. So
discrimination is proven **before** use, on inputs whose correct verdict is already
known without the gate — a fixed calibration set of three negatives and one positive.
This is a sensitivity/specificity check run before deployment, not a score.

Two structural rules keep the check from collapsing:

- **Same-sentence binding.** Support must live in the *same sentence* as the claim.
  A window that admits neighbours lets "we measured a 12% lift elsewhere" excuse
  "this always works" — the neighbour lends its evidence to a claim it never tested.
- **Narrow vocabulary.** Evidence tokens must be things that cannot appear by
  accident. Generic topic nouns (`dataset`, `analysis`, `test`, `query`, `study`)
  occur in nearly every sentence, so accepting them neuters the check while looking
  rigorous.

## Narrow evidence vocabulary (the only accepted tokens)

Accept a sentence as evidenced if it contains at least one of:

| token class | pattern | example |
|---|---|---|
| tier marker | `\bT[0-4]\b` or `tier:\s*\w+` | `T2` |
| explicit ref | `ref:` / `ref ` + locator | `ref: ledger/x.jsonl` |
| commit hash | `\b[0-9a-f]{7,40}\b` | `368a9a2` |
| file path | token with a path separator and an extension | `provenance/source-section.md` |
| quantity | number + unit or `%` | `12%`, `3 mm`, `5 s` |
| sample size | `n\s*=\s*\d+` | `n = 240` |
| significance | `p\s*[<>=]\s*0?\.\d+` | `p < 0.01` |

Rejected by design: `dataset`, `analysis`, `test`, `query`, `study`, `data`,
`evidence`, `research`, `measurement` — these are topics, not support.

## Rules

- Write the must-fail sentences before you trust the gate; keep them in the repo as a
  regression set.
- Three negatives minimum, one positive minimum. One negative is a smoke test, not a
  proof of discrimination.
- **Run the gate on empty input as well.** Feed it an empty document and a document
  missing one required section. If either passes, the gate is not discriminating and
  its verdicts are not evidence, whatever the calibration set says.
- Never edit a failing *rule* sentence to satisfy a missing-evidence flag; that
  converts a correct rule into a weaker one.
- A multi-check gate is proven check by check, by mutation (see above); "the gate
  passes" and "the gate can fail" are different claims and both need running.
- Never widen the vocabulary to make a legitimate claim pass. Fix the claim, or
  record it as unsupported.
- A gate that has not been run on the calibration set is UNPROVEN, and an UNPROVEN
  gate's PASS is not reported as support.
- The gate's verdict is about the sentence, not the person. Rewrite prompts, not
  verdicts on writers.

## Failure boundary

- **FAILS WHEN** the gate is probabilistic or an LLM judge: the same four sentences can
  flip across runs, so a single calibration run proves nothing. Run each sentence 5×
  and require unanimity; otherwise downgrade to UNPROVEN.
- **FAILS WHEN** the claim is legitimately qualitative (a design judgement, a norm).
  No token will appear, and the gate will reject true claims — that is a category
  error, not a finding.
- **DEGRADES WHEN** the vocabulary is adapted to a domain where none of the seven
  token classes occur (e.g. legal-citation-only corpora); recall drops and the gate
  starts rejecting good work.
- **INVALID AS** a measure of writing quality, truth, or author competence. It tests
  one thing: whether a sentence carries a locator it can be checked against.
- **INVALID AS** a substitute for reading the evidence. A passing sentence can cite a
  real file that does not support it; the gate cannot see that.

## Composition

- `REQUIRES`: a gate function that maps one sentence to accept/reject.
- `PRODUCES`: a proven/unproven status plus the calibration record.
- `VALIDATED_BY`: `tests/test_gate_proof.py` (run it before use).
- `EXTENDS`: code review, citation linting, release checklists — any of them may
  adopt the four-sentence calibration set.
- `CONFLICTS_WITH`: gates that score whole documents; the same-sentence rule is
  violated by construction there.

Disable by removing the gate from the reporting path: a gate is optional, its
calibration record is not. If the gate is disabled, drop the claim it was supporting.

## Provenance

Mechanism extracted from a 16-line prose artifact held with the delivery package
(sha256 `368a9a2dc83f214414f74abb1483e4aba1ad7c31359d9913f9f79f2d0626a7d3`); the
hash is the anchor, not the file path, which moves. This package is an independent
implementation of the mechanism that prose states, with the vocabulary and the four
calibration sentences made executable. The test run that qualified it is kept beside
the test at `tests/EVAL-LOG.jsonl`; the twelve-part compilation report stays with the
delivery artifact, not here.
