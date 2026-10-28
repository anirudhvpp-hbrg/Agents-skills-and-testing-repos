---
name: math-engine
description: "Use when MITRA needs a computed number. Run mathengine."
version: 1.2.0
author: Claude Code
license: MIT
metadata:
  hermes:
    tags: [math, statistics, calibration, retrieval, decision, drift, symbolic, vectors]
    related_skills: [mathematical-reasoning, brain-retrieval-tuning, evaluation-run, evolution-propose]
---

# MITRA math engine

## When to Use

- estimating a rate, testing a before/after change, calibrating confidence
- ranking, fusing or deduplicating recall; filling a character budget
- choosing a model or variant, detecting drift, graph centrality
- checking a Models-registry formula's units or algebra
- any answer whose number would otherwise be computed in prose

Engine: `C:\MITRA\tools\mathengine\mathengine.py` (v1.4.0, 62 functions, selftest 89/89, numpy + SciPy + SymPy + HiGHS + CVXPY/Clarabel
+ Z3). Known-answer selftest: `selftest.py`, 84 core checks (21 pinned to numbers printed in the two books, 9 to
solver closed forms or brute force) plus 25 package checks. Registered capabilities: `math.estimate`, `math.test`,
`math.calibrate`, `math.information`, `math.rank`, `math.decide`, `math.drift`, `math.graph`, `math.optimize`,
`math.symbolic`, `math.vectors`, `math.logic`, `math.solve` (registry: `Dropbox\MITRA Memory\system\capabilities\registry.json`).
`math.logic` is `z3_consistent`. `math.solve` is `milp_select` and `convex_allocate`.

Folded 2026-10-28 from the 13 registry shells. Call the engine. Do not look for a separate card.

| Was | Call |
|---|---|
| math.calibrate | Brier, ECE, Platt, isotonic |
| math.decide | UCB1, Thompson sampling, successive halving |
| math.drift | EWMA, CUSUM, rolling z-score |
| math.estimate | Beta posterior, Wilson interval, bootstrap CI |
| math.graph | PageRank |
| math.information | entropy, KL, Jensen-Shannon, mutual information, PSI |
| math.logic | `z3_consistent` |
| math.optimize | SciPy minimize, grid search |
| math.rank | softmax, RRF, MMR, NMS, knapsack |
| math.solve | `milp_select`, `convex_allocate` |
| math.symbolic | symbolic equality, derivatives, units |
| math.test | permutation test, two-proportion z-test |
| math.vectors | float32 cosine top-k |

```bash
PY=C:/MITRA/venv313/Scripts/python.exe      # or C:/MITRA/venv314/Scripts/python.exe; both carry the packages
E=C:/MITRA/tools/mathengine/mathengine.py
$PY $E list                                   # every callable function, one line each
$PY $E call wilson_interval '{"k": 8, "n": 10}'
$PY $E call two_proportion_test '{"k1": 50, "n1": 100, "k2": 70, "n2": 100}'
$PY $E selftest                               # run before trusting a changed engine
$PY $E fingerprint                            # versions + thread pins for the provenance line
```

`minimize`, `grid_search`, `successive_halving` and `VectorStore` take callables or arrays: import the module
(`sys.path.insert(0, r"C:\MITRA\tools\mathengine"); import mathengine as me`) instead of using `call`.

## Which function answers which MITRA question

