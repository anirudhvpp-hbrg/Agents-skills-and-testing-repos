---
name: eichan
description: "Use when writing self-sustaining notes or monographs under the depth contract."
version: 3.2.0
author: Eiichiro Maruo (Baby Steps), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Note-Taking, Diagnostics, Mathize, Zotero-Better-Notes, Self-Sustaining-Knowledge, Causal-Modeling, Wiki-Architecture, Image-Doctrine, Forensic-Audit, Note-Authoring, Pointer-Deconstruction, Source-Explanation]
    related_skills: [mathematical-reasoning, math-engine, knowledge-wiki, document-to-action-items, comms-recipes, prove-gate-first]
---

# Ei-chan (Eiichiro Maruo) — Adaptive Empirical Diagnostic Engine

> *"A note that merely records the past is dead weight. A note that diagnoses the exact cause of variance gives you complete command over the immediate future. A note that formalizes invariants, adheres to image doctrines, and connects nodes sustains knowledge across years without decaying."*  
> — Ei-chan Philosophy

## When to Use
- User asks for `/eichan`, "take notes like Ei-chan", or demands empirical, diagnostic, deeply structured note-taking on a meeting transcript, codebase, document, design review, outage post-mortem, or commercial negotiation.
- Any context requiring **self-sustaining, deep, networked notes or wiki monographs** that trace root-cause causality, formalize mathematical models (Mathize), map node connectivity (Better Notes), enforce the Image Doctrine, and terminate in deterministic `IF-THEN` operational playbooks.
- Research synthesis, technical wiki creation, or literature deconstruction where theorems, proofs, equations, benchmarks, and data structures must be inlined with zero skipped references.
- Absorbed skills: the former `self-sustaining-notes` and `self-sustaining-forensic-notes` skills were merged here on 2026-10-23. "write self-sustaining notes", "take diagnostic notes", "create a wiki monograph", "mathize this context", "audit this note", "write a detailed note", "audit these artifacts" all route to this skill. This is the estate's single note-taking approach — do not split note standards across skills again.
- **Pointer deconstruction**: "what does this document stand for", "explain this repo / video / transcript / dataset", "deconstruct this file", "make this source self-explanatory", "write a note on this pointer" — any request to turn a source of any format into a first-reader-ready explanation. Procedure and rules in §12.
- Multi-modal ingestion where no context may be lost: transcripts, video, JSON traces, repositories, multi-document sets.
- Forensic engineering dossiers: multi-repo architectures, runtime and package differentials, execution ledgers, evaluation and red-team benchmarks.
- Notes criticised as "just pointers and tables", or lacking the full operational picture.
- Do NOT use for lightweight executive meeting summaries (use `meeting-action-items` or `comms-recipes` instead).
- Do NOT file an Eichan note when the ask is a sample to judge overlap with another knowledge spec, or a status reconstruction from first requirement to the current artifact. Those are comparison samples (section 1.2). The depth floor hides the question.

## Linked References
- `references/mathize-formalization-protocol.md` — Mathematical formalization, typed variable schemas, 8-class epistemic status lattice, structural causal DAGs, sensitivity matrices, and falsification kill conditions.
- `references/better-notes-knowledge-architecture.md` — Networked node connectivity, atomic Quick Note extraction, bidirectional semantic relations, transclusion embedding, and master workspace synthesis (adapted from Zotero Better Notes).
- `references/image-and-visual-inclusion-doctrine.md` — Photographic and diagrammatic standards: when images are strictly required vs forbidden (anti-screenshot rule), vector-first format hierarchy, and mandatory triple annotations (caption, coordinates, CLI text fallback).
- `references/granular-performance-and-adversarial-failure-modes.md` — Granular adversarial analysis: avoiding the pseudo-precision trap, transclusion cycle deadlocks ($D \le 2$), lost-in-the-middle token bloat, and information density optimization ($I_{density} \ge 0.70$).
- `references/self-sustaining-wiki-architecture.md` — Karpathy LLM-wiki grade compounding knowledge networks: entity pages, concept invariants, diagnostic blueprints, and universal wiki monograph templates.
- `references/utility-and-compounding-mechanics.md` — Deep analysis of *how and why this is useful*: eliminating context collapse, overcoming the lazy reference trap, enabling multi-agent continuity, and driving long-term cognitive compounding.
- `references/domain-archetypes.md` — Concrete structural decompositions with governing equations and node schemas for Enterprise Solutioning, Infrastructure Incidents, Negotiations, Reverse-Engineering, and Research Synthesis.
- `references/executive-writing-standards.md` — Human-grade executive writing rules, zero-assumption grounding, the anti-pointer doctrine, and vocabulary watchlists (Harvard / McKinsey / BCG style).
- `scripts/audit_note_invariants.py` — Six-gate static auditor for finished notes (epistemic tags, anti-manufacturing grounding, units and equations, relational links, inlined evidence, IF-THEN playbook). Run it before delivering (§11). Add `--pointer` for the seven extra pointer gates (§12).
- `scripts/quality_score.py` — the four quality scores (§8.4) and, with `--math`, whether formalisation is present and whether the subject earns it.
- `scripts/style_check.py` — the style contract (§8.3): sentence length, long-sentence share, passive share, filler vocabulary, paragraph length, heading quality, ten-second test. Exits non-zero when a note is unreadable.
- `scripts/depth_check.py` — Measures the depth contract (§8.2): size, defined terms, labelled claims, unknowns, conditionals, worked example, failure-mode table, prose density. Exits non-zero when a note is a template rather than a note.
- `scripts/rewrite_check.py` — The fidelity gate for rewrites: fails a lost number, an introduced number, a leftover block quote, an identity leak, or thinning below 60% of the original, and reports the audit alongside. Run it on every rewritten note (§15).
- `references/rewriting-legacy-notes.md` — The rewrite procedure: the target spine, the fidelity classifier's allowances, identity handling during a rewrite, the scratch-then-copy workaround for the write guard, the delegation pattern and the failure table (§15).
- `references/heuristics.md` — the rules learned by being corrected: depth versus structure, when a failing gate is the checker's fault, identity and token binding, verified moves, ledger generation, and the calibration record for this skill's gates.
- `references/reading-artefact-folders.md` — getting text out of a mixed folder before writing: the census that decides the note's shape, which interpreter can open a workbook, the docx/deck XML path, `pdftotext` path and encoding traps, page-weight arithmetic, identifying an encrypted document without guessing a password, the name-grep that proves a personal-data exclusion, and the second and third passes that make the numbers trustworthy: formulas against values, formats and the declared-versus-used range, slide text-signature dedupe, byte-level probing of image-only PDFs, and embedded-media duration against payload; plus what to do when a synced file lists but will not open (find a same-named copy, prove identity by exact byte size, hash the copy actually read) and why a workbook's own printed total is a claim that must be re-derived, with the shortfall located as a row value. Plus, for a folder of dated notes or a personal archive, the register-mix and duplication measurements that decide what the folder can be read for, and the deletion surfaces — the note tool's own trash folder and the operating system's recycle bin — that decide whether a thin corpus is thin at all. Plus, in §14, the two row numbers every workbook reports — content rows against declared extent, the ratio between them, and why only the first may be quoted — the page count that must be proved two ways against the page tree, and the rule that a folder can empty between the read and the write.
- `references/auditing-saved-metrics-reports.md` — deciding which numbers in a saved benchmark, evaluation or lab report can support a claim: inferring the schema, proving two runs share a population, unit-sanity checks that expose a misaligned reference, recomputing every headline, decomposing the residual into exact/cosmetic/substantive/degenerate, and measuring the question the archive needs beside the one the harness reports.
- `references/share-ready-notes.md` — The share-ready standard: what never enters a note, the four standing codes (P/S/U/I), the provenance formula, the private source register, and the two gates that prove a note needs no sanitising pass (§13).
- `scripts/kb_index.py` — Builds `index/INDEX.csv` and `index/INDEX.md` for the knowledge base: every note, date, size, sealed reference count, standing letters, and whether it has a register. Run after adding notes.
- `scripts/update_ledger.py` — Rebuilds `Final Notes/LEDGER.csv` from the notes plus `index/ledger_meta.json`; `--check` exits non-zero while any note has no written purpose or tags, so a note cannot be filed undescribed.
- `references/note-library-layout.md` — The library on disk: the six subject shelves and where a new note goes, the ledger schema and its regeneration, the one permitted non-Markdown file, and how a shelf is added without renumbering the rest.
- `scripts/new_note.py` — The scaffolder: writes the compliant spine for a pointer, diagnostic, forensic or memo note into the notes root, initialises its register, and lists the gates still failing.
- `scripts/observe.py` — The observation log: append what was noticed while working (pattern, failure, preference, gate, cost), list it, summarise it, render `logs/OBSERVATIONS.md`.
- `scripts/skill_review.py` — The refinement loop: reads the observation log and the notes as they actually are, writes `index/REFINEMENTS.md` with ranked proposals (trigger, change, expected effect, measure, effort). Applies nothing.
- `scripts/md_only.py` — Keeps the notes root Markdown-only except `LEDGER.csv`: moves stray text into `Support Folders/sources/converted/`, documents into it as Markdown, and every other artefact into `Support Folders/sources/originals/`, recording size and sha256 in `Support Folders/sources/MANIFEST.csv`. Nothing is deleted; run it with `--dry-run` first.
- `scripts/source_register.py` — The private register: init, add, list, resolve, ref and scan. Holds every source identity, resolves it on request, and leak-checks a note before it is sent.
- `scripts/source_manifest.py` — The archive layer under a note: `build` enumerates every source file, hashes it and mirrors extractable text into `Support Folders/sources/<note_id>/`; `check` re-hashes and reports drift; `table` prints the note-ready manifest. Run it while the source tree still exists (§13).
- `references/regeneration-grade-archive.md` — The three layers (note, manifest, mirror), the five-dimension audit that measured this corpus at about 42%, the four gates including the rebuild drill, mirror cost and format traps, and the finding that a mirror pass refutes a note's own negative claim.
- **Share-ready output**: "so I can send this", "I don't want to sanitise it", "write it so I can forward it", "where did this come from" — every note is share-ready by default; source identity stays in the private register (§13).
- `references/pointer-deconstruction-standard.md` — The full standard for explaining what any pointer stands for: the four labels, the eight hard rules, the concept ledger, the coverage map, the twelve-section spine, and per-format playbooks for documents, audio, video, repositories, datasets, webpages, decks and image sets (§12).
- `scripts/pointer_inventory.py` — First pass over any pointer: class, size, hashes, readable text, structure signals, secrets-shaped filenames, tests, entry points; optionally writes the twelve-section skeleton.
- `references/pointer-deconstruction-worked-example.md` — A complete note produced under the standard, from a real twelve-line configuration pointer, passing all thirteen gates. Read it to see the shape before writing your own.

