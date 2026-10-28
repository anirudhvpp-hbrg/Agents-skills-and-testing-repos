---
name: agent-harness-engineering
description: "Use when building or improving an agent harness."
version: 1.0.0
author: MITRA
license: MIT
metadata:
  hermes:
    tags: [harness, agents, evaluation, config-as-code, prompt-engineering, omp, hermes]
    related_skills: [hermes-agent, mitra-harness-deployment, evolution-propose, dropbox-maintenance]
---

## When to Use

Use when the ask is to design an agent harness, unify configuration across two or
more runtimes, or make an agent measurably better without changing the model.
Typical triggers: "build a custom harness", "the harness is tuned by hand in three
places", "can we prove the new prompt is better", "same behaviour on Hermes and OMP".

Not for: installing or repairing a runtime (use `mitra-harness-deployment`), or
proposing a change to MITRA's own rules (use `evolution-propose`).

# Agent harness engineering

An agent is a **model plus a harness**. The harness is the eight parts wrapped
around the model: system prompt, guardrails, memory, tool guidance, subagents,
skills, scripts, plugins. Model weights are someone else's release; the harness is
the part this estate owns and can improve.

## The rules that hold for every instance

1. **Freeze the model, vary one component.** A probe that changes both measures
   neither. Refuse the comparison instead of scoring it — a tool that keeps the
   model id in its probe record makes that refusal mechanical.
2. **Guardrails and identity are input, never search space.** A loop that may relax
   a rule to pass a test is optimising the scorer. Law files are read-only
   components: the compiler hashes them, the loop cannot edit them.
3. **One manifest, every runtime.** Hand-tuning one runtime per machine is how two
   devices end up with two harnesses. Declare once, render to each runtime's native
   config, and stop editing the rendered files by hand.
4. **Point at files; never paste their text.** A component copied into the manifest
   becomes a second source of truth and drifts from the file the agent actually
   loads. Hash the file and record the hash.
5. **A result without a digest is an opinion.** Every probe writes the harness
   digest and the model id beside its pass rate, so "better" names a version.
6. **The compiler refuses; it does not warn.** Invariants that matter (model pinned,
   no live database in a synced folder, no literal secret, skills resolve, surfaces
   exist, probe set declared) exit non-zero and name the violated rule.
7. **Never apply a render silently.** Compilers write to a build directory; the
   operator applies two or three keys with the runtime's own setter. A tool that
   rewrites live config mid-day can change how the agent behaves while someone is
   talking to it.
8. **Demo numbers must self-label.** Fixture probe files carry `synthetic: true`
   and every consumer prints that warning on read, so a demo can never be quoted
   later as a measurement.
9. **Cost is half the verdict.** A +5 point win at +400% tokens is a loss on trade;
   record the token delta beside the pass delta, always.
