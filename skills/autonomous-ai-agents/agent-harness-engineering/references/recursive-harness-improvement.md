# Recursive harness improvement — the Harness² method, ported

Source: `google-research/harness2`, paper arXiv 2610.14224. Apache-2.0, research
drop, explicitly unsupported. Read it as a reference implementation; pin the commit.

## The method, in two levels

- **Task-level recursion** — Propose → Probe → Compose. A proposer proposes harness
  edits, candidate probes execute them on the same task, and a composer builds the
  refined harness from the *behavioural contrast* between executions. No
  ground-truth verifier at any point; the benchmark judge runs only afterwards.
- **Harnessing-level recursion** — the adopted harness and its evidence-supported
  lesson are written to a persistent improvement harness plus a per-domain library;
  later tasks in that domain read only earlier entries. That library is what makes
  the second task cheaper than the first.

Model weights stay fixed throughout — which is why this fits rule 1 of the skill.

## Why it is worth this estate's attention

Almost all real work here — proposals, decks, curricula, meeting prep, client
notes — has no verifier. Every improvement loop that needs a score therefore has to
invent one, which is self-grading. This is the only published method that improves
the harness from contrast alone, so it is the natural way to make `evolve`'s last
step real (see skill `evolve-loop`: it measures and proposes, it does not edit).

## Port map

Take, in this order (each is small and independently useful):

1. **Surface spec + component tree** (`core/spec.py`, `core/tree.py`) — an
   allowlisted, validated, diffable edit surface over the eight components, with an
   omitted-is-inherited edit contract (a proposal emits only what it changes) and
   per-surface frontmatter/hooks validators. This is the missing piece in this
   estate: without a surface a writer is allowed to edit, any self-edit is ungoverned.
2. **Evidence tree** (`core/context.py`) — the single channel by which evidence may
   reach a proposer: the task as received, full untruncated rollouts, deliverables
   through the judge's own extractor, the harness tree, the library — plus leak
   assertions (`assert_no_leak_paths`, `assert_no_grader_verdicts`). Copy the
   assertions for anything client-walled.
3. **Recursion drivers** (`core/recursion.py`, `core/schedule.py`) — parallel
   (explore wide) and sequential (refine deep) modes, one namespace builder, seeded
   stream order, resume from partial runs.
4. **Blind selection, then judge** (`core/selection.py`, `core/judge.py`) —
   anonymise candidates, order them, pick one, and grade only that one. A judge
   failure is `None`, never zero, and `None` leaves the denominator.
5. **Experience library** (`core/library.py`) — per-domain `INDEX.md`, the full
   adopted tree, `EXPERIENCE.md` (why picked + lesson) per task; retrieval by
   construction, domains isolated from each other.
6. **Budget ledger** (`core/ledger.py`) — the cost envelope per task is `R = 4k`
   rollouts and `P = 3k` improver sessions, base executions included; refuse rather
   than overspend. Record it beside the score.
7. **Trial identity** (`core/runmark.py`) — completion recorded by the code that
   watched the run return (presence of output is not enough), plus a fingerprint of
   the harness that produced it, so a rollout from another configuration is never
   reused.

Skip: the three benchmark adapters (`benchmarks/jobbench.py`, `lab.py`,
`workbuddy.py`, `wb_render.py`), `third_party/` runners, `cli/bridge.py` (a Vertex
Responses shim for the Codex executor), `install.py`, `preflight.py`, `assets/`,
`demo.py`.

## Runtime reality

Upstream runs on Linux, Python 3.12, uv, a Vertex AI project with `gcloud` ADC,
Node 20+, Docker (WorkBuddy) and Pandoc + Poppler (LAB); the only substrates shipped
are OpenCode and Codex. None of that matches this estate's Windows runtime, Python
3.13/3.14 and Hermes harness, so the delivery is a port, not an install. A Hermes
substrate is a `Substrate` implementation plus a `SurfaceSpec` naming this estate's
own component paths, with the proposer on an existing model route — no Vertex, no
Docker, no Node.

## Where adoption differs from upstream

Upstream adopts the composed harness automatically after reflection. This estate
does not: adoption is a proposal with its evidence, and the owner dispositions it
(`evolve-loop`). Keep blind selection and `None`-not-zero exactly as written — they
are the parts that stop the loop flattering itself.

## The blocker that decides whether to start

No graded task set, no provable gain. The port is days of work; a task set with
mechanical checks (verdict-first first line, required sections present, citation
coverage, arithmetic re-run) is what turns "more powerful" into a number. Build the
checks first or the loop has nothing to measure against.

## Appendix H Style Guide: The 5-tier state hierarchy & plumbing realities

The Harness² paper Appendix H (4,776-word Meta-Harness prompt) and empirical trajectories
reveal where actual agent performance is gained and lost:

1. **Hierarchy of State:**
   Always-on prose is the most expensive architectural layer because every token is
   re-read on every turn. Treat context like currency. If always-on text is added,
   an equal amount of stale text must be pruned.
   Route guidance in strict priority order:
   Skill (loaded on-demand) → Script (executable logic) → Subagent (isolated context) →
   Plugin (tool hook) → System Prompt (always-on, last resort only).

2. **Skill Trigger Hygiene:**
   Vague or missing triggers are the #1 cause of agent routing failure. The first 57
   characters must specify the explicit condition ("Use when <trigger>."). Do not use
   passive topic descriptions.

3. **Plumbing over Cognitive Break-throughs:**
   The largest benchmark improvements (+30 to +50 points) were driven by simple operational guards:
   - Tool execution enforcement: forbidding plain-text narration of tool calls.
   - Post-write verification: forcing the model to reopen written files, re-verify
     numbers against source materials, and run syntax gates before completing.
   - Destination precision: specifying exact absolute paths and filenames to eliminate
     placement drift.

4. **SWA Bounded Replay & Injection Defense (DeepInfer Lessons):**
   - Retain a locked spine (prompt brief, hard constraints, core decisions) and replay
     only a bounded sliding window of the last N turns. Purge intermediary chit-chat
     to keep prefill latency flat.
   - Segment untrusted external input (transcripts, scrapes, PDFs) to prevent
     delimiter injection and forged control sequences.

