---
name: repo-capability-docs
description: "Use when a repo must be documented so it can be reproduced, specified deeply enough to rebuild without the source, or scored for how much of its capability a document actually covers. One file, census, mechanism depth, coverage meter, two gates."
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  mitra:
    source: 'session 2026-10-23, Anirudh: "documentation should reach the right level of depth so that the entire capability of the repository can be reproduced"'
    kind: procedure
    risk: R1
  hermes:
    tags: [documentation, repository, codebase, reproducibility, mechanism, provenance]
    related_skills: [codebase-inspection, reverse-engineering-analyze, skill-creator, eichan, prove-gate-first]
---

# Repository capability documentation

Documentation of a repo is deep enough only when a competent stranger, given the doc set and the repo,
can do five things without asking anyone:

1. install and run it, or state precisely why it cannot be run here;
2. predict what it will do on an input it has never seen;
3. re-implement the core mechanism from the description, without reading the original;
4. run its tests, or name the test command that exists and why it was not run;
5. state where it breaks, degrades, and does not apply.

Anything short of those five is description, not documentation. Length is not the target; transfer is.

## When to use

- "document this repo / codebase", "write docs so someone can rebuild this", "what does this project do".
- "what % of this repo is documented", "how much of the capability is covered", "can we reach 80%" — the coverage
  table and `scripts/capability_coverage.py`, in either mode.
- Before vendoring, forking, retiring, or re-implementing a repository.
- Not for: a LOC or language census (use `codebase-inspection`), a shipped binary or APK
  (`reverse-engineering-analyze`), or one document's argument (`eichan` pointer deconstruction).

## Two modes

| Mode | Trigger | Output | Gate |
|---|---|---|---|
| **A — capability note** | "document this repo", "what does it do", "can it be rebuilt" | seven sections, contract + mechanism depth | `scripts/doc_gate.py` |
| **B — deep specification** | "specification", "implement from this", "build it without the repo", "deepest self-sufficient document", "callable surface", "state machines" | thirteen sections, every mechanism to Level 5 (acceptance) and Level 6 (edge cases), plus the function layer | `scripts/spec_gate.py` (11 gates) |

Mode A answers *what it is and how it works*. Mode B answers *build it, and know when your build is wrong*. Run A
first — B consumes A as its baseline and re-verifies every claim in it. The full B protocol — source-access branch,
four evidence labels, the thirteen sections, the §F function layer, the depth ladder, the thirteen areas that must be
enumerated, the work queue, the drift report, R1–R8, the eleven gates and the blind-run — is
`references/spec-deep-protocol-v2.md`.


## Procedure

### 0. Inventory before reading a line of code

```bash
python <skill>/scripts/repo_inventory.py <repo> --json <out>/inventory.json
```

It reports git HEAD/branch/remote/dirty count, file census with vendor dirs skipped, languages and LOC,
source modules, tests, config files, entry points (including `[project.entry-points]` groups), docs present,
largest files, deepest path, and secret-shaped filenames **by name only, never opened**.
Record its output as `inventory.json` while you work: it is the census the gate re-checks against. Delete it
once the gate passes — the census belongs inside the document's Evidence section, not beside it.

Rules that keep this honest:
- A file count is not a capability count. Never infer purpose from size.
- If the walk is truncated or a subtree is skipped, say so in the Evidence section with the reason.
- A repo with no tests is a finding, not an omission: write "no test suite" and say what verification is possible instead.
- An archive (zip/tarball) carries no git metadata: record the archive's sha256 as the revision the document
describes, and say plainly that no commit, branch or dirty-state claim is possible.

### 1. Read in three passes, not one

- **Shape** — tree, packaging, entry points, config keys, CI, README/INSTALL claims.
- **Behaviour** — the modules on the main path: what enters, what is transformed, what state is written.
- **Contracts** — schemas, error model, thresholds, defaults, permission and side-effect class.

Budget rule: read the module docstrings and signatures of every module first (cheap, high signal), then
read fully only the modules on the main path. Name what you did not read in the Evidence section.