---

## 1. Core Operating Axioms (The Six Non-Negotiable Invariants)

Whatever the domain, six invariants are absolute:

1. **Active Diagnosis over Passive Logging:** We do not record *what happened* in chronological sequence. We isolate *why the system reached that state*, where variance was introduced, and which leverage points alter the trajectory.
2. **Zero Primary Assumptions (Self-Explanatory Context):** Notes must be written so that any reader—whether yourself three years from now, a new team member, or an autonomous agent in a fresh session—understands the full context, background, and connectivity between nodes without needing unstated premises or oral history. **Explain first principles and operational context thoroughly without dumbing down the technical substance.**
3. **Complete Forensic Depth & The Anti-Pointer Doctrine:** **Never skip over a reference or point to an external source that the reader will skip.** Pointers route, but only content knows. If an equation, algorithm, API payload, architecture invariant, or contract term is relevant to the diagnosis, inline and deconstruct it directly in the note.
   - **The Anti-Pointer Table Trap:** Tables, indices, and move registries alone do NOT constitute a self-sustaining note. A table of file paths, hashes, or package versions is merely an inventory spine; the substance must be an inlined forensic narrative explaining the historical context, operational causality, underlying document substance, and full technical architecture. A note that leaves the reader to look up files to understand the full picture fails the self-sustaining invariant.
   - **Comprehensive Depth Floor:** Substantive monographs, audit reports, and technical dossiers must never be compressed into thin ~10 KB summaries. They must be exhaustively developed (typically 20 KB to 60 KB+) to provide complete, end-to-end understanding across years of knowledge compounding.
4. **Mathematical Formalization (Mathize Grounding):** Eliminate semantic ambiguity by formalizing key dynamics into typed variables, explicit physical/business units, structural equations, sensitivity derivatives, and falsifiable kill conditions. Every material claim must carry one of the 8 epistemic status tags (`[observed]`, `[inferred]`, `[assumed]`, `[hypothesis]`, `[validated model]`, `[operational rule]`, `[speculative]`, `[unknown]`).
5. **Networked Node Connectivity (Better Notes Architecture):** Treat knowledge as an interconnected graph rather than a monolithic silo. Extract atomic findings into discrete Quick Note cards with exact locators, establish bidirectional semantic relations (`depends_on`, `child_of`, `contradicts`, `refines`, `precedes`, `implements`), transclude critical models inline, and structure complex inquiries into master synthesis workspaces.
6. **Deterministic Actionability:** Every note must converge on unambiguous, testable next moves: explicit conditional logic (`IF-THEN`) and focused micro-adjustments ("Baby Steps") that isolate one variable at a time until variance hits zero.

---

## 1.1 Two Kinds of Note, and Why the Difference Matters

A note is either a **knowledge archival note** or a **session record**, and they are written differently. Confusing them is the most common way a knowledge base fills with material nobody can reuse.

| | Knowledge archival note (the default) | Session record (only when asked) |
|---|---|---|
| Subject | The domain: how negotiation works, how a browser restores a session, what a benchmark measures | This meeting, this call, this recording |
| Grammar | The domain is the subject: "needing the deal is the most damaging position" | The session is the subject: "the client said the date moves" |
| Source | Provenance: one line at the top, the sealed reference, the appendix | The material itself: who, when, what was said |
| Test | A reader who never saw the source can act on it | A reader can reconstruct what happened |
| Retrieval | Found by subject, so it answers questions about the subject | Found by date and participant |

The failure mode to avoid: a note whose every sentence is attributed. "The lecture argues that X", "the audit reports Y", "the text says Z" reads as a book report. It cannot answer a question about X, Y or Z without the reader reconstructing what the source meant. Write the claim, then let the source sit in provenance.

The same rule applies when the source is a recording, a survey, a transcript, a report or an inventory. The subject is what the note knows, not where it learned it.

`scripts/quality_score.py` counts source-as-subject sentences in the body and fails a note above 3% of sentences. A note may carry one short section on what the source got wrong, because that is knowledge about the field; it may not be organised around the source's rhetoric.

## 1.2 Comparison samples are not notes

A sample written so the reader can judge whether this skill already covers another knowledge spec, or a reconstruction from the first stated requirement to the current artifact, is a third kind of writing. It is not a knowledge note and not a session record.

Write it in the artifacts folder. Label it internal and not an Eichan note. Do not scaffold it, do not seal it, and do not chase the depth floor. A monograph on the contradiction hides the status question the reader asked.

A comparison sample answers three questions and stops: what was asked, what the current artifact says, what is approved. Name what was not opened. Leave an authority conflict unresolved. A newer file does not win over an earlier record that says the figure is unconfirmed.

That stop does not survive an upgrade. When the reader asks for the engagement start to end, a detailed page, or says the result is shallow, section 1.2 no longer caps the work. A status memo that names versions, hours and open approvals, and omits the operating content, is the shallow failure even above the byte floor. The page must contain the work itself: each track's modules and session lengths, hour totals re-added from the module rows, and a requirement coverage against the first ask classed present, narrowed, or absent. A design's own change table compares the file to its previous draft, not to the original ask. State that the coverage count is this reading's classification, not a signed list.

Re-add every printed total from the rows before quoting a level card. The card can disagree with the rows; quote the rows that add, and name the card line that does not.

When two methods write the same subject, they share one evidence base and both contain the work. They differ in structure (diagnosis versus claim register), not in how much of the subject they include. A thin pair cannot show overlap.

When the reader says the page is shallow, write the replacement with the omitted substance and name that path as the one to open. Do not leave the thin file as the reply's only path.

Hash-diff the newest artifact against the prior version before stating what changed. A change log's recorded size is a claim about that build, not the bytes on disk.

Speaker labels that all resolve to one person are not attribution. Do not assign a requirement to a named person from that file.

If the reader asked for the sequence, give the sequence in the sample. The anti-chronology rule in section 1 applies to knowledge notes. It does not override an explicit status reconstruction.

State the overlap in the sample, in two short blocks. This skill already tags claims, refuses invented facts, surfaces contradictions, names unread sources, and ends on a condition. It does not keep a canonical claim that a later artifact must not overwrite, it does not treat recency as authority, and a share-ready note cannot show the source paths a reconstruction needs. Do not build the other spec to discover that.

## 2. Why and How This Is Useful (The Cognitive Compounding Engine)

Traditional notes decay into uselessness within 30 days due to context collapse, lazy pointers, uncalibrated adjectives, and knowledge silos. The Ei-chan engine delivers immediate and compounding operational utility:

1. **Eliminates Context Collapse & Knowledge Decay:** By replacing vague qualifiers ("high latency", "large deal", "poor retention") with Mathize invariants ($\lambda > 450 \text{ req/s}$, $M_{margin} = 48.2\%$, $\lambda_{decay} = 0.15 \text{ wk}^{-1}$), notes retain their precise meaning indefinitely.
2. **Total Multi-Agent & Cross-Session Continuity:** Autonomous agents in fresh sessions do not have access to unstated human memory. A self-sustaining note provides an immediate, total epistemic checkpoint containing all required definitions, equations, and code blocks, eliminating hallucinated assumptions and redundant re-discovery calls.
3. **Execution-Ready Depth at the Moment of Friction:** When an outage hits or a contract is debated, operators never pause to track down external references. Inlining the critical code diffs, equations, and counterpart incentives makes the note immediately actionable under pressure.
4. **Inter-Project Knowledge Compounding:** Better Notes semantic relations turn isolated notes into an active graph. An architectural lesson from an infrastructure incident automatically connects to future solution designs, preventing repeat failures across the organization.

---

## 3. Formalisation Is a Judgement, Not a Ritual

Math is a tool for a specific kind of subject, not a badge every note must wear. A note that forces a DAG or a derivative onto ritual steps, a rhetorical transcript or an organisational lesson is worse than one that leaves it out: the apparatus implies precision the subject cannot carry.

Decide the note's register first, then formalise only where the register earns it:

| The subject is | The right apparatus | Signs you are in this register |
|---|---|---|
| Quantitative — rates, budgets, latency, error, cost | typed variables, units, equations, sensitivity, kill conditions | the argument already turns on numbers and their arithmetic |
| Procedural — a sequence someone executes | ordered steps, preconditions, check per step, IF-THEN failure recovery | a reader will follow it with their hands |
| Structural — components, data flow, causality with known mechanisms | a graph or flow diagram, an interface contract, a causal chain | parts interact and the interaction is the point |
| Interpretive — testimony, doctrine, rhetoric, judgement | claim and evidence tables, labelled inference, counter-position, falsifier | the source argues rather than measures |

Rules that follow. Never invent a quantity to have an equation. Never dress a decision rule as a theorem. When the subject is mixed, formalise the part that is quantitative and say where the formal part stops. A missing equation is not a defect; an unearned one is. `scripts/quality_score.py --math` reports whether the note formalised and whether the subject looks quantitative, as a prompt to check, never as a pass or fail.

## 3.1 The Mathize Formalization Protocol in Diagnostic Notes

To ensure notes are self-sustaining, integrate the following Mathize disciplines (detailed in `references/mathize-formalization-protocol.md`):

### 1. The Eight-Class Epistemic Lattice
Tag every key sentence or claim with its exact epistemic status:
- `[observed]`: Direct measurement from telemetry, logs, or verbatim transcript.
- `[inferred]`: Logical deduction derived from observed facts.
- `[assumed]`: Working assumption required to proceed; quarantined from production.
- `[hypothesis]`: Proposed causal mechanism awaiting empirical validation.
- `[validated model]`: Model verified against held-out data with documented sample size and $p$-value.
- `[operational rule]`: Approved runtime policy with rollback plan.
- `[speculative]`: High-uncertainty projection; marked with explicit caveats.
- `[unknown]`: Explicitly unmeasured variable serving as a prompt for instrumentation.
*Rule:* The evidence must sit within the same sentence as the claim (`In-Sentence Evidence Rule`).

