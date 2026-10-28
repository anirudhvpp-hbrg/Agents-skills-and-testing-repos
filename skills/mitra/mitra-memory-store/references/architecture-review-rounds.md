# Answering an external architect's spec or review

Use this when the user pastes a reviewer's memory or brain design and asks whether you agree, what you think, or whether it is ready to freeze. Typical inputs: KEEL-style specs, a "response to the review", an adversarial review with scores, or a capability-audit paste block.

## Procedure

1. **Verify every factual claim against the live fork before answering.**
   - Check the code (`plugins/mitra/memory.py`, `agent/memory_context.py`, the hooks), the DB counts and the config.
   - Reviewers import context they cannot see: ledgers and write-path counts from the older MITRA v4 product, OMP as the harness, a model lock that no longer exists.
   - List each mismatch as a numbered correction, with the evidence.
2. **Look up any decision the spec leans on, verbatim, with its pointer.**
   - Query `core/memories` for the phrase and open the source the row cites (the Anirudh Model `07-DECISIONS.md`). Quote the source.
   - Note when an unsourced memory row paraphrases it differently. A wrong premise ("thin layer on OMP" against "the existing harness") spreads through every later round if nobody checks.
3. **Measure the data a proposed engine would run on before designing it.**
   - For elevation, consolidation or clustering over "all N memories", first count by `scope`, by length (<120 chars), by table-row shape (text starting `|`), by subject null, and by exact duplicates.
   - Usually most rows are imported fragments and only a small share is real knowledge.
   - Design the pipeline to give every row a status first and to elevate only the real candidates. Otherwise noise becomes confident heuristics.
4. **Separate the concerns before critiquing.**
   - The four concerns: brain (data model, rules, turn), interaction (verbs, rendering, verifier), sync (transport), deployment (processes, devices).
   - Most dilution comes from re-arguing sync and deployment inside the brain document.
5. **Check each new version for regressions.**
   - Rewrites quietly bring back items that were already removed: mandatory taxonomies, auto-promotion, a turn with no retrieval step, self-proposing engines.
   - Compare against the last agreed list and name each one that came back.
6. **Answer in the user's shape.**
   - Verdict first, then numbered fixes, each one a line or two with its reason.
   - Then what holds as written, then where you disagree with the reviewer, then the decisions that are his.
   - End with what you will do on "go".
   - Nothing in code or data changes until he says go. Spec edits he asked for are fine.
