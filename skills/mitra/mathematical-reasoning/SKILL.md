---
name: mathematical-reasoning
description: "Use when proposing a model, rule or causal claim."
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  mitra:
    source: estate-law
    kind: procedure
    risk: R1
  hermes:
    tags: [reasoning, models, validation, causality, consolidation, governance]
    related_skills: [brain-retrieval-tuning, comms-recipes, context-compile]
---

# Mathematical reasoning and knowledge consolidation

## When to Use

- proposing an equation, a model, a heuristic rule or a scoring formula
- making a causal claim ("X caused Y", "because of Z")
- consolidating memories into an abstraction, or compressing a corpus
- turning a repeated reasoning step into code
- answering a question where a confident-sounding sentence could pass for a finding
- the user asks which math or algorithms MITRA could use for its own capability development or evolution

## Escalate to the Mathize agent

This skill is the in-context discipline. For a full formalization or audit (typed model, rivals plus null, grounding
gate G1-G5, attack battery, counterexample search, retrodiction, kill condition, EVSI-ranked next probe), or when
Anirudh says "Formalizing" / "mathize", spawn the Mathize agent instead of doing it inline: delegate_task with the
whole card `Dropbox/MITRA/40 MITRA/40 Agents/mathize/AGENT.md` as context plus every input path and number, and the relevant memory_search hits (the child has no memory tools). Its
independence from the drafting context is the point; do not run it on a claim and then also grade its verdict yourself.
Skip it for trivial arithmetic (answer directly or use math-engine).

If a parallel Mathize fan-out dies before producing findings (for example every child hits a rate limit at the same moment), do not re-launch the same number of children. Either re-dispatch fewer, or run the audit in-session as seeded, deterministic scripts that write `*_results.json` beside the artefact. Then state in the report's first section that the checker is the author, because that independence loss is the main caveat on every verdict.

## Auditing a classifier, scoring engine or rule set

These checks found real defects in a fitted engine that looked validated. Run them before reporting any "it separates A from B" claim:

- **Leakage audit.** Grep the fitting code for any threshold, percentile or band computed on the holdout. Every cut-off is fit on training data only, and the contrast class needs its own held-out split.
- **Contrast-set contamination.** Measure how many contrast items contain verbatim content from the target class, such as identical sentences from forwards or quoting. Quarantine them before computing AUC.
- **Ablation per component.** Report AUC with a bootstrap CI for the full score and with each major component removed, plus each check's pass-rate difference between the classes with a p-value. One strong component often carries the whole separation, while the rest are generic rules both classes pass.
- **An independent discriminator.** Train a model that uses features the engine does not, cross-validated and tested on the holdouts. If it beats the engine, the engine misses signal. If its top features are topic words, the separation is topic, not style.
- **Multiplicity.** When many candidate rules or moves are screened, correct with Benjamini-Hochberg before admitting any. A raw ratio threshold such as "1.5x and at least 3 occurrences" is not a test.
- **Within-group control.** For a trait claimed to belong to one entity, compare it against peers in the same setting (paired by meeting, thread or document). A rate with no peer baseline describes the genre.
- **Stability.** Use many random split-halves, not one fixed split. Claim saturation only from a learning curve: refit on 25/50/75/100% of the data and show the fit stops moving.
- **Coder or reader effect.** When several agents or people coded the evidence in parallel, run Kruskal-Wallis on per-unit rates across coders before treating counts as data. A significant coder effect makes the counts discovery material only, so recompute rates from raw text in code.
- **One split, fixed early.** Choose the deterministic train/holdout split for every class before any feature search. A search run on a different split lets part of the later holdout into the discovery set, and the gain then has to be reported as possibly optimistic.
- **Applying the fixes.** Snapshot the current version, apply every fix, re-run validation, and report old vs new with CIs, including the score with the dominant component ablated. Downgrade refuted or uncorrected claims in place by relabelling them as candidate, ideal or refuted, rather than deleting them.
- **Report shape.** Verdict first. Then a claim ledger (claim, executed test, result, status tag). Then the defects found, what is NOT RUN with the exact command that would run it, and the kill conditions. Name each of your own earlier claims that the audit refutes.

## Surveying methods for MITRA (ask before prescribing)

When asked "how could MITRA use math X" or "what math can drive capability development", the first answer is a
**broad, neutral catalogue**, not one designed system. Anirudh rejects a single-method design with a build roadmap as
"too opinionated" at this stage; he wants the option space first.

- Organise by math family (statistics/inference, prediction/ML, decision theory, optimisation/OR, graphs, causal
  inference, time series/signal, information theory, logic/formal methods, game theory/complex systems).
- Per family: named algorithms, the MITRA question each answers (routing, recall budget, consolidation, drift,
  evaluation, calibration, coordination), one line each. No recommended winner, no phased plan.
- Close with the data dependency stated as fact (e.g. outcome labels are mostly null, so outcome-based families are
  blocked; structure/log-based families are not) and one question on which area to go deeper.
- Only after he picks an area: design, register in `Models/`, and build.

When he hands over source books to learn equations from, read them in full (see skill `pdf`,
`references/large-book-extraction.md`) and produce per-equation entries: equation, symbols with units/domain, what
it computes, assumptions/failure modes, MITRA use or 'none direct', and a numpy implementation note. That shape
feeds `modelctl.py new` directly.

Law: `Dropbox/0. AP Persistent AI Brain/LAW/MATHEMATICAL-REASONING.md`. Registry: `../Models/`.

## The gate, before the prose