### 2. Typed Variable Specification
Every system model must define its variables in a structured table:
- **Symbol & Name:** Clear algebraic representation ($\lambda$, $C_{seat}$, $W_{queue}$).
- **Data Type & Domain:** Continuous, discrete, boolean; explicit support interval ($[0, \infty)$, $[0.0, 1.0]$).
- **Physical / Business Unit:** Explicit unit ($\text{req}\cdot\text{s}^{-1}$, $\text{USD}\cdot\text{seat}^{-1}\cdot\text{mo}^{-1}$, $\text{ms}$). Dimensionless quantities must be marked `[dimensionless]`.

### 3. Structural Causal Models & DAGs
Differentiate correlation from causation using Directed Acyclic Graphs (`mermaid graph LR`) and structural equations:
$$Y := f_Y(X, Z, U_Y)$$
State the temporal precedence, the physical/logical transmission channel, and how confounders were eliminated.

### 4. Sensitivity Derivatives & Falsifiable Kill Conditions
- Document local elasticities: $S_i = \left. \frac{\partial Y}{\partial X_i} \right|_{\mathbf{X}^*}$.
- Define the exact numerical condition that kills the hypothesis or triggers an immediate rollback (e.g., "Kill model if eviction rate $R_{evict} > 0 \text{ keys/s}$ while memory $< 28\text{ GB}$").

---

## 4. The Better Notes Knowledge Architecture

To structure complex notes without losing connectivity or context, integrate the Better Notes capabilities (detailed in `references/better-notes-knowledge-architecture.md`):

### 1. Atomic Quick Notes
Extract granular findings into standalone, relocatable cards:
- **Unique Semantic ID:** `qn-[domain]-[topic]-[date]`.
- **Exact Forensic Locators:** File path, code line numbers, transcript timestamps, or commit hashes.
- **Verbatim Evidence:** Exact quotes, raw log entries, or configuration snippets.
- **Standalone Explanation:** Self-explanatory prose that requires zero external lookup.

### 2. Bidirectional Semantic Link Relations
Explicitly declare relational edges at the top of sub-sections or atomic cards:
- `depends_on`: Prerequisites and structural dependencies.
- `child_of` / `parent_of`: Hierarchical system decomposition.
- `contradicts`: Conflicting evidence or invalidated hypotheses.
- `refines`: Narrowing, calibrating, or updating an earlier finding.
- `precedes`: Sequential order in workflows or failure cascades.
- `implements`: Execution playbooks or code realizing an abstract model.

### 3. Node Transclusion & Inline Embedding
When building upon an existing model, definition, or policy, embed the core equations and invariants directly using transclusion callouts (`![[Node-ID#Section]]`). **Never leave a bare pointer.** The reader must see the mechanism without navigating away.

### 4. Master Workspaces & Hierarchical Outlines
Aggregate atomic cards into an overarching Master Synthesis Note. Use a three-tier information architecture:
- *Tier 1 (Executive Surface):* Crisp verdict, core metrics, visual Mermaid topology.
- *Tier 2 (Structural Mechanics):* Narrative explanation, causal chains, and governing equations.
- *Tier 3 (Deep Forensic Appendix):* Full variable tables, inlined code diffs, raw locators, and sensitivity bounds.

---

## 5. The Image & Visual Inclusion Doctrine

Visual assets in diagnostic notes must serve as **irreplaceable evidentiary proof**, never decorative filler (detailed in `references/image-and-visual-inclusion-doctrine.md`):

1. **When Images ARE REQUIRED:**
   - Physical or spatial topologies (PCB solder bridges, structural concrete cracks, data center floor plans).
   - Continuous waveform plots (oscilloscope frequency ringing, audio spectrograms, thermal heatmaps).
   - Visual UI/UX rendering regressions (canvas layout blowouts, font clipping).
2. **When Images ARE STRICTLY FORBIDDEN (The Anti-Screenshot Trap):**
   - NEVER screenshot code, terminal outputs, or stack traces (use fenced code blocks).
   - NEVER screenshot spreadsheets or data tables (use Markdown tables or CSVs).
   - NEVER screenshot mathematical formulas (use LaTeX `$$...$$`).
   - Zero decorative stock photos or AI-generated concept illustrations.
3. **How to Include Them:**
   - Format: Vector first (Mermaid sequence/flowcharts, SVG) -> Compressed raster (WebP/PNG in local `assets/`). Never embed raw Base64 blobs.
   - Mandatory Triple-Annotation: Every image requires (1) a forensic caption stating what it proves, (2) coordinate/bounding-box callouts, and (3) a complete **Text-Only Operational Fallback** so terminal CLI environments and headless agents suffer zero context loss.

---

## 6. Granular Performance Optimization & Adversarial Guards

To prevent cognitive drift, context decay, and tool execution deadlocks (detailed in `references/granular-performance-and-adversarial-failure-modes.md`):

1. **Avoid the Pseudo-Precision Trap:** Restrict differential equations to physical, computational, and financial invariants. Do NOT invent fake differential equations for human political conflict—use game-theoretic incentive trees.
2. **Cycle-Breaking Transclusion Ceiling:** Enforce a hard transclusion depth limit ($D \le 2$) with cycle-detection hashes to prevent recursive graph deadlocks.
3. **Information Density Standard ($I_{density} \ge 0.70$):** Prune repetitive telemetry boilerplate. Surface high-severity vulnerabilities to the Executive Surface (Section 1) immediately to defeat transformer "Lost-in-the-Middle" decay.
4. **Explicit Domain Namespacing:** Disambiguate homonyms on first mention (e.g., `Actor::Concurrency` vs `Actor::Stakeholder`).

---

## 7. Universal Document & Wiki Monograph Architecture

When authoring diagnostic notes, structure the deliverable using this unified standard:

```markdown
# [Context / System] Diagnostic Review & Operational Blueprint

**Date:** [ISO Date]  
**Context & Scope:** [Operational context, target systems, repositories, or sessions analyzed]  
**Epistemic Baseline:** [Summary of telemetry sources, sample sizes, and instrumentation state]  

---

## 1. Executive Summary & Core Invariants
* 2-3 crisp sentences summarizing the operational state, root-cause friction, and bottom-line verdict.
* High-level metrics table: Baseline vs. Observed vs. Target.

## 2. System Topology & Relational Node Graph
* Mermaid diagram (`graph TD` or `sequenceDiagram`) visualizing component interactions, network boundaries, or failure cascades.
* Declared Better Notes relations (`depends_on`, `implements`, `refines`).

## 3. Mathematical Formalization & Structural Causal Model (Mathize)
* Typed Variable Table (symbols, units, domains, operational definitions).
* Governing Equations and Invariants ($Y = f(X)$).
* In-Sentence Epistemic Claims (`[observed]`, `[inferred]`, `[validated model]`).
* Sensitivity Analysis Matrix ($\frac{\partial Y}{\partial X_i}$) and Boundary Kill Conditions.

## 4. Deep Forensic Deconstruction (Anti-Pointer Inline Evidence)
* Complete, inlined deconstruction of offending code diffs, configuration blocks, contract terms, or verbatim dialogue.
* No bare URLs or deferred citations—all critical mechanisms fully explained in place.
* Transcluded atomic cards (`![[qn-identifier]]`).

## 5. Operational Lessons & False Assumptions Ruled Out
* Honest post-mortem of false hypotheses, diagnostic dead-ends, and ungrounded assumptions refuted by empirical data.

## 6. Deterministic Action Runbook & Verification Drills
* Conditional `IF-THEN` execution trees.
* "Baby Steps" micro-drills isolating one variable at a time with automated pass/fail verification gates.
```

---

## 8. Note Assembly Procedure (Eight Gates)

Run these gates in order for every note, dossier or monograph. They are the executable form of the six axioms in §1; each gate names the section or reference that carries its detail.

1. **Epistemic scoping and anti-manufacturing gate.** Classify every incoming fragment as `[observed]`, `[inferred]`, `[assumed]` or `[unknown]`. When a coordinate, metric or variable is missing, write `[unknown]` plus the exact probe that would resolve it. Never synthesise a plausible-looking number to fill a gap — an admitted gap is evidence, an invented one is contamination.  **Start from the scaffolder, not from a blank file:** `python scripts/new_note.py --kind pointer|diagnostic|forensic|memo --id <slug> --title "..."` writes the compliant spine into the knowledge base and initialises its register, so the format is entered rather than retrofitted.
2. **Baseline and boundary statement.** State the nominal operating baseline numerically ($P99 \le 50\text{ ms}$, gross margin $\ge 48\%$, CPU $\le 30\%$) and define domain acronyms on first mention without thinning the technical depth.
3. **Forensic inlining (anti-pointer doctrine).** Extract and inline the offending code lines, schema, config block or verbatim quote into fenced blocks; for research, inline the theorem, equation and benchmark table rather than citing a PDF.
4. **Mathize formalization.** Typed variable table with units (§3), governing structural equations, sensitivity derivatives, falsifiable kill conditions.
5. **Node topology.** Mermaid `graph LR` / `sequenceDiagram` plus declared relations (`depends_on`, `refines`, `contradicts`, `implements`).
6. **Visual evidence.** Apply the image doctrine (§5): vector first, triple annotation, text-only fallback — or no image at all.
7. **Deterministic runbook.** Unambiguous `IF-THEN` trees and a micro-drill with an automated pass/fail assertion gate.
8. **Invariant audit.** Run `scripts/audit_note_invariants.py` on the finished file and fix every FAIL before delivering (§11).

### 8.1 Forensic dossier spine order
For engineering dossiers (runtime ledgers, repository deconstructions, audit trails), order the body to match how the reader will act on it:
1. **Verdict and operational reality** — sentence one carries the numbers and the bottom-line state.
2. **Forensic narrative and causal background** — why the files, systems or numbers were in that state before the operation ran.
3. **Itemized operations and cryptographic invariants** — full byte counts, hashes, per-item tables, reconciled totals.
4. **Forward governance and deterministic rollback** — exact commands, named owners, deadline timestamps.

---

## 8.1 Depth Contract (structure is not depth)