7. **Freeze the core, keep the contract open.**
   - On approval, write the spec to `Infrastructure Diagnostics\Brain Spec\`. Tag every claim as measured, owner rule, proposed or unverified, and record a memory pointer.
   - The structural core stays frozen. Freezing the whole implementation contract invites a "reject the freeze" review. Survivability and engine details stay amendable on measured results.
8. **Reconcile against his own earlier memory designs, not only the reviewer's.**
   - Before calling a version complete, search memory and the brain folder for the architectures he wrote himself: the INTERNALIZE protocol, the Holistic Mind layers, the Cognitive-OS review and Memory Engine 2.0.
   - Check that every capability he asked for has a home: a typed relational graph, a reflective lesson/improvement ledger, a source/file register with a sensitivity class, as-of temporal queries, and replay against past cases before promotion.
   - Simplification rounds drop exactly these silently, which is how the result stops being the design he asked for.
   - Also list the lines in his older documents and skills that the new design now contradicts (e.g. a single-writer service after he rejected the hub). Propose fixing them too, or the next run of that skill rebuilds the rejected design.
9. **Amend in place, then sweep the cross-references.**
   - A new part usually contradicts lines elsewhere: the failure table, the write path, the invariants list, the version header.
   - Grep the doc for every section the new part cites, and fix those sentences.
   - Re-check the new text against the existing invariants. Example: "calibrate on the probe set" breaks "probes are never used to tune". Use a separate calibration set.

10. **Run the knowledge-first check on every design: where does content actually get created?**
   - The failure: each record holds text, but knowledge only enters through a gated promotion step that rarely runs, and everything else routes onward. Cards point to facts, relations point to entities, registers point to files. That is a pointer-brain, and the owner rejects it on sight.
   - Test each knowledge record by hiding its `source`. It must still read as complete, usable knowledge.
   - Name the path that writes content *now*. Deterministic extraction from already-structured sources needs no model: the schema fields in Meeting Intelligence notes, the decisions file in the Anirudh Model, the curated notes.
   - A lookup must end in content or an explicit UNRESOLVED within a few hops. On a miss, fall back to a quoted, labelled library passage, never to another index.
   - Generated entity pages with "No summary yet" plus co-mention links are the anti-pattern. A category card has to answer "what is this?" in a paragraph.
11. **Evaluate a pasted theory spec item by item, then fold it in.**
   - Cognitive-science-style specs (categorisation layers, memory primitives) are written for systems that learn weights.
   - Sort every item into three groups: already covered (name the section), adopt (small, deterministic, no new process), reject or defer (built for a learning system or an unattended process).
   - Reject unattended category formation, statistical splits, vector-plus-decoder prototypes, hyperdimensional binding and item-count caps. The owner prefers budgets to caps and approval to auto-promotion.
   - Adopted items go into the existing spec as a new lettered part with invariant numbers and gate tests. Never start a new document; a fourth parallel spec is the "running in circles" pattern.

## Recurring review defects (check every round)

- **Invented thresholds and taxonomies** (≥3 observations, 70% over 20 cases, ten types, mandatory lenses).
  - Cut them to what evidence supports.
  - Each new type or threshold gets a trigger: "add when a probe fails without it".
  - User-requested categories (heuristic, mental model, thought process) become `form` values inside existing types, not new stores.
- **Background model work.**
  - Anything per-turn or nightly that needs a model collides with the standing rule that background roles never run on metered or quota-capped models.
  - Check that a local model actually exists before accepting "local model per turn".
  - Sampling lowers the volume, not the category, so a cloud exception needs his written approval.
- **Gates the harness cannot enforce.** A verifier exposed as a tool can be skipped, and `on_turn_complete` runs after the reply. Reclassify such gates as labelers.
- **Metrics that reward the failure.**
  - Volume-based extraction rewards corpus dumping, so measure precision instead.
  - A learning-rate slope on fewer than ~100 probes is noise.
  - A 3-day canary only catches large regressions.
  - A one-loop-in-canary rule combined with 14-day canaries makes "two changes per week" impossible.
  - Compression ratio is only valid paired with answer retention (QR) and zero critical-fact loss.
- **Overclaimed meta-findings.**
  - One model reviewing one document is not a critic structure, and "survived two adversarial teams" cannot be checked. Strike such lines.
  - Reviewer scores ("5/10 multi-device") are opinions. Treat them as tests to pass, not as measurements.
- **Promises of zero loss.** "Nothing is lost if X goes down" is always false for some window. Replace it with RPO/RTO per scenario.
- **One tier for two questions.** "E1 beats everything" lets an old owner belief defeat a newer signed document.
  - Split authority (what to do) from evidence (what is true).
  - When the split lands, change three places together: the event schema (add `authority`), the tier table (E1 = primary record, not "the owner said it"), and the conflict rules (classify the question first). Any one left on the old definition makes the worked examples resolve wrong.
- **Recovery that depends on the thing that failed.**
  - A hash chain detects damage but restores nothing. A synced deletion reaches every Dropbox copy. A session-end snapshot never runs after a crash.
  - Require a copy outside Dropbox, a manifest, a delete-less credential for the cold store, and a snapshot trigger on age.
  - Do not retire an old backup until a rebuild drill passes.
- **Wall-clock ordering.** Replay ordered by `wall_time` is not deterministic across devices. Use a Lamport counter plus device and seq, and test with shuffled delivery.
- **Amendments to owner rules hidden in a fix.** For example, true erasure contradicts "nothing is deleted". Write it as a proposal that needs his ruling, never adopt it silently.
- **The single point of failure.**
  - He rejects designs that hinge on any one device. A single hub writer is out.
  - One writer per file (per-device logs) is the answer, not multi-master merging of mutable state.
- **Sync by scheduler.**
  - He rejects cron jobs, pollers and watchdogs for syncing.
  - The answer is use-triggered work inside MITRA (apply at turn start, write at write time) on top of the sync client that already runs, retiring existing jobs where possible.
- **Re-attribution at the sync boundary.** Any phrase like "apply it as if the user typed it" upgrades an assistant's E4 into the owner's E1. Events must keep their author, device, source and tier.
- **Diagnostics in the replicated record.** Logging every retrieval and drop into the synced LOG multiplies writes across devices. Keep diagnostics in a local diag store.
- **Places that fit nowhere.** The always-loaded profile, the client wall and the conflict rules tend to fall out of every "four places" draft. They are brain rules or views, and must be named in the brain document.
- **Scheduled work hiding in deployment.** "Nightly snapshot" quietly reintroduces a scheduler. Trigger it at session end and on age at turn start instead.