10. **No grader is not an excuse: probe contrastively.** For tasks with no ground
   truth (client work, drafting, meeting prep — most of this estate's real load)
   the legal improvement signal is the behavioural difference between two
   executions of the same task under two harnesses. A self-assigned score is
   grading your own edit; a contrast is evidence. An ungraded run is `None`, never
   zero, and a `None` leaves the denominator.
11. **Select blind, then judge.** Order candidate deliverables under anonymised ids
   before any score exists, and grade only the one that was selected. Fingerprint
   each rollout with the harness digest it ran under: a rollout produced by a
   different configuration is never reused as evidence for this one.
12. **Hierarchy of state: always-on prose is the last resort.** Route guidance to
   Skill first, Script second, Subagent third, Plugin fourth, and always-on system
   text last. Always-on text is paid on every turn; treat context like money —
   adding text to system prompts or persistent memory requires cutting elsewhere.
13. **Skill triggers must be explicit conditions, not titles.** The first 57
   characters of a skill description must name the exact when-to-use condition
   ("Use when <trigger>."). Vague or descriptive titles cause routing failure.
14. **Enforce post-write deliverable verification.** A turn that generates or edits
   a file is incomplete until the file is reopened and verified against source
   numbers and syntax constraints.
15. **Execute tool calls directly; never narrate.** Emitting plain-text descriptions
   of intended tool actions instead of real tool calls stalls pipelines and fails
   benchmarks.

## Procedure

1. **Inventory the harness you already have, per runtime.** For Hermes: `config.yaml`
   keys, `skills/`, `plugins/`, MCP servers, surfaces (cli/gateway/desktop/acp/web).
   For OMP: `OMP_ROOT` tree (law, skills, instincts), `OMP_LOCAL_STATE`, the `cfg://`
   keys, `sync_guard` heartbeats. Write down which parts already agree — usually the
   skills are identical and the prompt, tool guidance and state paths are not.
2. **Classify state by location.** owned (authored, synced, one writer) / leased
   (expiring, local) / cached (rebuildable, local). Live SQLite, WAL/SHM, `.git`,
   `node_modules` and `.venv` are never `owned`. This classification is what makes
   the sync-root invariant checkable rather than aspirational.
3. **Write one manifest.** Schema and a filled example: `templates/harness.yaml`.
   Pin the model, list the eight components with `file:` pointers, declare targets,
   surfaces, state classes and the probe set.
4. **Compile and gate.** Render to each runtime plus a digest; run the invariant
   check and require a full pass. Compile twice and require an identical digest —
   a digest that moves without an edit is a bug in the renderer.
5. **Apply with the runtime's own setter.** `hermes config set KEY VAL`, OMP's
   `write cfg://…`. Never hand-edit `config.yaml`; a stray indent breaks the live
   gateway.
6. **Probe one component.** Same task ids, same budget, same model, one diff. A
   probe whose model id differs from the baseline is refused, not scored.
7. **Compose.** Keep only if Δpass > 0, no guardrail regressed, and cost is inside
   budget; otherwise revert and record the failed edit by name. If pass rose but no
   single component is attributable, re-probe.
8. **Carry the lesson.** Append it to the improvement harness (a plain dated file
   with digest, Δpass, Δtokens, and where it now lives) so the next task starts
   from the last one's evidence. Rejected edits go in the same file — they are what
   stops the same idea returning under a new prompt.

## What good looks like

- A manifest a human can read in two minutes, and a digest a machine can compare.
- A gate that fails loudly on the failure this estate already paid for: a live
  database or a build tree inside a synced folder.
- A probe record another session can audit without trusting the agent that made it.
- Two runtimes that agree because they were rendered from one source, not because
  someone remembered to change both.

## Pitfalls

- **Harness² (Google Cloud AI Research, arXiv 2610.14224) is research code, not a
  product.** It is Apache-2.0, explicitly unsupported, and its executor runs with
  unrestricted network access. Borrow the method — eight components, frozen model,
  propose/probe/compose, carry lessons — and do not run the executor against a
  machine holding client work. It targets Linux, Python 3.12, uv, a Vertex AI
  project and the OpenCode/Codex executors, so on the Windows estate it is a
  reference implementation to read and port module by module, never a dependency
  to install. Which modules to take, which to skip, and the governance difference:
  `references/recursive-harness-improvement.md`.
- **Do not let the author grade the edit.** If the same model proposes the change
  and scores it, the scorer becomes the author. Give every probe task a mechanical
  gate ("first line carries the number and the verdict; no preamble") plus a rubric,
  and re-score blind when the decision is close.
- **A digest proves which harness ran, not that the run was honest.** Log failures
  with the same weight as passes, or the eval log becomes a highlight reel.
- **Five tasks catch a regression; they do not generalise.** A lesson that only
  helps the probe set is reverted at the first real task that contradicts it — and
  the revert is recorded.
- **Declaring a surface the target does not implement.** "desktop" and "acp" exist
  on Hermes and not on OMP; a manifest that claims them for both is lying about
  parity. Check each runtime's own capability list, not the idea of one.
- **Tuning two components at once because they "obviously" belong together.** If a
  prompt change and a tool-description change ship together, neither is reusable on
  the next model. Split the probe.

## Implemented Tooling: `elevation` CLI

The six foundational capabilities from DeepInfer and Harness² (Appendix H) are implemented as a deterministic, zero-dependency CLI at `C:\MITRA\tools\harness_elevation\elevation.py` (shimmed on PATH as `elevation`):
- `elevation bcp <ref_trace.json> <cand_trace.json>` — Contrast candidate edits against baseline telemetry before promotion (CAP-01).
- `elevation governor [memory_path]` — Audit MEMORY.md character budget against 24,000 cap; flag procedural bloat for relocation to skills (CAP-02).
- `elevation verify <file_path> [source_brief]` — Reopen and verify deliverable existence, syntax/AST, approved directory, and numbers reconciliation (CAP-03).
- `elevation shield <file_or_text>` — Neutralize delimiter injection in external web scrapes and transcripts (CAP-04).
- `elevation replay <turns_json>` — Compress trajectory into locked Turn 0 spine + sliding window suffix (CAP-05).
- `elevation speculative <task_id> <prompt>` — Formulate fast draft (Gemini 3.8 Flash) + apex verification (Codex/Claude) contract (CAP-06).
- `elevation selftest` — Run the 6-capability deterministic regression gate.

## Files in this skill

- `references/harness-probe-protocol.md` — the eight components, the invariant table
  with the failure each prevents, the probe record schema, the compose decision
  table, and a minimal gate implementation.
- `references/recursive-harness-improvement.md` — the Harness² port map: the seven
  modules worth taking and what each enforces, the ones to skip, the runtime gap to
  this estate, where adoption differs from upstream, and the one blocker that
  decides whether the build is worth starting.
- `templates/harness.yaml` — a filled manifest to copy and modify.

The working reference implementation on this estate lives at
`C:\Users\aniru\Documents\MitraHermes\harness\` (`harness.yaml`, `compile.py` with
`check|compile|compare`, `build/digest.json`, `IMPROVEMENTS.md`); architecture and
rationale in `Dropbox/MITRA/40 MITRA/50 Capabilities/HARNESS-BUILD-ARCHITECTURE-v1.0.md`.