A note can pass every gate and still be a filled-in template: headings present, tables announced, labels correct, and nothing inside the sections worth reading twice. Gates measure the presence of structure; this contract measures the presence of depth. Both must hold.

Floor for a knowledge note:

| Dimension | Minimum | What it rules out |
|---|---|---|
| Size | 20 KB | A subject compressed into a summary |
| Defined terms | 10 rows, each with a concrete example | A note that assumes its own vocabulary |
| Mechanism | every step named, with the failure it produces when skipped | A list of steps with no consequence |
| Claims | 6 rows, each labelled, each with a test | Assertions that cannot be checked |
| Unknowns | 6 rows, each with a probe | A note that pretends completeness |
| Conditionals | 4 IF-THEN-BECAUSE, one of them for the case where the rule does not apply | Advice with no boundary |
| Worked example | 6+ rows or 200+ words, carried end to end | Abstraction with no instance |
| Failure modes | table: failure / how it presents / what it costs / counter-move | A framework nobody can apply under pressure |
| Prose | a 60+ word explanatory paragraph in at least a fifth of the level-two sections | The wall-of-tables mirror of the anti-pointer trap |

Rule: the depth floor is not a byte target to be met with padding. A section that grows by a table must explain, in prose, what the table shows and what it means. A number that is not the source's must sit inside a section labelled constructed.

**The floor sets neither the ceiling nor the batch norm.** Decide each subject's register and length from what the material supports before writing, and let the bytes follow from that judgement rather than the reverse. A batch whose notes all land within a few kilobytes of the floor is the failure the floor invites: subjects are not one size, and a run of 17-22 KB notes across a folder of eight documents, a single workbook and a one-page brief is a batch written to the gate. Name the size class in the plan for each note, write it, then report whichever gate result lands.

**The growth signal on a rewrite.** A legacy note rebuilt to 1.2–1.5× its original is a cleaned-up summary, not a deep note — the depth came out as headings and tables over the same thin argument. Expect 2–3× on a genuine deepening, and when a note lands below that, say which floor rows the source cannot support rather than claiming it is finished. The owner judges the artefact, so deliver the depth before delivering the count: an exemplar at 2.9× with a mechanism chain, per-step failure modes and two worked examples is what sets the bar for the batch, and every later note is measured against it. When the batch is delegated, the brief carries these floors and `scripts/depth_check.py` joins the auditor and the fidelity checker as the acceptance test — a child told only "write it in the eichan format" returns a gate-passing template, because the gates reward structure and are silent about depth.

Check it with `scripts/depth_check.py <note.md>` (or a directory). It prints readings per note and exits non-zero when any note is under the bar. Run it together with `audit_note_invariants.py` and `rewrite_check.py`; a note ships only when all three are clean.

