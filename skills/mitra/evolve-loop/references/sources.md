# Sources absorbed into the evolve loop (2026-10-22)

Clones (read-only, not on PATH, not imported): `C:\MITRA\vendor\repos\<name>`. Scan reports and pytest logs:
`C:\MITRA\vendor\reports\`. Nothing from these repos runs inside MITRA except where a row says "installed".

| Source | What it is | What MITRA took | Status and why |
|---|---|---|---|
| Constitutional AI, Bai et al. 2022 (arXiv 2212.08073) | Self-critique -> revision under a short list of written principles; then AI-labelled preferences (RLAIF) | (1) critique *before* revising (helps weaker models, never hurts); (2) sample a different principle per pass and ensemble over principles (robust labels); (3) soft labels from normalised log-probs beat hard 0/1; (4) clamp chain-of-thought verdicts to 40-60% (CoT judges are over-confident); (5) the first revision removes most problems, later ones are noisy; (6) over-optimising against an AI judge Goodharts (boilerplate, over-harsh); (7) non-evasive: engage and explain, never stonewall | `preference_label`, `preference_ensemble` in math engine v1.3. The RL/finetune half is out of scope (no local models) |
| NousResearch/autoreason | Iterative refinement that knows when to stop: incumbent A vs adversarial revision B vs synthesis AB, fresh blind judges, Borda, "do nothing" first-class, converge after A wins k=2 | Tournament protocol; incumbent wins ties; >=3 judges (7 converges ~3x faster); both B and AB are needed; refinement destroys weak models and inflates length, so compare length-controlled | `borda_aggregate` (engine), `evolve.py tournament`. Paper results are theirs, unverified here |
| Carlo1911/skill-evolution | Reads Hermes sessions, LLM-analyses them against skills, writes YAML proposals, optional auto-apply | Proposal shape (`proposed_changes` old/new value, confidence, cited session ids); fail-closed gate; deterministic + regression + judge evaluators | Cloned, not installed. pytest on venv313: 1145 pass, 14 fail (all Windows: symlinks, POSIX modes, `~`). `fetch_sessions --dry-run` reads a *copy* of state.db fine. `skill_index.py` finds 0 skills on Windows. Its judge needs an API key (MITRA uses OAuth). Auto-apply conflicts with the owner rule; use only as a proposal source into PROPOSALS.md |
| willingning-coder/eagle-eye | Plugin that narrows 100+ skills to top-5 per turn: hard triggers -> FTS5 BM25 -> synonyms -> dense embeddings -> RRF | The design: deterministic first, "no match" is valid, hints not decisions, each layer fails alone | Not installed: install.sh rewrites config.yaml with `yaml.dump` (drops comments), copies into an `agent/` path this fork does not use, pulls sentence-transformers (a local model, against the no-local-models ruling), needs a gateway restart. Candidate proposal: build L1-L3 + RRF on the brain's existing FTS5 |
| CorsenAI/hermes-windows-runtime-skills | Skills for Windows/Git-Bash/WSL path routing and fail-closed Python selection | Both skills | **Installed** to `skills/infrastructure/` (scanner hits were tests/CI only); `windows-python-runtime` carries a MITRA override: python.selected.json and python.blocked.txt win |
| tlehman/litprog-skill | Literate programming: `.lit.md` -> tangle (code) / weave (PDF) | Idea only | Not installed: needs bun and pandoc, neither present |
| NousResearch/neural-steering | Contrastive neuron attribution and activation steering on open-weight LLMs | Nothing | Needs a local 8B model and a 16 GB GPU; against the no-local-models ruling |
| facebook/hermes | The JavaScript engine for React Native | Nothing | Name collision with Hermes Agent; unrelated |
| labmlai/annotated_deep_learning_paper_implementations | Annotated PyTorch implementations of ~60 papers | Lookup reference for equations | Reference only (torch) |
| sinanuozdemir/oreilly-pytorch-dl | Course notebooks | Lookup reference | Reference only |
| GMvandeVen/brain-inspired-replay | Continual learning with generative replay | Principle: replay old material when consolidating so new learning does not overwrite it (matches "accumulate, don't replace") | Reference only |
| Mystic-Slice/...Attention-Guided-Knowledge-Distillation | Teacher->student distillation with attention maps | KD loss = T^2 * KL(softmax(t/T) // softmax(s/T)) | Reference only; no local training |
| baiyfbupt/Deep-Mutual-Learning | Two students learn from each other (CE + KL to peer) | Peer-agreement idea for ensembles of judges | Reference only |

## Judging protocol that follows from CAI + autoreason

1. Generate B (adversarial revision after an explicit critique) and AB (synthesis); keep A unchanged.
2. Ask >= 3 fresh judges with no shared context, each given a *different* written principle, to rank all three.
3. `evolve.py tournament --rankings '[...]' --history '[...]'`; A keeps ties; stop when A wins twice.
4. If judges return probabilities rather than rankings, use `preference_ensemble(probs, clamp=(0.4,0.6))`.
5. Report spread (`sd`) and length; a winner that is only longer is not a win.
6. The tournament improves one artefact. It never changes a skill, rule or memory; that is still a proposal.
