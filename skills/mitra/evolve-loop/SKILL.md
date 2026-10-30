---
name: evolve-loop
description: "Use when MITRA should improve itself. Measure and propose."
version: 1.0.0
author: Claude Code
license: MIT
metadata:
  hermes:
    tags: [evolution, self-improvement, evaluation, governance, optimization]
    related_skills: [math-engine, evolution-propose, evaluation-run, mathematical-reasoning]
---

# MITRA evolve loop (governed self-improvement)

## When to Use

- a task outcome is known (accepted, corrected, redone, abandoned) and should count toward a skill, agent or route
- asked whether a skill, agent, prompt or route is getting better or worse
- choosing between two variants on evidence
- tuning a parameter (fusion weight, threshold, budget split) against a measurable objective
- turning any of the above into a change request

Tool: `C:\MITRA\tools\evolve\evolve.py` (stdlib + math engine + Optuna + Hypothesis). Selftest
`selftest_evolve.py`, 25/25 on Python 3.13.14 and 3.14.8 (v1.4, 2026-10-22). Capabilities: `evolve.measure` (hash-chained outcome ledger), `evolve.experiment` (compare two variants, seeded Optuna), `evolve.propose` (append to PROPOSALS.md, never applies), `evolve.guard` (Hypothesis tests). The four registry shells were folded here on 2026-10-28. `evolution.propose` is a different capability and is not this skill.

```bash
PY=C:/MITRA/venv313/Scripts/python.exe; EV=C:/MITRA/tools/evolve/evolve.py
$PY $EV outcome --subject vajra --task client-email --result corrected --label-source owner_explicit --source session:<id> --note "tone too formal"
$PY $EV annotate --seq 1 --note "owner restated label" --label-source owner_explicit --result redone   # append-only correction
$PY $EV verify                       # hash chain intact? (edited or torn rows are reported)
$PY $EV report                       # rate, Wilson 95% CI, EWMA trend, CUSUM alarms per subject
$PY $EV compare --a vajra --b plain-draft --task client-email
$PY $EV tune --objective obj.py --space space.json --trials 60 --seed 0
$PY $EV propose --kind tune --proposal "..." --evidence "..." --dry-run   # drop --dry-run to queue it
$PY $EV guard                        # Hypothesis property tests of the math engine
$PY $EV tournament --rankings '[["AB","A","B"],["A","AB","B"],["AB","B","A"]]' --history '[]'
```

`tournament` is the autoreason stop rule (A vs B vs AB, blind Borda, incumbent keeps ties, converge after A wins
twice CLEANLY: a win decided by the tie-break, or by margin < 1, keeps A but breaks the streak; this conservative
bias is deliberate). How to run the judges, and what was taken from Constitutional AI, autoreason, skill-evolution, eagle-eye and
the other reviewed repos: `references/sources.md`.

## The loop, and who owns each step

1. **Measure** (MITRA, any time): one `outcome` per finished task. Ledger `C:\MITRA\evolve\ledger\outcomes.jsonl`,
   append-only, sha256-chained, fsync'd. `--label-source` is required: `owner_explicit` only when Anirudh named
   the label; `owner_reaction_inferred` when you read it off his reaction; `downstream_consequence` when a later
   event decided it. If his reaction names no label, ask once in one line instead of inferring. A wrong label is
   fixed by an `annotate` row, never by editing or deleting the line (the chain would break). When he delegates
   the label choice ("take your call"), keep it `owner_reaction_inferred` and say so: a delegated choice is not
   an owner-stated label, and raising it to `owner_explicit` repeats the self-grading breach. Don't log an
   outcome for work he has not reacted to yet; say it is pending. Never label your own work as accepted without
   a signal from Anirudh. A go-ahead to run a step ("yes", "go") is approval of the action, not a verdict on
   the result: when that is all you have, say in `--note` that the label is the go-ahead and not a judgement
   on the numbers, or leave the outcome pending until he reacts to the output.
2. **Compare** (MITRA): `compare` refuses a verdict below 10 outcomes per side, and needs all three: Fisher's
   exact p < 0.05, Bayesian P(winner better) >= 0.95 (exact Beta closed form), and a rate gap >= 0.10. (v1.3 used
   z-test + permutation, which test the same null on the same data; replaced after review point B1.) 7/10 vs 3/10
   gives no verdict (Fisher p = 0.179). The verdict is associational, never causal.
3. **Tune** (MITRA, offline): objective module defines `items()` and a deterministic `evaluate(params, ids)`.
   Search runs on the train split, scoring once on a hash-stable validate split; it is `proposable` only with a
   baseline and a validate gain >= 0.02. Neither split is the held-out probe set.
4. **Propose** (MITRA): `propose` appends one `open` row to
   `Brain Spec\PROPOSALS.md` (that file allows MITRA to append; only Anirudh dispositions) plus a JSON copy in
   `C:\MITRA\evolve\proposals\`. Put the numbers in `--evidence`: n, rates, CI, p-values, gain, seed.
5. **Promote** (Anirudh only): he accepts or rejects in PROPOSALS.md; the change is then made by hand in a
   session, with a before/after measure and a rollback.

## What this loop does not do

- **It never edits the harness.** Verified against `evolve.py`'s own surface
  (`outcome`, `annotate`, `verify`, `report`, `compare`, `tune`, `propose`,
  `tournament`, `guard`): there is no editable harness surface, no proposer, no
  probe/compose step, no per-domain library of adopted variants and no per-task
  compute ledger. Never describe this loop as improving skills, prompts or plugins
  by itself — it measures, tests and queues proposals; the edit is made by hand in a
  session, with a before/after measure and a rollback.
- **Making that last step real is a different skill.** The method, the module-level
  port map and the governance difference live in `agent-harness-engineering`,
  `references/recursive-harness-improvement.md`. Boundary: this skill owns
  measurement and proposals, that one owns harness edits admitted on evidence.

## Rules

- **`outcome` takes the label in `--result`, and there is no `--label` flag.** `--label-source` is not the
  label — it names WHO applied it (`owner_explicit` / `owner_reaction_inferred` / `downstream_consequence`).
  Passing a label to `--label-source` fails argparse with "invalid choice", which reads like a wrong flag
  rather than a swapped one.
- **Nothing in this loop applies a change.** No config, skill, memory, routing or prompt edit happens from
  `evolve.py`. That is the owner rule against unattended rule-writing, not a missing feature.
- **Never read or write the held-out probes** (`PROBES-MANIFEST.json`: written by Anirudh, opened only during a
  probe run). Tuning against P01-P22 measures regressions, not improvement; say so in the evidence.
- **No outcomes, no verdict.** Router telemetry in `core/decisions.db` mostly has a null outcome. Report
  "insufficient data" with the count instead of inferring quality from scores.
- **Run `guard` after any math-engine edit**, and the engine selftest; quote both counts in the proposal.
- **Seed everything and record it.** A tune result without its seed and `fingerprint()` is not reproducible and
  must not be proposed.