**Retrofit order when a corpus is under the bar.** Four moves lift most notes, cheapest first: one definition row (a term the note already uses but never defines), the failure-mode table (four to six rows drawn from that note's own mechanism, not generic advice), one explanatory paragraph in each list-heavy section, then the worked example (a six-row table walking one real item end to end, labelled constructed). Insert each block just before the appendix so section numbers stay stable and no cross-reference breaks.

## 8.4 The Four Quality Scores

Depth, readability and explanation used to be judgements made in conversation. They are now four numbers on a 0-1 scale, produced by `scripts/quality_score.py`, so "make it deeper" has a target and a check.

| Dimension | What it measures | Bar |
|---|---|---|
| Verbosity | words, share of sections carrying real prose, distinct number-and-unit facts, section count | 0.90 |
| Readability | sentence length, long-sentence share, passive share, filler count | 0.70 |
| Explainability | defined terms, worked examples and illustrations, why-clauses per note | 0.80 |
| Source of truth | claims labelled, no bare pointers, appendix present, prose in every section, sealed or declared-none reference | 1.00 |

Verbosity is not padding. The 0.90 bar is earned by substance a reader can use: mechanism, context, cases, numbers with units, consequences. A note below 0.90 on verbosity is missing substance, not adjectives.

**The arithmetic behind the bar, so a note is scoped before it is written.** Verbosity is 0.40 × (words ÷ 6,000) + 0.30 × (share of sections carrying prose ÷ 0.85) + 0.20 × (number-and-unit facts ÷ 90) + 0.10 × (sections ÷ 10). A 4,000-word note tops out near 0.70 however good it is, because the length term alone loses 0.13 and the facts term rarely saturates. Two consequences follow. A subject that genuinely supports 6,000 words is written to that size on the first pass, not deepened twice. A subject that cannot support it is reported as a measured shortfall with the numbers, never padded to reach the bar.

**Every note carries one diagram.** A mermaid block where the subject has a sequence, a dependency or a decision: `flowchart` for a mechanism, `sequenceDiagram` for an exchange, `graph LR` for dependencies, `stateDiagram-v2` for a lifecycle. ASCII only where mermaid cannot render it. A note whose subject is a single object may carry no diagram and say so.

**Research where the note makes claims about the world.** A note that explains a benchmark, a market, a body of research or a public event carries a research pass: search the open literature, extract what it adds, label it BACKGROUND, and say in the appendix what was searched and what was not found. Sealed identity rules still apply: the note names no source in clear, the register holds the identity, the body carries the reasoning.

**A note built on a dated artefact carries a currency overlay.** When the material was written in an earlier period — a lab manual from five years ago, a capability map from the middle of last year — the note is not finished until it states which of that material's assumptions have moved, what stands now, and what replaces each one. Add the overlay as a final numbered section before the appendix: one line saying how many assumptions moved, then a table of assumption / standing now / replacement, then what the reader should do differently. Keep the original analysis exactly as it was. The overlay is additive, so the note stays an honest reading as at the source's date and a usable one today; rewriting the body to today's facts destroys the only record of what the material claimed. Source the overlay from current published records, registered at S standing and dated in the appendix, and say in the methods note which records were checked. A note that presents a retired toolchain as current is wrong about the world rather than merely old; a note that adds the overlay keeps both readings for the cost of one section. The same rule applies when the owner asks for a note to be brought up to date: add the section, do not restate the note.

## 8.5 Plain Language at High Verbosity

Verbosity and plainness are not opposites. High verbosity means the note carries more substance — more mechanism, more cases, more numbers. Plain language means that substance arrives in sentences a busy reader can follow once. A note that is deep and unreadable has failed just as completely as a thin one.

The style contract, measured by `scripts/style_check.py` on prose only (tables, code and equations are excluded):

| Rule | Measure | Bar |
|---|---|---|
| Short sentences | mean words per sentence | 12–22 |
| No marathon sentences | share of sentences over 30 words | ≤ 15% |
| Active voice | share of sentences with a passive construction | ≤ 15% |
| Plain words | filler and corporate vocabulary | 0 hits (`utilize`, `facilitate`, `in order to`, `it should be noted`, `in today's fast-paced` …) |
| Short paragraphs | sentences per paragraph | mean 2–4, none over 7 |
| Headings that say what is coming | words per heading; bare labels | ≤ 12 words; no `Overview`, `Details`, `Summary` |
| One point per paragraph | one claim, one case, or one mechanism per paragraph | by inspection |
| Concrete detail | names, numbers, dates, examples in every section | by inspection |
| Ten-second test | first prose paragraph | ≤ 120 words, states the verdict or the number |

The rewriting rules, in the order that fixes the most first: split any sentence over 30 words at its clause boundary; name the actor instead of the passive; replace a corporate verb with the plain one; break a paragraph that carries two thoughts; make the heading a claim ("Pointer files hold no text" beats "Pointers"); delete the opener that says nothing ("It is important to note that").

Read the result out loud. If a sentence sounds like a form letter, rewrite it. Before accepting a note, answer six questions: can a busy reader get the point in ten seconds; are the sentences mostly short; is there a word that sounds like a robot wrote it; are headings and lists used only where they help; is every paragraph doing one job; would a colleague say it this way in a meeting.

Style is not licence to cut substance. A rewrite keeps every number, name, date, label, table row and sealed reference. `rewrite_check.py` proves nothing was lost; `depth_check.py` proves the note is still deep; `style_check.py` proves it is readable. All three must pass.

## 8.6 Heuristics From Practice

The rules learned by being corrected, each with its incident, live in `references/heuristics.md`. The ones that change behaviour most:

1. **A gate measures structure; depth is a separate property.** A note passed all six gates at 1.3x its source and was still rejected as thin. Measure depth with `depth_check.py`; a green gate is not a deep note.
2. **When a gate fails a note, ask which one is wrong first.** Four of six gate failures in one session were checker bugs, including a provenance rule that matched a frontmatter tag. Fix the checker when the note is right; never edit a true note to satisfy a broken gate.
3. **Prove the gate fails bad input before trusting a pass.** Three must-fail fixtures and one must-pass, per `prove-gate-first`; this skill's calibration record is in `references/heuristics.md`.
4. **Sealed tokens bind to the note id, not the filename.** Rename files freely, never touch `**Note id:**`, and match registers by the declared id.
5. **Every move is verified or it did not happen:** count in equals count out, SHA-256 identical before and after.
6. **A ledger is generated from the artefact plus a small file of judgements**, and fails while any note has no written purpose. The `--check` run is corpus-wide, so after editing one note read that note's own row in `LEDGER.csv` to prove it is described, then report the other undescribed notes as their own defect: a nonzero exit is not evidence that the note you touched lacks a purpose, and writing guesswork purpose lines to silence the exit corrupts the ledger's evidence.
7. **Depth work is additive and provable:** insert only, then prove the old bytes reproduce exactly.
8. **A note whose subject is its own identity declares `share: internal-only`** in frontmatter with the reason, rather than pretending to be shareable.
9. **Give a worker the gate commands as the acceptance test, then verify its claims yourself.**
10. **Never put a regex-bearing edit in a bash heredoc;** backslashes are mangled and the failure lands mid-rewrite.
11. **Prove an exclusion by search, not by assertion.** A note that must not carry personal data is checked by grepping it for the candidate names harvested from the source and reporting how many were searched and none found. "No values are reproduced" is a promise; "45 candidate names checked, zero matches" is evidence, and it is the sentence the owner can verify.
12. **A filed note is a standing claim, so a later read that refutes one is a correction.** A single refuted reading — a sheet called a summary that is really an index, a folder read as empty that holds pointers — is patched in place, and the owner is told what changed; two readings of one source in the library is the failure this rule exists to prevent. A **systematic** disagreement is a different case. When a re-measurement moves a dozen figures across several notes, or shows that every one of them came from an undeclared rule, write the reconciliation as its own note — the rule, the two metrics, the claim-by-claim table — and add one pointer sentence to each affected note. Editing a dozen numbers into three notes leaves no trace of what was claimed before, and the claim-by-claim table is the evidence that the method was wrong rather than the source.

### 8.7 Drafting to the gates on the first pass

The four checkers reward a handful of habits, and adopting them while drafting costs less than one repair pass afterwards. These are drafting rules, not gate rules: they make the prose better and the numbers fall out.

- **Sentences of 15-20 words, none over 30.** The style contract's mean band is 14-22 and its long-sentence ceiling is 15%; a note written long fails on the first run and then costs a surgical pass to repair.
- **Every quantity in digits with a unit the measure can see:** words, sections, paragraphs, rows, bytes, minutes, files, sources, references, copies, steps, levels, parts, and percentages with the `%` symbol. "Eighty-four percent" scores nothing; `84%` scores. Same for "seven slides" against `7 slides`.
- **The fact counter reads a fixed unit vocabulary, so pick a countable the list knows.** A fact is a digit immediately followed by one of a closed set of unit words — time and size units, and countable classes such as `rows`, `names`, `forms`, `times`, `steps`, `sections`, `words`, `files`, `sources`, `parts`. A correct count carrying a unit outside that list scores zero: `496 segments`, `645 mentions`, `300 characters`, `10 fields`, `15 terms` all read as no facts at all. Rewrite the same truth into a countable the list holds (`496 rows`, `645 names`, `15 rows`) rather than inventing a number, and put the counts in a measured table where the unit sits in the same cell as the digit.
- **Verbosity 0.90 needs roughly 45 number-and-unit facts, and that is the term that stalls.** Words, sections and the prose share saturate early and cap the score at 0.80; the last 0.10 comes only from the facts term (0.20 × facts ÷ 90), so a note at 25 facts lands near 0.89 and fails by a hair, reading as thin when the prose is finished. Draft to 45 or more distinct facts — measured tables, per-item counts, byte and word totals — before writing the closing sections, not after the gate complains.
- **One gated table per section.** Sections whose heading carries a gate keyword — `Claims and evidence`, `definitions`, `unknowns`, `Failure` — take exactly one table. A second table there is read as more rows of the first, and its header row fails the label check.
- **Every claim row carries one of the eight tags.** A row labelled only `sourced` or `derived` counts as unlabelled.
- **A relations sentence in the body.** `depends_on`, `refines`, `contradicts`, `precedes`, `implements` belong in prose, not only in a diagram, or the relational-links gate fails a note that is well connected.
- **Count before you claim.** Sections, words, bytes and rows are one command each (`grep -c '^## ' <file>`, `wc -w <file>`, `Path.stat().st_size`). Never write a sentence about a document's structure from memory; the revision counts are exactly what a reader checks. Take byte totals from the individual file sizes — a directory summary reports allocated blocks and not content, and a decoded string's length shifts when a byte fails to decode — then add the class rows of the coverage map back up against the stated total, because a plausible-looking subtotal is the first figure a reader re-adds.
- **When verbosity is short, add a measured table, never adjectives.** Bytes, visible words, sections, script or style bytes, and reading minutes per artefact turn a judgement into evidence and lift the facts count at the same time.
- **A mechanical sentence-splitter does not clear the style gate.** Splitting long sentences at `, and`, `, which` and `;` touches a fraction of them, so the mean stays at 23-25 words and the passive share does not move: the gate fails again after the repair pass, and the repair cost is paid twice. Write 15-20 word sentences and active voice in the draft, or rewrite the failing paragraphs by hand. Same for depth: appending a section to clear a byte floor works, and appending prose to clear a readability floor does not.
- **The locator gate fires on ordinary English, not only on page numbers.** `quoted in`, `quoted from`, `according to`, `as stated in the document`, `page 4`, `p. 12` and any `hh:mm` clock time all count as locators, so a sentence like "the rows quoted in section three" fails the pointer audit on a note that carries no locator at all. Draft with the neutral verbs (`cited`, `recorded`, `stated in section three`), count captures, sheets and rows rather than pages, and write clock times as words. One rewording at drafting time beats a re-run of the whole audit.
- **Every note carries one arithmetic line and one fenced block, whatever its subject.** The units gate wants a `$…$` expression and the inlined-evidence gate wants a pair of triple backticks. A note about prose, decks, workbooks or file trees satisfies both honestly: divide two of the note's own counts in the arithmetic line, and put a counted structural dump in the fence (sheet names with row totals, a tree, a distribution). Both also raise the number-and-unit fact count that verbosity scores on, so a non-quantitative note gains twice.
- **Budget the depth floor by block, not by sentence count.** A worked example (6 rows, walked end to end) and a failure-mode table (6 rows) are 1.5-2.5 KB together, and a 16-18 section outline drafted without them lands at 18-19 KB: it passes the audit and fails `depth_check.py` on the byte floor, so the repair is a whole new section rather than a sentence. Put both blocks in the outline before writing prose, and size every note from its material as §8.1 requires.
- **Put a blank line between numbered or bulleted list items.** `style_check.py` reads an unbroken list as one paragraph, so an 8-item run fails the 7-sentence ceiling; separate the items, and split any prose paragraph that carries two thoughts. Sub-headings (level 3) also obey the 12-word ceiling.
- **Renumber sections in one pass from the heading order; never increment them by hand.** Inserting a section and adjusting the numbers around it duplicates a number or leaves a placeholder heading, and the spine then carries two sections with one number, which fails the audit. After any insertion, read the heading list, rewrite the sequence `1..N` in a single loop, then confirm the run has no repeats, and shift the word-form cross-references (`section four`) in the same pass, because they moved with it.

**The headings and column counts the checkers actually read.** The pointer audit and the depth check read different headings, so a note can pass the first and score zero on the second. Build these five shapes into the first draft:

| Heading must contain | Column floor | What scores zero without it |
|---|---|---|
| `coverage map` | 4 columns, one row per part | the pointer audit fails before any content is judged |
| `concept ledger` and `definitions` (write `Concept ledger: definitions`) | 3 columns, and 10 rows | a two-column ledger scores zero definitions; a ledger headed only `Concept ledger` satisfies the pointer audit and not the depth check; a 3-column ledger of 8 rows passes the audit and still fails depth |
| `unknowns` or `limitations` | 2 columns, as a table | bullets count as zero unknown rows |
| `worked example` or `worked case` | 6 rows or 200 words | the depth check reports the worked example too thin |
| `failure` | 3 columns: failure, symptom, counter-move | the depth check reports no failure-mode table |
| `intended use` or `misreading` | prose is enough, table optional | the pointer gate's section spine fails even when every other section is present and correct |

Keep one gate keyword per heading. A heading carrying two keywords sends both readings to the same section, and an early heading containing an everyday word like "evidence" made the claims gate read a later table's rows and report most of them unlabelled. **The note's own title (H1) counts as an early heading:** a title ending "…and Its Evidence Gap" matched the claims pattern at level 1, so the section body ran to the end of the file and every later table was scored as unlabelled claims. Title the note for the reader, and keep gate keywords — evidence, claims, definitions, unknown, failure, coverage — out of the H1 and out of any heading before the one that is meant to carry that table.

**Build the note to the gate, but never fabricate depth for it.** When the shape above is missing, the fix is a real section: a definition row for a term the note already uses, a failure table drawn from its own mechanism, a worked example walking one real item end to end. Inserting those blocks just before the appendix keeps every section number and cross-reference intact.

## 9. Executive Writing & Visual Presentation Standards (Anirudh Parvatikar Writing Engine)

All notes, research dossiers, and diagnostic monographs must be authored in the **Anirudh Parvatikar Writing Engine** (`anirudh-writing-engine` / `anirudh-model`), meeting senior consultative standards while retaining absolute technical and mathematical rigor:

1. **Verdict-First Opening Cadence:** Sentence one carries the bottom-line metric, failure rate, decision, or finding. Never open with throat-clearing preambles ("I am writing to provide...", "This note examines..."). Supporting analysis comes second; boundary conditions third; next actions last.
2. **Numbered Structural Spines:** Frame complex multidimensional analysis through clear numbered pillars ("We evaluate this through four lenses: first... second... third...").
3. **The Anti-Pointer Table Trap:** Tables, indices, and file registries alone do NOT constitute a self-sustaining note. Tables are merely an inventory spine. The substance must be an inlined forensic narrative explaining the historical context, operational causality, underlying document substance, and full technical architecture so that a reader or future agent understands the full picture without opening external files.
4. **Comprehensive Depth Floor:** Substantive monographs, audit reports, and technical dossiers must never be compressed into thin ~10 KB summaries. They must be exhaustively developed (typically 20 KB to 60 KB+) to provide complete, end-to-end understanding across years of knowledge compounding.
5. **Never Write Persona Watermarks:** Never write "Observer: Eiichiro Maruo" or refer to "the assistant" / "the engine" in third person. Write in clean first or second person ("we verified", "you will observe").
6. **Be Specific, Not Significant:** Cut significance inflation adjectives (*pivotal, crucial, vital, testament to, evolving landscape, tapestry*). Let numbers and verified equations carry the weight.
7. **Use Plain, Active Verbs:** Write "is", "shows", "validates", "triggers" rather than "serves as an indicator of" or "showcases the capability to".
8. **End Sentences at the Fact:** Cut trailing editorial participial phrases (*"highlighting the critical importance of..."*). State the fact and stop.
9. **Vary Sentence Rhythm & Ground Narrative:** Alternate short, blunt statements with explanatory prose paragraphs. Use bullets only for actual lists and tables for multi-dimensional data.
10. **Zero Raw Dumps:** High depth never excuses dumping unparsed logs, raw transcripts, or wall-of-text JSON. Deep detail must be formalized into scannable tables, clear equations, and structured diagrams.
11. **Estate Identity Invariant:** In Anirudh's estate, legacy runtime names must NEVER appear in notes, code blocks, or diagrams. Always unify the identity as **MITRA** / **mitra**.

---

## 10. Operational Directives & Deliverable Packaging

- **Canonical storage — one home for every note:** `C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base/`, inside the brain folder. **Every finished note is filed in `Final Notes/`**, one file each, named `<ISO date>-<Subject>.md`, with the date first so the folder sorts by time and no spaces in the name so it survives scripts and cross-device sync. A note lands in the numbered shelf for its subject — `2 Estate and Systems` for a machine or estate diagnosis, `3 Enterprise Capability` for a client capability read — because the filing pass that follows a write moves it off the folder root and regenerates its ledger row. So a note absent from the root is normally filed, not lost: grep `LEDGER.csv` for its file name and list the seven shelves before concluding anything vanished, and never re-create it at the root. A write into a synced store is also not proved by the write's own success — the client can roll a local-only write back when it crashes mid-sync — so re-read the file after the next sync cycle, and if one does disappear, restore from the artefact mirror and re-check the ledger rather than rewriting it from memory. The file carries a `**Note id:**` line that never changes once the note has sealed references; everything that supports them sits in `Support Folders/` — `registers/` for source registers, `assets/` for figures, `index/` for the generated index, `logs/` for observations, `sources/` for converted originals, `_pre-rewrite/` for backups, and `README.md` for the charter. A reader opening the knowledge base sees `Final Notes/` and `Support Folders/` and nothing else. `Final Notes/` carries seven numbered shelves — `1 AI and Models`, `2 Estate and Systems`, `3 Enterprise Capability`, `4 Knowledge System`, `5 Negotiation and Influence`, `6 Spiritual Practice`, `7 Personal Practice` — and a `LEDGER.csv` with one row per note: folder, file, note id, title, kind, date, purpose, tags, labels used, sealed references and their standing, share status, bytes, words. Rebuild it with `scripts/update_ledger.py`; `--check` fails while any note has no written purpose or tags. Nothing else is canonical — a note saved anywhere else is a draft. Regenerate the index with `scripts/kb_index.py` after adding notes. **`Final Notes/` is Markdown only, with one exception by name:** `LEDGER.csv` belongs there. Any other non-Markdown file that drifts in is moved out by `scripts/md_only.py` into `Support Folders/sources/converted/` (text turned into Markdown) or `Support Folders/sources/originals/` (the artefact, byte-identical), with a row in `Support Folders/sources/MANIFEST.csv`. The script writes nothing beside the notes and skips `LEDGER.csv` by name. Run it with `--dry-run` first and confirm it has nothing to move, because it relocates files rather than reporting on them: an unchecked run on a shelf holding one stray is a move you did not intend to make. `kb_index.py` exits non-zero while any unexpected non-Markdown file remains.
- **Artifacts Mirror:** Save all generated work products, deliverables, and analysis reports in `C:\Users\aniru\Downloads\Mitra Artifacts\` with date-prefixed filenames per estate artifact rules. State the absolute file path upon completion.
- **Background Processes & Signal Sentinel:** When long-running scans, evaluations, or tree traversals run, monitor process states cleanly. If the user sends an out-of-band check or signal (such as `??`), immediately report status or terminate background tasks without stalling.
- **Windows MAX_PATH (260-Char Limit):** Deeply nested paths trigger silent `WinError 3` during file operations. Always prefix root paths with `\\?\` (e.g., `\\?\C:\...`) in Windows environments to enable extended-length path handling.
- **In-Process Process Restarts:** Never execute a daemon restart synchronously from within a child agent session. Terminating the parent daemon severs child pipes and IPC sockets, producing unhandled run timeouts. Always delegate restarts to a detached process or background task.
- **Large-Document Construction (WinError 206):** For notes above roughly 20 KB, write a Python builder script to the scratch directory with `write_file`, then execute it through `terminal`. Heredocs and long `python -c` strings exceed the Windows command-line limit and fail mid-write.
- **Archive-then-dispose is one job, two moves, and the note records both.** When the owner asks for a note and then says the source can go, the order is fixed: write and gate the note, then move the material, then patch the note's provenance to say where it went and that nothing was destroyed. Choose the destination's tool by what the shelf is: the deletion shelf takes `C:\MITRA\tools\to_delete.py <paths> --reason "..." --batch <name>`, which zips, verifies every entry by sha256, removes the source only after verification, and appends a DELETION-LOG row; a dump or working folder takes `highway --move --verify hash`. A note that points at a folder which no longer exists is wrong about itself on the day it is filed, so the disposition sentence is part of the note, not only of the log. Count the copies by files and hashes, never by directories: an empty mirror shell reads as a copy in a folder listing and makes the provenance paragraph claim one copy more than exists. A shelved folder can come back, because a later sort or restore moves a byte-identical copy onto the drive again; when one resurfaces, hash it against the survivor, shelf it the same way under a distinct batch name (a second batch for one source takes a `-2` suffix, so the two zips stay separable in the log), patch the same disposition paragraph instead of forking the note, and re-run all the gates plus refresh the artefact copy.
- **Measure the queue, deliver the batch, then put the depth decision back to the owner.** When source folders arrive faster than notes can be written to this standard, do not silently expand the batch: finish and gate what is in hand, report each new folder by what it is and its size class, and ask whether the remainder takes the same depth or a lighter memo register. Moving the material is his call as well — an identity-document pack is not moved or deleted on your judgement, however obvious the destination looks, and a folder the owner named for a move in one batch does not license moving another. When his instruction arrives truncated or garbled, rebuild it from the session title, the ledger and the state on disk, then put the reconstructed destinations to him as one short numbered choice with a recommended default. Never infer a destination and run a bulk move on the inference: the move is cheap to ask about and expensive to unwind.
- **A migration is move-only.** When notes move between stores, move them with a journaled tool, verify by hash, and edit no content during the move. The journal is the answer when someone later asks whether anything changed, and no empty skeleton is left behind to become a second home. A rename follows the same rule one level down: new name, identical bytes (compare sha256 before and after), same `**Note id:**`, and one `resolve` run afterwards to prove the register still binds the note. Write the old-to-new map to `Support Folders/logs/RENAMES.json` so an old name can be traced.
- **Before writing a tool, read this skill's `scripts/` list.** Most of what a batch needs already ships here — `new_note.py`, `source_register.py`, `source_manifest.py`, `md_only.py`, `kb_index.py`, `update_ledger.py`, `observe.py`. Building a fresh helper for a job the skill already covers costs an hour and leaves two tools with the same three subcommands and different bugs. Check the Linked References block first, use the shipped script, and only write a new one when the class of work is genuinely outside it — then add it to `scripts/` so the next session finds it.
- **Stale Overwrite Protection:** `write_file` refuses to overwrite a file that has not been fully read in the same task. Load the file completely, then write — or emit the document from a builder script.
- **180-Second Foreground Limit:** Foreground terminal calls die near 180 s on this host. Chunk long scans, AST parses or transcription passes into deterministic subprocesses that checkpoint to disk, or run them as background jobs writing to a file.
- **Never build a regex edit through a shell heredoc.** Bash heredocs collapse `\n`, `\s` and `\|` inside Python string literals, so the patch lands corrupted and the script dies on a syntax error several steps later. Use the `patch` tool for any edit whose replacement contains a backslash; keep heredocs for edits with no escapes.
- **Also never build note text with `python -c "..."` in bash.** A double-quoted shell string runs command substitution, so a fence opened with three backticks executes what sits inside it (`October: command not found` on stderr) and the note is written with no fence at all — the file looks fine, the inlined-evidence gate then fails, and the cause is invisible in the traceback. Escaped `\$` and `\%` mangle the LaTeX line the units gate reads in the same way. Write the replacement into a `.py` file with `write_file` and run that file; it also keeps clear of the Windows command-line length limit.
- **When parallel children share one tree, verify after the last one returns.** Re-run all three gates and the index yourself, and list the shared root for strays — a helper script can leave a support folder (a `logs/` directory) at the reading surface. A child's summary is a self-report; the corpus number you give the owner must come from your own run.

---

## 11. Verification Gate

Run the invariant auditor on every finished note before it is reported as done:

```bash
python "C:/Users/aniru/Documents/MitraData/MitraHermesAgent/skills/note-taking/eichan/scripts/audit_note_invariants.py" "<note.md>"
# a whole folder, or machine-readable output:
python scripts/audit_note_invariants.py "<notes-dir>"
python scripts/audit_note_invariants.py "<note.md>" --json
# the depth contract (§8.2) — structure passing is not depth passing:
python scripts/depth_check.py "<notes-dir>"
# the style contract (§8.3) — readable, not only deep:
python scripts/style_check.py "<notes-dir>"
# the four quality scores (§8.4): verbosity 0.90, readability 0.70, explainability 0.80, source-of-truth 1.00
python scripts/quality_score.py "<notes-dir>"
```

Six hard gates must all PASS (exit code 0): epistemic tags, anti-manufacturing grounding, units and equation closure, relational links, inlined evidence, deterministic IF-THEN playbook. Two advisories are reported but never fail the run: the 20 KB depth floor for substantive dossiers, and the information-density proxy against $I_{density} \ge 0.70$. **That same 20 KB floor is a hard fail in `depth_check.py`** (`bytes 19,467 < 20,000`), so a note drafted to 17-19 KB passes the audit and fails the depth contract. Treat the floor as a floor and never as the size. Size each note from what its material supports before writing — a folder of eight documents earns 40-50 KB, a single small workbook 25-35 KB, a one-page brief 8 KB — write to that length, then run the gates and report whichever result lands. Two failure shapes are equal and both are worse than an honest report: padding a thin subject with adjectives to clear the floor, and compressing a rich subject to sit just above it. When a batch lands tightly clustered near the floor, say so in the reply and name the material that was under-used, because the owner reads that clustering as the defect it is.

A failing gate is a claim about the note until proven otherwise, and the first job is to decide which of the two is at fault: read the line the gate complains about, then read the pattern. Three outcomes are possible — the note is deficient (fix the note); the pattern rejects a form the doctrine mandates (fix the pattern, then re-run the whole corpus); the pattern matches something that is not identity at all (add a narrow exclusion with a comment naming why). Never lower a substantive threshold to make a number look better, and never edit a good note to satisfy a broken pattern: that corrupts the note and hides the bug. The only note-side exception is a short operational memo; the two advisories never block delivery on their own. A memo is the declared exception for the depth and quality bars together: file it as `kind: memo`, say in its ledger purpose why the subject does not carry a knowledge note, and report the bars it misses rather than padding it to 20 KB. Decide which of the two you are writing **before** the note exists. A short report produced in the middle of a task — a diagnosis written while the machine is still being worked on, a status write-up between steps — is a memo: filed as a knowledge note it records a depth it never had, and the ledger then carries a false classification. Run `depth_check.py` and `audit_note_invariants.py` on the note in the same pass that files it, or declare it a memo in the ledger row and name the bars it misses.

`depth_check.py` fails separately and more strictly: a note that passes all six gates can still be a template. Both scripts must be clean before a note is reported done.

**A gate's vocabulary must match the doctrine's.** When a note fails, check the pattern before touching the note: a gate that rejects the doctrine's own notation is the defect, and rewriting a good note to satisfy it corrupts the note. Four calibrations live in the script and must survive any edit:

- Label recognition accepts all eight tags plus `background` and `contradicted`, in `[tag]` or `(tag)`, any case. A narrower list marks correct rows unlabelled.
- The provenance block is anchored at a line start; the word `provenance` inside a frontmatter tag (`#provenance/...`) is not a provenance line.
- Share patterns ignore a token inside backticks and a short allowlist of code idioms (`@args`, `$args`): PowerShell splatting is not a social handle.
- The failure-mode count stops at the end of its own table; counting to the end of the file inflates it with every appendix row.

Fix the pattern, then re-run the whole corpus, and report only numbers measured on that one gate version — a pass ratio carried over from an earlier instrument is a claim about a script you have since replaced.

---

## 12. Pointer Deconstruction: What Any Source Stands For

When the ask is to explain a source rather than to diagnose a system, the deliverable is a **self-sustaining note on a pointer** — a document, audio file, video, repository, dataset, webpage, presentation, image set or mixed bundle. Full standard: `references/pointer-deconstruction-standard.md`. Working model of the finished object: `references/pointer-deconstruction-worked-example.md`.

**The four labels.** OBSERVED (directly present in the pointer) / INFERRED (your reasoned reading, with the reasoning step named) / BACKGROUND (external knowledge the reader needs, labelled as such) / UNKNOWN-UNVERIFIED (cannot be established, so the missing item and the probe are named). They map onto the eight-tag lattice; pick one notation per note.

**The eight hard rules.** No assumptions. No skipped knowledge points — everything goes in the concept ledger. Self-sustaining for a first-time reader, with inline definitions and examples. Epistemic separation, never blended. No fabrication. No quotations — paraphrase, and name identifiers rather than pasting source text. No page numbers, section locators, timestamps or attribution phrases in the body. Sources only in a final **Appendix: Sources**, which introduces no new claims. Explain, never endorse; assess reliability only if asked, and then in separate evidence and opinion blocks.

**Procedure.** Run `python scripts/pointer_inventory.py <path>` for class, size, readable text, structure and limits (add `--skeleton out.md` for the twelve-section frame); for media and Office formats chain into `senses media` / `senses office` (skill harness-senses), or follow `references/reading-artefact-folders.md` for the census, the interpreter choice and the per-format extraction traps; read in three passes (shape, claims, terms); build the concept ledger while reading; write the twelve sections; run `python scripts/audit_note_invariants.py <note.md> --pointer` and fix every FAIL.

**The twelve sections.** Verdict; audience and assumptions; scope and boundaries; structure and coverage map; core content explained for a first-time reader; concept ledger; claims and evidence; definitions, models and worked examples; assumptions, dependencies and preconditions; limitations, gaps and unknowns; provenance, status and reliability posture; intended use and misreadings; then Appendix: Sources.

**Large pointers.** The coverage map comes before the walk-through and accounts for every part: full, partial, referenced-only or not covered, each not-covered row carrying a reason and a cost. Chunk the explanation and say where one chunk ends and the next begins. A part that was not opened is a row in the table, never a silence.

**Check the library before planning the note.** The folder may already be covered, often from another copy of the same folder, so the first pass is a lookup: grep `Support Folders/registers/` for the folder fragment, match the file names against `Support Folders/sources/<NOTE_ID>/MANIFEST.csv`, and read `Final Notes/LEDGER.csv` and `index/ledger_meta.json` for notes whose registers carry a neutral code and no path. Never grep the note bodies for a file name — the share-ready rules keep paths and document titles out of the prose, so a clean body grep proves nothing. Where two copies of one folder overlap by name, compare structure before calling them versions: identical sheet counts, page counts and content rows with different byte sizes are save-version noise, and only a changed count is drift. Byte difference alone proves nothing in either direction, because a re-saved workbook can differ by a third of its size and say exactly the same thing. The note's row, sheet and page counts describe the copy it measured, so name that copy, or say it cannot be attributed because the note predates the manifest layer, then re-measure or report. Procedure and the item-to-note map: skill `estate-inventory-lookup`.

**One folder is rarely one note per file.** Plan the grouping before reading in depth, and group by the argument rather than by the file. Several registers of one claim — an essay, a production spec, four renderings of it — are one note. A brief, the review of that brief and the revision it produced are one note, because the delta between them is the knowledge. A set of copy variants is a memo, not a study. A note per file produces four thin notes where the folder held one argument. When the owner asks how many notes a queue of folders deserves, answer with the count and one line of reason per folder before writing anything: the default is one note per folder, because a folder is usually one subject; split only where a folder holds two arguments that a reader would use separately, and name that exception rather than splitting silently. **The register is the unit, not the file.** A folder's own root can hold a creed, a reading log, a credential list and a resume draft: four readers, four notes, one directory. Count the registers in the census before deciding the note count, and say which files fed which note, so a file with no home is a stated exclusion rather than an unread file.

**Format reality comes first.** A scanned PDF has no text layer; an audio file may be partly inaudible and speaker attribution unresolved; a video has two channels; a repository cannot be verified without running it; a dataset needs every column defined with units and missingness; a webpage may differ between raw source and rendered view. Name the extraction limit before the content, in every note.

A pointer written in an earlier period carries the currency overlay of §8.4 as a final numbered section before the appendix, because a dated set reads as current advice until the note says otherwise.

**Storage.** Canonical note in `0.  AP Knowledge Base/Final Notes/` as `<ISO date>-<Subject>.md` (pointer notes keep their class: `<ISO date>-POINTER-<class>-<short-title>.md`), its register in `0.  AP Knowledge Base/Support Folders/registers/`, a copy in the artefacts folder. Update on a new pointer version; never fork.

---

## 13. Share-Ready by Default

Every note is written so it can be sent as it stands. There is no internal version to strip later: identity never appears in clear in the first draft, so there is nothing to remove at the end. A source may be mentioned; which source it is travels as a **sealed reference** that only MITRA can open. Full standard: `references/share-ready-notes.md`.

**Sealed references.** `{{P:S7K2M9Q4}}` — standing letter, then a keyed eight-character code. Deterministic per source per note, so repeated citations of one source share a token. `{{S:gAAAAAB...}}` is the inline form: a Fernet ciphertext carrying the note and source ids, for a note that must resolve on a machine without the register. Both read as noise to anyone but the key holder; the standing letter stays visible because a reader must be able to weigh the claim.

**Never in clear in a note:** file names, folder paths, drive letters, URLs, document or deck titles, content hashes, storage-service names, client or vendor names, colleagues' names, and internal commentary about people, politics or motive. Two exceptions, both requiring Anirudh's explicit instruction: a public source he wants credited, and a note whose subject is a named counterparty, where the identity is the content rather than the provenance.

**What replaces identity:** class, standing, count and window. The four standing codes, defined once per note:

- **P** first-hand artefact from a party involved (their own document, recording, export, system output)
- **S** published outside material (article, report, book, recording, vendor collateral)
- **U** informal or unverifiable channel (a conversation, an unattributed transcript, a recollection)
- **I** this note's own inference, from no source

Provenance line, in this shape: *Provenance: composed from N first-hand artefacts (P), M published sources (S) and K informal channels (U), dated within <window>, plus this note's own inference (I). Source identities appear only as sealed references, which open inside the author's system and read as noise elsewhere.*

**A note is not regeneration-grade until its sources are hashed and mirrored.** The register seals identity; it preserves nothing. Build `Support Folders/sources/<note_id>/` with `python scripts/source_manifest.py build <note_id> "<source-root>"` while the tree is still where the note found it: one manifest row per file with path, bytes, SHA-256 and a mirror flag, plus the extracted text of every machine-readable source. `check` re-hashes and exits non-zero on drift, so a note whose file changed or vanished is caught before it is read as current. The note states files covered, bytes covered, and which classes did not mirror, with the reason. **A mirror never copies a secret.** When the source tree holds a credential or key file — a passwords note, an environment file, an export carrying account numbers — the mirror pass deposits a second plaintext copy of it in a synced folder, which is worse than the original because the original at least had an owner. Exclude it, record its mirror column as withheld with the reason, and read that file for structure only. If one has already been mirrored, delete the mirrored copy and correct that manifest row in the same pass: a manifest wrongly claiming no mirror is a smaller error than the mirror itself. Cost is small against the note: a 12-folder batch of 481 files and 0.90 GB needs about 99 KB of manifest and roughly 3% of source bytes in mirror text, while two image-only PDFs correctly contribute no mirror at all. The rebuild drill, the five-dimension audit and the per-format extractor table are in `references/regeneration-grade-archive.md`.

**Run `source_register.py scan` with a Python that has `cryptography`** (`C:/MITRA/venv314/Scripts/python.exe`); the default `python` exits with "the cryptography package is required". After the gates pass, move the scaffolded note from the `Final Notes/` root into its shelf, add its purpose and tags to `Support Folders/index/ledger_meta.json`, run `update_ledger.py`, and read the note's own row in `LEDGER.csv`.

**The register and the key.** Registers live in the knowledge base at `0.  AP Knowledge Base/Support Folders/registers/<note_id>.sources.json`, one per note, inside the brain folder but out of the reading path. The key lives outside every synced tree at `C:/MITRA/vault/keys/sources.key` (override `MITRA_KEY_SOURCES`), because a key stored beside the ciphertext protects nothing; override the register folder with `MITRA_VAULT_SOURCES`. Commands: `python scripts/source_register.py init | add | token | tokens | list | resolve | reveal | scan | selftest`. Register each source at the moment it is read, with what it supported and why it is sensitive — deferring that step is what brings the sanitising pass back.

**`init` first, then recover the tokens you actually got.** `add` refuses a note id with no register (`no register for '<id>'`), so `init <note_id>` runs once per note before any `add`. Tokens are not stored in the register JSON: `tokens <note_id>` prints one line per source (`{{P:XXXXXXXX}}  SRC-3  [P] name`), while the JSON holds `id` → `ref`. Read both, map the SRC id to the `--ref` you registered, and substitute that token for the `{{P:<ref>}}` placeholder in the note. A note left holding its placeholders resolves to nothing and reads as sealed when it is not.

**Register the path as `--ref` and the code as `--name`.** `add` hashes a file that exists at the path it is given, so the path in `--ref` is what buys an entry both a SHA-256 and a locator; an entry registered with a neutral code as its `--ref` records neither, and a corpus built that way ends up mostly unhashed and unfindable — 35 of 232 sources in one audit, 15%, with the other 85% carrying a description and nothing a later reader could verify or find. Pass the real path in `--ref`, keep `--name` for the short handle, and put the prose in `--what`.

**Name each entry with a neutral handle.** `--name P01`, `--name S01`, and put the description in `--what`. `scan` tokenises the name field, so a descriptive name such as "essay, 1,702 words" turns `essay` and `words` into leak patterns against every sentence in the note that uses them, and the real findings disappear under hundreds of false ones. **Keep the handle to four characters or fewer, with no token of five or more** (`ops-x1`, `act-x2`, `ds-x3`). The tokeniser matches any name token of five characters or longer, case-insensitively, so even a short semantic word collides with ordinary prose: a register entry named `handover-pack` flags every sentence containing "handover", and one named `links` flags every mention of links. Rename the entry and re-run `scan` the moment a finding looks like an ordinary English word — a register name is the most common cause of a false leak, and it is the register that is wrong, not the note. A URL slug is the worst offender: naming an entry `opencode-skills-docs` turns `opencode`, `skills` and `docs` into leak patterns and reports dozens of findings in a note that carries no identity at all. **A delegated note never mints its own reference:** the worker leaves one fixed sentence saying the identity is sealed and the reference is inserted at registration, and the parent registers, mints and inserts it. A self-minted token reads as sealed and resolves to nothing. Copying the key to another machine is Anirudh's decision, never a quiet sync.

**The resolution promise.** When Anirudh asks where something came from, `reveal` the note (or `resolve` one entry) and answer him in session with the name, path, version and what the source supported. That answer is for him. It never goes into a note, a mail, or a message to anyone else.

**The two gates, before any note leaves:**

```bash
python scripts/source_register.py scan <note_id> <note.md>   # plaintext identity, unresolved references
python scripts/audit_note_invariants.py <note.md> --share     # S1 identifying artefacts, S2 provenance, S3 clean appendix
python scripts/source_register.py selftest                   # key, round trip, tamper, wrong-note
```

A note that fails either gate is not sendable. Fix the note; do not trim the gate.

**The leak gate's most common hit is the structural dump inside the fence.** A counted tree, a folder census or a per-file table pastes file names straight into the body, and `scan` reports each one as an identifying artefact even though the numbers around it are exactly what the section needed. Keep the dump and replace the names with the labels the coverage map already assigns (`F1`, `F2`, `A5`), so the counts survive and the identity does not. Build the fence that way in the first draft; retrofitting it costs a whole-file pass.

**A per-file manifest in a note obeys the same rule.** The regeneration-grade manifest belongs in the note as three columns and no more: a neutral handle that matches the coverage map, the byte count, and the **first sixteen characters** of the hash. `scan` matches file names with extensions and full 64-character digests, so a table carrying either fails the gate, while a truncated hash is not an identity and passes. That includes the manifest's own file name: the string `MANIFEST.csv` is a name with an extension and trips the scan wherever it appears, so describe it in prose ("a per-file manifest over all 102 files") and keep the path in the register. State beside the table that the handle resolves to a path only through the register — that sentence is what makes a manifest readable and unshareable at the same time.

**The scan only knows what the register names.** It matches registered identities plus obvious shapes — file names with extensions, paths, URLs, hashes — so a vendor, model family, product or client name written in prose passes a clean scan and still breaks the standard above. Neutralise those while drafting: name the class instead ("the baseline reports", "the smaller family", "the two dated sizes") and keep the register for what genuinely needs to resolve. A note that reads as a vendor comparison is also the wrong note, because the measurement is about the material, not the product.

**A note whose subject is its identity.** File inventories, path differentials and audits of a named service carry identity as content, so sealing it would delete the evidence the note exists to hold. Such a note declares `share: internal-only` in its frontmatter with a one-line reason, and the share gate reports it as internal instead of passing it silently — so a batch figure reads "18 share-ready, 3 internal-only, 0 unexplained" rather than claiming every note is sendable. Adding that declaration is Anirudh's decision, never a convenience: offer the sealed twin at the same time (identity moved to the register, a redacted copy beside it).

**A persuasion or career pack (resume, pitch, interview scripts, sponsor note) is explained, tested for internal consistency, and stripped of identity.** Name people by role (the candidate, the sponsor, the evaluator, the recruiter), name employers and clients by class, and drop phone, email and profile links, counting them instead. Then cross-check the parts against each other, because the defects live in the seams: re-add the resume's dated intervals to test its stated years of experience (spans, gaps and the "present" anchor, labelled assumed), compare the target title in the strategy file with the designation demanded in the sequence, and check that scenario numbers and topics cited in one file match the file they cite. Every self-reported metric is `[observed]` as a claim with evidence `[unknown]`; guarantees are `[speculative]`. Offer repairs as small edits and label any owners or dates as proposals.

**A readiness or coaching guide built from such a pack is a briefing, not an Eichan note, and carries no source call-outs.** It is written for the candidate to rehearse from, so file it in the artefacts folder (dated name), do not scaffold or seal it, and say so in the reply. Read every sibling file first, because the reasons behind the pack's choices and the facts that settle its defects (an omitted early role, the evaluator's habits) sit in the parts not asked about. State facts, habits and rules as plain statements: never write "the transcript says", "file 02", "the pack", "the later guide", "the call" or "her own words" anywhere in it, including headers and tables (a discrepancy column reads "one version says X; another says Y"). Leave out the evaluator's remarks about named colleagues, leaders' politics at the candidate's employer and the sponsor's personal events: keep the behaviour pattern, drop the people and the incident. Mark facts only the candidate can supply `[confirm]` and illustrations you built `constructed`. After writing, grep the file for `pack|file|transcript|dossier|meeting|recorded|summaris` and fix each hit that is an attribution, because a source call-out is the first thing the owner strips.