| Question | Function | Note |
|---|---|---|
| How good is this skill/agent/route, given few outcomes? | `beta_posterior`, `wilson_interval` | Report the interval, never the point alone |
| Did the change help, or is it noise? | `permutation_test`, `two_proportion_test` | Associational only; not a causal claim |
| Does "confidence 0.8" mean 80% right? | `expected_calibration_error`, `brier_score` | Needs labelled outcomes |
| Turn raw scores into probabilities | `platt_fit` (little data), `isotonic_fit` (more data) | Fit on a calibration set, never on the eval probes |
| Fuse BM25 and vector rankings | `reciprocal_rank_fusion`, or `normalize` then weights | RRF needs no cross-retriever calibration |
| Drop near-duplicate recall hits | `nms_dedup`, `mmr_select` | Similarity from cosine or `jaccard` |
| Fill the 24,000-char recall budget best | `knapsack_select` (granularity 10-50 chars) | Never exceeds the budget; costs round up |
| Which model/variant to try next | `ucb1`, `thompson_choice` | Proposals only; promotion needs Anirudh |
| Kill weak prompt/skill variants cheaply | `successive_halving` | Evaluate must be deterministic |
| Cost vs quality trade-off | `pareto_front` | Present the front, not one pick |
| Has a distribution shifted since baseline? | `population_stability_index`, `js_divergence` | PSI thresholds are rules of thumb |
| When did quality or errors change? | `cusum`, `rolling_zscore_anomalies`, `ewma` | Tune k and h on history |
| Which memories/entities does everything hang on? | `pagerank` | Node order = first appearance |
| Is this registry formula dimensionally sound? | `check_units`, `symbolic_equal`, `derivative` | The Models-registry unit gate |
| Fast exact vector search, reproducible | `VectorStore` (numpy memmap, sha256) | Files on local disk, never inside Dropbox |
| How many outcomes before a rate is trustworthy? | `hoeffding_sample_size`, `hoeffding_tolerance` | No normality assumption; t=0.01 at 95% needs 14,979 |
| Interval for a mean; compare two means | `t_interval`, `welch_t_test`, `mann_whitney` | Mann-Whitney when skewed; book prints the wrong U constant |
| Quality with uncertainty from a handful of similar cases | `gp_posterior`, `gp_condition`, `nadaraya_watson` | Read `sd` / `ess`: one similar case is not a pattern |
| Did the input mix drift, without labels? | `classifier_drift` (AUC), `label_shift_estimate` | Covariate vs label shift need different fixes |
| Is this session an outlier across correlated stats? | `mahalanobis` | Inverse covariance; pinv when singular |
| Router value update; probe budget schedule | `q_learning_update` (gamma=0 for one hop), `sh_rungs` | 22 probes, eta=2 -> rungs 2,4,8,16,22 |
| How surprised is a model by real sessions; head-heaviness | `perplexity`, `zipf_fit` | |
| Near-duplicates among ~70k short memories | `minhash_signature`, `minhash_jaccard` | Avoids 2.4e9 pair comparisons; not from the books |
| Best recall set under a char budget with per-source caps | `milp_select` (HiGHS) | Exact; use over `knapsack_select` when side constraints matter |
| Split a budget across sources with diminishing returns | `convex_allocate` (Clarabel) | Water-filling optimum |
| Do these rules/thresholds contradict each other? | `z3_consistent` | Returns the conflicting rules (unsat core) |
| How far did a distribution move, in its own units | `wasserstein_1d` | Finite where KL is infinite |
| Integrity of a ledger, vector file or snapshot | `blake3_digest` | |
| Combine judges' rankings of A / B / AB | `borda_aggregate` | Incumbent keeps ties (autoreason) |
| Judge log-probs -> calibrated preference; average over principles | `preference_label`, `preference_ensemble` | Clamp CoT verdicts to (0.4, 0.6) (Constitutional AI) |
| Is A's success rate better than B's at small n? | `fisher_exact` + `prob_a_beats_b` | Pair a frequentist and a Bayesian check; do not pair z-test with permutation (same null, same data). Exact closed form, no sampling |

Governed self-improvement (outcome ledger, compare, Optuna tune, proposals, Hypothesis guard) is the
`evolve-loop` skill, built on these functions.

## The book catalogue (references/books/)

792 equation entries from both books, read in full by ten parallel readers on 2026-10-22:
Kneusel, *Math for Deep Learning* (K1-K2, 179 entries) and Zhang et al., *Dive into Deep Learning* (file
`Advanced Math.pdf`, D1-D8, 613 entries). Each entry: equation, symbols, what it computes, failure modes, a proposed
MITRA use, a numpy one-liner. Start at `references/books/INDEX.md` (one line per entry); `ERRATA.md` lists 36
places where a book's printed formula or example looks wrong (e.g. Q-learning sign, RBF divides by l not l^2, Adam
timestep starting at 0, Mann-Whitney n(n-1)/2). pdftotext lost Greek symbols, so rebuilt equations are tagged
[R]/[RECON]/[AMBIG]/[MISSING] in each entry: check the tag before relying on a formula, and prefer the engine
function where one exists, because the engine version is the tested one. The MITRA-use lines are proposals, not
measured results.