**Tier L (thousands of files): read subtrees in parallel, then verify.** One reader per area — execution core,
server and persistence, governance, CLI surface, clients, tests and CI — each returning: a mechanism paragraph,
a module map, 10–14 anchored facts (`claim - path:line`), invariants and parameters, and an explicit NOT READ
list. Then spot-check anchors yourself with a grep before they enter the document: a child's summary is a
self-report, and an invented `file:line` survives review only until someone greps it. Write the census and
the section skeletons from the inventory while the readers run; do not idle waiting for them.

### 1b. Extract, never infer — the rule that decides whether the document is true

A document written from a shallow pass reads fluently and is wrong in facts. These six rules are what separates a
specification from a plausible essay:

- **Generate every table by script.** Env keys, DDL, signatures, event classes, route groups: parse the tree and emit
the table, quoting the source line. Hand transcription is where plausible-but-wrong names enter, and a scripted table
can be re-run when the source moves.
- **Never infer a wire string, status code, credential header, phase name, enum member or default.** Read it from the
module that defines it and quote the constant with its anchor. A specification reads as authoritative, so one invented
name is worse than a stated `UNKNOWN`: the builder implements it faithfully and fails somewhere unrelated, and the
review that would catch it is the review nobody runs.
- **Fan out deep extraction per mechanism before drafting prose.** One reader per mechanism group or contract area,
each returning anchored facts and an explicit NOT-READ list. Then check the draft against that extraction — never let
a fluent draft decide what gets verified, because the draft will only be checked against what it already says.
- **Count the way the code reads, not the way the text looks.** Keys read through a helper (`_env_int("X")`) or
through a constant (`environ.get(CONST)`) are real keys a literal `os.environ` sweep misses; on one repo that was
183 + 13 + 109 keys against a literal-only 178. The same applies to routes behind a prefix and modules resolved by
an alias table.
- **Anchor what can be anchored, label the rest.** A directory or walk measurement has no single file to point at:
write `measured: <method>` and keep `READ`/`RAN` for facts with a file. A forced anchor is a false audit trail and
worse than an honest method label.
- **Report table completeness as a fraction.** If a generated table holds fewer rows than the count it claims, state
rows against total and why. Never round a 299-row table into a 304-key claim.

### 2. Nine-dimension ledger, per capability

| Dimension | Question | Product |
|---|---|---|
| WHAT | what capability and outcome exists | outcome contract |
| WHY | which problem and trade-off justify it | purpose, counterfactual |
| HOW | inputs, transforms, dependency order | executable procedure |
| ORIGIN | source/version, observed design decisions | provenance |
| HOW MUCH | thresholds, quantities, limits | parameter register |
| MECHANICS | what behaviour produces the output | mechanism graph |
| RULES | invariants, prohibitions, permissions | guardrails |
| RELEVANCE | where it transfers, where not | applicability matrix |
| VALIDATION | what proves acceptable operation | tests, failure boundary |

An empty dimension is written as `UNKNOWN` with what would settle it. It is never left blank and never filled
with a plausible guess.

### 3. Mechanism graph, anchored

For each capability write the chain `input -> operation -> intermediate state -> output -> outcome`, and put a
`file.py:line` anchor on every link. Distinguish descriptive mechanics from normative rules. If a step is
reconstructed from behaviour rather than stated in the source, label it `INFERRED`.

**Re-derive every anchor, do not inherit it.** A reader's line number drifts by a few lines even when its claim
is true, so treat `file:line` from any source other than your own grep as a candidate: search the file for the
symbol, cite the line you found, and keep the claim. Before the gate, resolve the whole set:

```bash
python <skill>/scripts/check_anchors.py --repo <repo> --doc <the .md file>
```

It reports every anchor whose file is missing or whose line is past the end, and prints the text of each
resolved line so a wrong-but-real anchor is visible by reading rather than assumed correct.

### 4. Classify every element