**A source may hold other people's identity, and the note may not.** When the pointer is an onboarding pack, a claim form, a medical record or an HR export, the personal identifiers inside it — national and tax numbers, bank and branch codes, family names and phone numbers, dates of birth, addresses, health and religious declarations — never enter the note in any form, not even as an illustration of what is exposed. Archive the classes, the counts, the structure and the risk instead: which identifier classes the document collects, how many fields and uploads, what protects them, and what a leak of that artefact would cost. Declare `share: internal-only` and say in the verdict that the note is value-free by design, so a reader never mistakes the note's safety for the source's. Write the declaration as a plain line — `Share: internal-only` at the start of a line — because the gate matches `^share:` and a bolded label reads as no declaration at all.

---

## 14. Observations and the Refinement Loop

Refinement is driven by what was noticed while working, not by preference. Two files carry it, both in the knowledge base:

- `Support Folders/logs/observations.jsonl` — append-only, one entry per thing noticed: a pattern that keeps recurring, a failure, a correction from Anirudh, a gate result worth remembering. Written with `python scripts/observe.py add "..." --kind pattern|failure|preference|gate|cost --area skill|output|gate|estate|process [--evidence "what showed it"]`, and rendered to `logs/OBSERVATIONS.md` beside it.
- `Support Folders/index/REFINEMENTS.md` — generated by `python scripts/skill_review.py`, which reads the log plus the notes as they actually are (audit pass rate, unbound scaffolds, notes with no reference, notes citing references with no register, stale log) and emits ranked proposals: trigger, change, expected effect, how to measure, effort. It applies nothing.