## Rules

- **Numbers come from the engine, not from the model.** An LLM's arithmetic is never L1-repeatable; call the
  function and quote its output plus `fingerprint()` when the result enters a decision or the Models registry.
- **Determinism is part of the contract.** BLAS threads are pinned to 1 at import, every random draw takes a seed,
  every ranking breaks ties by input order. Do not import numpy before mathengine in the same process, or the pin
  comes too late.
- **SymPy swallows ordinary names.** `lex`, `S`, `E`, `I`, `N`, `Q`, `beta`, `gamma` parse as SymPy objects
  (LexOrder, the Singleton registry, Euler's e, the imaginary unit). The engine's `_parse` forces every identifier
  to a plain Symbol; never call `sympy.sympify` directly on a registry formula.
- **First import after an install is slow.** The first selftest on 3.14.8 took over 170 s (bytecode compile and
  Defender scanning of jax and tensornetwork); the warm run takes about 5 s. Run cold first imports in the background.
- **Fix the book, not the engine.** Where the catalogue and the engine disagree, the engine follows the standard
  form and its docstring names the book's slip (Q-learning sign, RBF length scale, Mann-Whitney constant).
- **Labels before statistics.** Most estimation, calibration and testing functions need outcome labels. Router telemetry
  in `core/decisions.db` mostly has a null `outcome`, so collect outcomes first; say so instead of computing on nothing.
- **Registry backups need unique names.** `register_capabilities.py` once overwrote its own pre-change backup when
  re-run within the same second; it now stamps microseconds, refuses to overwrite, and skips the backup when nothing
  is added.

## Environment (2026-10-22)

- `C:\MITRA\venv313` — Store Python 3.13.14, editable `mitra-hermes` 5.0.0 plus the live env's 41 extra runtime
  packages, console guard `.pth`; `uv pip check` clean. `mitra.exe` probes (scratch home): `skin list` OK, `memory`
  shows `mitrasql` active. Not the live gateway's interpreter: that still runs on the managed 3.14.7 env.
- `C:\MITRA\venv314` (the recorded child interpreter) carries the same math packages.
- Packages: numpy 2.5.4, scipy 1.18.1, sympy 1.14.0, symengine 0.14.1, polars 2.0.0, duckdb 2.0.0, jax/jaxlib
  0.12.0.1 (CPU), tensornetwork 0.4.6, maturin 1.15.0; wave 2 (2026-10-22): clarabel, cvxpy, highspy, osqp,
  z3-solver, egglog, hypothesis, optuna, cma, nevergrad, numpyro, optax, equinox, diffrax, rustworkx, networkx,
  igraph, safetensors, pyarrow (incl. Flight), ml_dtypes (bf16/f16), blake3, usearch, sqlite-vec, tantivy, ortools,
  python-sat, clingo, daft, wasmtime, pgmpy.
- **Smart App Control blocks some of them, and the verdict can change between runs** (reputation-based):
  POT's `emd_wrap` was blocked on both venvs, so POT was uninstalled (use `wasserstein_1d`). On venv314,
  ortools, scikit-learn's `_datasets_pair` (pulled in by nevergrad) and `scipy.signal._spline` were blocked;
  egglog was blocked on one 3.14 run and passed the next. venv313 passed all 25 package checks. **Use venv313
  for solver and package work**, run the selftest after any install, and read CodeIntegrity events 3033/3077 for
  the blocked file names. Never change Smart App Control.
- Not installed: SageMath (no native Windows build); Julia/SciML (no Julia; diffrax covers ODEs in JAX); Ray
  (Windows support limited); the Rust crates faer, ndarray, dfdx, argmin, nalgebra, Candle, Burn, egg, half,
  libloading, Clarabel.rs and the verifiers Kani, Creusot, Crucible (no Rust toolchain; Crucible also needs
  Haskell). Python bindings stand in where they exist: clarabel, egglog, ml_dtypes, safetensors, pyarrow.flight.

Docs: `C:\Users\aniru\Documents\Claude Code\Ops Notes\Skills\math-engine\MATHENGINE.md`.