```bash
cd "Dropbox/0. AP Persistent AI Brain/Models"
python modelctl.py new MOD-0004 --domain retrieval --title "..."   # every field starts as 'unknown'
python modelctl.py validate --all                                  # exit 1 = not admissible
python modelctl.py status MOD-0004 validated --by <name> --reason "..."
python claims.py <draft.md>                                        # overclaim linter for prose
```

A model that is not in the registry does not exist for decisions. `unknown` is a legal value; a guess is not.

## What the registry refuses

- `validated` or `operational` with no named validation test and no ISO `last_validated`
- `calibrated` without a calibration run named in `confidence_basis`
- `identified_causal` without an identification strategy — causal wording is refused, not softened
- `operational` without a rollback reference and an authorisation status
- a declared variable with no unit (`dimensionless` is allowed, blank is not)
- a `model_id` that does not match the filename

## Eight labels — write one next to every claim

observed · inferred · assumed (provisional) · hypothesis · validated model · operational rule · speculative · unknown.

If evidence is missing, say so and name what would settle it. Never let repetition promote a claim.

## How it moves — the three production phases

After the epistemic steps (observe → abstract → formalize → validate → compress → predict → operationalize →
consolidate → evolve) come three phases where understanding becomes a thing:

**Synthesize** — blend diverse elements into one concept. Gate: every element traceable to a source, the concept
names what it does not cover, competing readings kept until evidence separates them. Failure: a collage presented as
a concept, exceptions dropped because they did not fit the sentence.

**Conceptualize / Actualize** — invent the design (what it is, what it refuses, its interfaces and invariants), then
build it. Gate: design written before the build, artefact **exercised**, and the report says what execution
returned. Failure: a description offered where the artefact was asked for; or building before the concept is fixed
and drifting to nothing.

**Iterate / Evolve** — feed what happened when the thing met reality back into the loop. Gate: what changed, the
before/after measure, what was re-validated, the rollback. Failure: churn without measurement, knowledge
accumulating as text without a model changing.

None of the three may manufacture evidence. Synthesis that invents a source, actualization that reports an
intention as a build, iteration that promotes without a measure, are each a failure of this skill.

## Output contract for a substantial analysis

**A** mathematical discovery (alignment or an explicit statement that none is established) · **B** formal model
(variables with units, assumptions, boundary conditions, parameter status, causal status) · **C** knowledge
consolidation (redundant memories, new relations, contradictions to preserve, provenance) · **D** computational
translation (what can be deterministic, what needs statistics, what needs judgement, and the input schema, tests
and failure conditions for any rule) · **E** predictive intelligence (confidence basis, limits, consequences,
sensitivity for high stakes) · **F** memory and capability update — stating explicitly whether it was persisted.

If a section cannot be completed, say which and what is missing. Never fill F with an intention.

## The four traps this skill exists to stop

1. **Elegance as validation.** An equation that explains nothing, predicts nothing and constrains nothing does not
   enter the operational layer, however neat it is.
2. **Associational language drifting into causal.** A before/after comparison is not an intervention. Say
   `associational` and mean it (see MOD-0002).
3. **Uncalibrated coefficients presented as tuned.** λ and μ in any weighted objective are uncalibrated until a
   calibration run exists; present the frontier or label the objective uncalibrated.
4. **Confidence scores read as probabilities.** Nothing in this estate is calibrated until calibration is run and
   recorded.

When a spec asks for "equations, so it becomes deterministic", do three things:

- Give every formula a unit, starting weights labelled proposed, and a deterministic tie-break (id order). Without a
  tie-break, two runs disagree on the same input.
- Tune thresholds on a calibration set held apart from the evaluation probes. Tuning on the probes makes the
  before/after measure meaningless.
- Name the three repeatability levels separately. Computation (scoring, arithmetic, replay) is required to match 100%.
  Decision consistency across paraphrases and models is measured against a target. Outcome reliability is measured,
  never promised. An LLM's prose is never L1, so arithmetic moves into registered models the agent calls as tools.

## Consolidation, specifically

Compress redundancy, not meaning. A merge is admissible only if recall, reasoning, audit, decision and rollback
information all survive it. Merge records about the same entity, event, mechanism or decision — never merge two
records because they are similar. Keep contradictions and exceptions; they are usually the most informative lines
in the store.

## Prove the gate before you trust it

A validator that passes everything is worse than none, because it lends its authority to the claim. Test a new or
edited gate against **known-bad input first**: three sentences that must fail ("this is validated and optimal for
every corpus") and one that must pass (a claim carrying a measured number and a citation). If the bad ones pass,
the gate is decoration.

Rules that cost a session to learn:

- **Evidence must be in the same sentence as the claim.** Accepting the sentence before or after lets "we measured a
  12% lift elsewhere" excuse "this always works" — the neighbour rescues the claim rather than supporting it.
- **Keep the evidence vocabulary narrow.** Generic topic nouns (`dataset`, `analysis`, `test`, `query`) match in
almost every sentence and silently neuter the check. Accept only things that cannot be written by accident: a tier
  marker, `ref:`, a commit hash, a file path, a number with a unit, `n =`, `p <`.
- **A linter's output is a prompt to rewrite, not a verdict on the writer.** Rules legitimately say "never"; a flag
  on a rule statement is a false positive to acknowledge, not a defect to fix in the text.

## Honest limits of this skill

`claims.py` is a heuristic: it catches stock overclaim vocabulary and misses fresh phrasing. `modelctl.py` checks
structure and honesty fields, not truth. A record that passes both can still be wrong; passing means the claim is
admissible for review, not that it is correct. Independent review is a separate, human step, and a model whose
`reviewed_by` is its own author is marked as such.