Four rules:

1. **Log an observation at the end of any task that produced a note, a gate result or a correction.** One line, with the evidence that showed it. A task with nothing noticed is a task that taught nothing.
2. **Never edit an observation.** Supersede it with a later one that names it, so the log keeps the history of the belief.
3. **When Anirudh asks for updates, for what changed, or for how to make this more capable:** run `skill_review.py`, answer with the state numbers first and then the top proposals, and say which are cheap. Do not answer that question from recollection when the log can answer it.
4. **A proposal becomes a rule only after it is measured on the corpus and he approves it.** No unattended promotion, no gate loosened to make a number look better.

Auditing an existing corpus rather than one new note: report the pass ratio and name the invariants each failure lacks. A note written before the doctrine existed is a retrofit candidate, not evidence that the checker is miscalibrated.

---

## 15. Rewriting a Legacy Note Into the Standard

Use when an existing note predates the standard and must become self-sustaining. Writing a fresh note uses the scaffolder (§8 step 1); this is the retrofit path. Full procedure: `references/rewriting-legacy-notes.md`.

1. **Back up first** — copy every target into `Support Folders/_pre-rewrite/` with its relative path, before touching one.
2. **One exemplar to completion**, passing both gates, before any bulk work or delegation.
3. **Rewrite in place; rename only deliberately.** A note's identity is its `**Note id:**` line, not its filename: registers are named from that id and sealed tokens bind to it, so renaming the file is safe while the id line stays put, and changing the id invalidates every token in the note. When the owner asks for house naming, rename in one pass to `<ISO date>-<Subject>.md`, verify each file's sha256 is unchanged, and resolve one reference afterwards to prove nothing was orphaned.
4. **`scripts/rewrite_check.py <original> <rewrite>`** — no lost number, no introduced number, no block quote, no identity leak, no thinning below 60% of the original; then the audit.
5. **Regenerate the index and log an observation** about what the batch taught.

Dates, month-day phrases, numbered headings, long digit ids, and numbers inside a section labelled as a worked or constructed example are treated as locators or constructions, not losses — that allowance is deliberate, because sealing a date is the standard working. A child agent's rewrite report is a self-report: re-run the checker and the auditor yourself on every returned file.