- **Invariant** — must stay stable or the capability changes.
- **Parameter** — adjustable without changing identity.
- **Adapter** — environment-specific implementation.
- **Incidental** — presentation with no evidenced causal role.

A component that appears in a working repo is not proven necessary. Without an ablation, write
`CAUSAL_NECESSITY_UNTESTED`, not "essential".

### 5. Write one markdown file

Everything goes in **one** `.md` file, in seven sections, in this order:

| Section | Holds |
|---|---|
| `## 0 — Orientation` | what it is, verified state (commit, date, what was and was not executed), the five reproducibility questions, and a map of the rest |
| `## 1 — Architecture` | module map, data flow, load-time vs call-time, where state lives |
| `## 2 — Capabilities` | one subsection per capability, nine dimensions each, anchored mechanism graph |
| `## 3 — Contracts` | entry points, schemas, config and env keys with defaults, error model, side effects, revert |
| `## 4 — Operations` | install, run, test, recover — real commands, `NOT_RUN` where not executed |
| `## 5 — Evidence` | census, gate output verbatim, claim ledger, what was read fully vs skimmed, contradictions, licence, unknowns |
| `## 6 — Reproduce` | numbered rebuild path with acceptance checks, minimum viable mechanism, regression corpus, ablation plan, failure boundary |

**No length limit.** Depth is the target: a 6,000-file repo produces a long document, and that is correct. Do not
compress by dropping anchors, and do not pad by restating the README. Sections, contents and depth tiers:
`references/doc-set-spec.md`.


### 6. Gate it, fail closed

```bash
python <skill>/scripts/doc_gate.py --repo <repo> --docs <the .md file> --inventory <inventory.json>
```

Accepts either one markdown file or a directory of them, so it works for the single-file deliverable and for
legacy sets. Eight gates: required sections, every module named (or, above 200 modules, every source directory
named), every executable entry point named, every config/env key covered or explicitly excluded, runnable
install and test commands in the Operations section, every UNKNOWN actionable, reproduce path with numbered
steps and anchors, every OBSERVED claim anchored on its own line. **8/8 or the doc is not delivered.** Record
the gate output verbatim in the Evidence section, then delete `inventory.json`.

The contract gates must be scoped to what ships. G4 scans environment reads in product source trees only
(`omnigent/`, `sdks/`, `integrations/` in that repo's case); scanning tests, CI and vendor trees inflates the
list with test-only names and lint codes until no honest document can satisfy it. Generate the document's
env-key appendix from the same scan the gate runs, and list the exceptions explicitly, so the contract and the
check cannot drift apart. When G2 is claimed at directory granularity, append a machine-generated inventory of
every source directory with its module count — a coverage claim that is not enumerable is not checkable.

### 7. Deposit

One file, to the **Output location** below and nowhere else: `Technical Plugin Notes`, undated, named
`<Repository> - Capability Replication Specification.md`. `inventory.json`, part files and helper scripts stay in a
scratch tree while you work and are removed after the gate passes (the census lives inside the document, so the
sidecar is scaffolding). Do not also drop a dated copy in `Downloads/Mitra Artifacts`: two homes split the set and
the next session deposits into whichever it finds first. If an earlier repo-doc exists elsewhere from a previous
run, that is history, not a convention to continue.
Once the document is final, remove everything you created to make it —
extraction tree, inventory, helper scripts, cut-down copies — and leave only the document; the source archive the
owner supplied stays untouched. Never edit the repo's own README, code or config as part of documenting it unless asked;
documentation is an addition to the estate, not a rewrite of the subject.

**A revision supersedes without overwriting.** Write the new version beside the old, with a version marker in the
filename, and leave the earlier file in place: the earlier delivery is the evidence the drift report is built from
and the owner compares the two. Overwriting erases the only record of what the second pass corrected.

## Procedure — mode B (deep specification)

Mode B writes a thirteen-section file to a different standard. The protocol is
`references/spec-deep-protocol-v2.md`; the short form:

1. **Branch and re-verify.** Declare source-access branch A (with hash) or B in `§0`, then treat every baseline claim as
   a hypothesis: correct it, relabel it, or confirm it with an anchor. Keep a changelog.
2. **Enumerate and build the function layer.** Every group becomes a list, every summary a table; callable tables, field
   tables, state machines, pseudocode, configuration resolution and the public-vs-internal boundary (§F).
3. **Depth, then self-sufficiency.** Each mechanism to L5/L6, then passes for R1–R8, the drift report (one verdict per
   row), the completeness matrix and the blind regeneration dry-run, closing every gap it finds.
4. **Gate, and prove the gate can fail.**

```bash
python <skill>/scripts/spec_gate.py --doc <the file> [--env-count <n>] [--min-matrix-rows <n>]
python <skill>/tests/calibrate_spec_gate.py
```

Better, let `scripts/assemble_spec.py` do the whole loop: it concatenates numbered part files, runs the gate on the
real text, runs it again with one mechanism removed, and embeds both outputs verbatim at `{{GATE_OUTPUT}}` and
`{{DELETION_OUTPUT}}` — so the gate evidence in the document is produced by the gate rather than typed beside it.

```bash
python <skill>/scripts/assemble_spec.py --parts _docs/<repo> --out _docs/out-<repo>.md \
    --env-count 24 --min-matrix-rows 12 --min-mechanisms 9 \
    --delete-mechanism "### C3 Rollout collection"
```

Name parts `01_a.md`, `02_b.md`, …: `a.md`/`b.md` sorts correctly for two parts and stops doing so at three, and the
failure surfaces as "deletion heading not found" rather than as a sort problem.

**A batch of repos is one pipeline, not N runs.** Extract every archive under a single short staging root
(`C:\mhx\<repo>`, inside the zip's own wrapper directory), hash them all into one `_sha.json` manifest before writing
a line, run the inventory and the generated-facts extractor over the whole set, then write and assemble one
document per repo through the same assembler with per-repo thresholds. Record each repo's gate count and coverage
number as you go; a batch's delivery note is those two columns, re-run at the end rather than quoted from the run.

**Scale the two thresholds to the subject.** The defaults (181 env rows, 20 matrix rows) assume a large product; a
plugin with three environment keys cannot satisfy them and a 7-file repo has 13 areas, not 20. Pass the subject's own
counts (`--env-count 3 --min-matrix-rows 6`) and say in the delivery note that the thresholds were scaled, so a later
reader does not mistake a lowered bar for a weaker document.

Deposit by the rule in **Output location** — one undated file per repository, one home, no copies. A mode-B document
that fails a gate is not delivered; if a gap cannot be closed, it goes into the UNKNOWN table with its probe and the
gate report says so.

## Definition of done (mode B)

A reader with the document, no source and no network can do the subject's own central tasks — stand up its services,
exercise its core call path through every verdict or branch it has, run its regression corpus, and know from the
document alone when their implementation is wrong. Name those tasks in §0 as the five reproducibility questions
answered concretely, not generically. The completeness matrix, all eleven gates, the drift report and the blind-run
gap count are the evidence. If any of the four is missing, it is not done, and the document says so.


## Coverage — measured, per capability

"How much of this is documented" is answered at capability level, never at file level. A file or directory
percentage is a secondary denominator: it moves with how much UI, vendor and deployment code the repo carries and
says nothing about whether a team could rebuild the thing.

Maintain a coverage table in `§0` of the document, one row per capability, with a level:

| Level | Meaning |
|---|---|
| `BUILDABLE` | specified to L5 with an acceptance test — a stranger can rebuild it and prove the build |
| `CONTRACT` | interface, names and limits known; implementation not derivable |
| `ABSENT` | not in the document |

```bash
python <skill>/scripts/capability_coverage.py --doc <the .md file> --section 0
```

It prints counts per level, the buildable-or-contract share and the weighted score (BUILDABLE 2, CONTRACT 1,
ABSENT 0). Report the capability figure first and label any file, directory or API-operation percentage as a
different denominator when it is offered at all.

**The house bar is 80% of the inventory at `BUILDABLE`.** A delivery short of it is reported as short, with the
remaining rows named and the reason each is short (undocumentable internals such as closed vendor CLIs, genuinely
out of scope, or not yet extracted). Never reclassify a row to reach the number: a `CONTRACT` row relabelled
`BUILDABLE` is the exact failure the coverage table exists to prevent. Two tables, two jobs — `§11`'s matrix covers
inventory *areas* (100% classified), the coverage table covers *capabilities* (how much a rebuild gets).

### Raising coverage to the bar

A first pass lands near a third `BUILDABLE`; the rest are real work, not relabelling. The loop that moves them:

1. **Measure and name the short rows.** Run the meter, then list the `CONTRACT` and `ABSENT` rows as the work queue.
2. **One deep reader per short area, in parallel.** Six areas is a good batch; each gets an explicit scope (directories
   and symbols), the evidence rules of 1b, and the same output contract: tables of constants, state transitions, error
   strings verbatim, per-behaviour acceptance tests, and a NOT-READ list. Give the reader the repo path as a native
   path and tell it not to modify the tree.
3. **Write new mechanisms, not longer old ones.** Each returned area becomes its own `### Cn` at L5/L6, appended after
   the last id so the sequence stays contiguous. Never silently widen an existing mechanism: its acceptance test then
   covers behaviour nobody re-checked.
4. **Re-run gate, meter and deletion test on the new document.** The gate count and the coverage number move together;
   a coverage claim that rose while the gate count did not is a claim the gate is not measuring.
5. **Report the measured number, whatever it is.** State the denominator (capabilities), the level counts, and which
   rows remain short. The owner asked for a percentage, not a promise.

The ceiling is real and worth naming up front: closed vendor binaries and remote service semantics cannot be
specified from source, so a repo wrapping twelve CLIs tops out below 100% and a document that claims otherwise is
counting something it does not have.

## Depth is measured, not asserted

A document is deep enough when `scripts/capability_coverage.py --doc <file> --section 0` reports **80% or more
BUILDABLE**, and no capability is ABSENT except one external to the repository (a hosted service, a vendor binary)
or one never read. Line count is not a depth measure: a 700-line specification of a 635-line plugin outscored a
2,600-line one on this metric. When the meter reports under 80%, the fix is more source extraction and more
mechanisms — never reclassifying contract-only areas as specified.

## Output location

One Markdown file per repository, saved **only** to
`C:\Users\aniru\Dropbox\1. Anirudh Knowledge System\Technical Plugin Notes\`, named
`<Repository> - Capability Replication Specification.md`. No date prefix and no date in the filename; no
companion files, no sidecars, no copies elsewhere. A superseded version is not left beside the current one —
it goes to `Dropbox\1. All Important Docs\to delete\repo-docs-superseded\` with a README saying what replaced it.

## Extending this skill

When the owner hands over a written protocol (a mission, a standard, a house method), encode it in three parts
rather than pasting it into this file:

1. `references/<topic>.md` — the protocol as enforceable rules: ladder levels, enumerated areas,
   self-sufficiency rules, anti-patterns. One file per topic, never one per incident; extend the existing file
   when the topic already has one.
2. `scripts/<name>_gate.py` — the same rules as a fail-closed checker with a numbered gate list, so compliance
   is measured rather than asserted.
3. `tests/<name>_calibration.md` + `tests/calibrate_<name>_gate.py` — a synthetic fixture that passes and a
   mutation harness that proves every gate can fail.

SKILL.md keeps only the always-on rules: when the mode applies, the procedure in order, the gate command, the
pitfalls. Depth that is needed on some runs belongs in `references/`; a checker the agent must run belongs in
`scripts/`; proof that the checker works belongs in `tests/`. If a reference file has grown a table that only
one run needed, move it into the document that run produced, not into a new reference.

**When a protocol is superseded, replace it — never run two in parallel.** Rewrite the reference and its gate in
place, delete the old reference file, and update every path that names it in SKILL.md. Two live protocols with two
gates means the next session picks the wrong one and the older gate "passes" a document the newer standard
rejects.

## Depth tiers

| Tier | Subject | Budget for the doc |
|---|---|---|
| S | under ~2k LOC, single package | every module read; one mechanism graph; ~250 lines total |
| M | ~2k–50k LOC | main path read fully; mechanism graph per public capability; ~600 lines |
| L | over ~50k LOC or monorepo | whole repo in one document, but module coverage is claimed at directory granularity and the core package gets the mechanism depth; name the excluded subtrees and why; never claim line-by-line coverage of what you skimmed |

## Evidence labels

`OBSERVED` (read in the source or executed, with an anchor), `INFERRED` (reasoned, with premises),
`UNKNOWN` (not decidable from the repo, with the probe that would settle it). A claim without a label is a
defect; an OBSERVED claim without an anchor fails G8.

## Pitfalls

- **Vendor and generated trees** inflate every count. The inventory skips them; if you cite a number, say
  which tree it came from.
- **A retired repo still documents the mechanism it embodied.** Say it is retired and where it was merged,
  then document the mechanism; do not present retired code as live.
- **Never execute the subject's code** to "see what it does" unless the repo is trusted and disposable.
  Reading, hashing and static inventory cost nothing; running an unknown repo can.
- **Tests that cannot run are still information**: name the command, the blocker, and mark `NOT_RUN`.
- **A line-based gate reads physical lines, not sentences.** Put the label and its probe on the same physical
line (`UNKNOWN; settle by ...`, `OBSERVED - path:line`); wrapping prose across lines silently fails the gate and
looks like a content defect when it is a formatting one.
- **When the gate flags a line that merely names the label vocabulary, fix the gate, not the text.** A sentence
introducing `OBSERVED`/`INFERRED`/`UNKNOWN` as terms is not a claim; exempt those lines explicitly rather than
weakening the wording until the checker is quiet.
- **Do not confuse the README's claims with behaviour.** The README is evidence of intent (`OBSERVED` claim by
  the authors), not evidence of function.
- **A gate that passes everything is decoration.** Prove `doc_gate.py` fails on an empty document and on one
  with a required section deleted before trusting any pass; both runs belong in the delivery note.
- **A depth gate counts mechanisms but does not know which ones.** Deleting a whole mechanism leaves the count and
  every remaining acceptance block intact, so the gate still passes. Require mechanism ids to be contiguous
  (`C1..Cn`, no gap) and run the real deletion before claiming the check works.
- **A corrected document must re-run its own recorded tests.** Character counts, gate lines and deletion-test
  results quoted in the delivery note are claims: re-run them after the edit, or strike them. A stale number in a
  note about rigour is the most expensive kind of wrong.
- **Windows path mechanics cost more time than the reading.** See `references/large-repo-and-platform.md` for
extracting a long-path archive, passing paths to native Python from bash, and what to do when a walk silently
returns nothing.
- **Never answer "how much is documented" with a file percentage.** The owner asks capability coverage; a file count
is a denominator that flatters or damns a repo for reasons unrelated to rebuildability. Keep the coverage table in
`§0`, measure it with `scripts/capability_coverage.py`, and lead with that number (see Coverage).
- **A count you have not swept is a guess.** Environment keys, harness ids, routes and event types are undercounted by
literal-only greps: keys arrive through helpers and constants, harness ids through an alias table, routes through a
prefix. Sweep, state the method beside the number, and reconcile when two sweeps disagree instead of averaging them.
- **A hash you retype is a hash you invented.** Compute every archive hash once into a manifest, paste from the
manifest, then compare the document's hashes as a *set* against the manifest before deposit: a fabricated 64-hex
string is indistinguishable from a real one by eye, and it is the one defect that makes every other fact in the
document suspect. Do it for a batch in one sweep, not per file.
- **Clean up by archiving, not erasing.** An extraction tree runs to thousands of files. Zip it, verify every entry
by sha256 against the source, move the zip to the to-delete shelf, and only then remove the tree — and when the
estate's deletion tool refuses the path or trips `WinError 3` on a deep tree, use the `\\?\` zip-and-rmtree recipe in
`references/large-repo-and-platform.md` instead of reaching for a plain recursive delete.
- **No artificial size caps or truncation budgets.** Never impose an arbitrary byte or character slice cap (e.g. 12k chars or a 20KB file size ceiling). A small utility (3–10 files) naturally yields ~18–20KB, but industrial multi-crate or monorepo codebases (e.g. `Xerj`, `Lilbee`, `Omnigent`) require unconstrained 30KB–150KB+ specifications with complete crate tables, exhaustive callable signatures, and detailed Level 5/6 mechanism analyses.
- **Read the gate's literal vocabulary before writing the section it inspects.** G2 requires the literal word `expected` in every mechanism's L5 acceptance and L6 edge-case block (`The expected result is...`), failing as `acceptance without an expected result` otherwise. G3 bans `etc.`, `such as`, and `and others` globally across every section (including data flow and diagram prose; use `specifically` or `including`). G4 counts loopback URLs (`http://localhost:...`) and `https://github.com` clone URLs as URLs (outside §9; strip the scheme to `localhost:PORT` and use SSH `git@github.com:...`). G5 fails on non-standard anchor extensions (the regex only allows `py|ts|tsx|js|go|rs|java|rb|cs|kt|swift|toml|ini|cfg|json|ya?ml|sh|ps1|md|txt|tex|example`; never anchor directly to `.prisma`, `.html`, or `.mjs`) and fails if `### 9.3 UNKNOWN Table` lacks `probe` on that physical line (name it `### 9.3 Open Items (probe required)`). G7 wants the words *state machine* and *transition* in §4, G10 wants `gaps found: 0` and `unresolved gaps: 0`, and G11 wants a sentence shaped "cannot/unable to … reproduce". Each costs a re-assembly cycle when discovered by failure; the full table is in `references/large-repo-and-platform.md` under the mode-B gate behaviour.
- **Batch pipeline compilation over manual turns.** When documenting a batch of repositories (e.g. 5–30+ archives), do not process them piecemeal across conversational turns. Write a dedicated Python compiler script that walks `_sha.json`, extracts the AST/census, generates the 13 parts, invokes `assemble_spec.py` with calibrated `--env-count`, `--min-matrix-rows`, and `--min-mechanisms` thresholds, and verifies 11/11 gates in one automated pass.
- **A delegated reader's summary is trimmed in transit.** Long extractions come back with head and tail only, and the
full text is written to a path in the footer. Read that file for the omitted middle; do not re-dispatch the reader to
recover what it already produced. Ask for the decisive tables early in the response so the head carries them.
- **Trust the reader's extraction over your own quick parse, then record the delta.** A parallel deep read corrected a
fluent first draft on status codes, a credential header, a phase set, a resume parameter and three counts; the drift
report is where those corrections belong, one row each with the verdict. A first draft is a hypothesis, and the number
of corrections it needs is not evidence of failure — the silence after an unchecked draft is.

## Verification of this skill itself

Mode A: a run is complete when `doc_gate.py` prints 8/8 for the produced document, and when the same gate prints
FAIL for (a) an empty directory and (b) the same document with section 6 removed. Mode B: `spec_gate.py` prints
11/11 for a deep specification, and every one of its eleven checks can be made to fail — run
`tests/calibrate_spec_gate.py`, which mutates the synthetic fixture `tests/spec_gate_calibration.md` once per gate
and asserts that the target gate goes red. All results belong in the delivery note: a gate nobody has seen fail is
not evidence.

The method behind both calibrations lives in the sibling skill `prove-gate-first`: four-sentence discrimination for
a sentence-level check, a one-mutation-per-check sweep for a multi-check gate. This skill ships the concrete
fixtures and harnesses; read that one when a checker of your own needs proving.

Re-run the calibrations **and** the recorded deletion test after any edit to the document itself: a gate result or a
character count quoted from a previous revision is a stale claim, not evidence.
