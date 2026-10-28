# Pointer Deconstruction Standard: Explaining What Any Source Actually Stands For

A **pointer** is any artefact handed over in place of its content: a document, audio file, video, repository,
dataset, webpage, presentation, image set, or anything else a reader cannot absorb without help. A pointer routes;
only content knows. This standard defines how to convert a pointer into a note that carries the content itself.

The output is not a summary and not a review. It is a **self-sustaining explanation of what the pointer stands
for**, written so that a reader meeting the pointer for the first time, with no prior background, understands its
purpose, thesis, scope, claims, evidence, definitions, assumptions, context, dependencies, limitations,
provenance and intended use — and can tell exactly which parts of that understanding are certain, which are
reasoned, and which are missing.

---

## 0. Why this exists: the four failures it removes

| Failure | What it looks like | What this standard does instead |
|---|---|---|
| The summary that assumes | "The brief proposes a three-track programme" with no explanation of what a track is here, who it serves, or what it costs | Defines every term at first use, states the audience, inlines the mechanism |
| The pointer pile | A list of file names, page counts and hashes with no account of what they say | Inlines the substance; the inventory is a spine, never the body |
| The confident gloss | A smooth reading that quietly fills gaps with plausible invention | Marks every gap UNKNOWN / UNVERIFIED and names the probe that would close it |
| The silent skip | Sections 4 through 9 are simply absent from the note, with no signal | Publishes a coverage map that names what was covered, at what depth, and what was not |

The test of the finished note: a competent reader who never opens the pointer can explain the pointer's argument,
its terms, its evidence, its limits and its proper use — and knows precisely what remains unverified.

---

## 1. The four epistemic labels

Every material statement in the note carries one of exactly four labels. No unlabelled claims.

| Label | Meaning | Test before you write it |
|---|---|---|
| **OBSERVED** | Directly present in the pointer: stated, shown, measured, or visible. | Can you point to the exact content that says this, without adding interpretation? |
| **INFERRED** | Your reasoned reading, derived from what is observed. Always states the reasoning step. | Can you name the observed facts and the inference that joins them? |
| **BACKGROUND** | External knowledge the reader needs to understand the pointer, not supplied by the pointer itself. | Is this knowledge from outside the pointer, and does the note say so? |
| **UNKNOWN / UNVERIFIED** | Cannot be established from the pointer, or could not be checked. Must state what is missing and what would settle it. | Have you written the missing item and the probe, not just the word "unclear"? |

Derived uses: an inference built on an assumption the pointer does not state is labelled INFERRED and the
assumption is repeated in the assumptions section. A claim the pointer makes about the world is OBSERVED as a
claim — the note records that the pointer asserts it, and never adopts the assertion as true.

**Relationship to the eight-tag lattice.** Ei-chan's formal lattice remains the vocabulary for mathematical and
operational claims (`[observed]`, `[inferred]`, `[assumed]`, `[hypothesis]`, `[validated model]`,
`[operational rule]`, `[speculative]`, `[unknown]`). The four pointer labels map onto it: OBSERVED → `[observed]`,
INFERRED → `[inferred]`, BACKGROUND → `[background]` (external, admissible as explanation only), UNKNOWN /
UNVERIFIED → `[unknown]`. Both notations are accepted by the auditor; pick one per note and hold it.

---

## 2. The eight hard rules

1. **No assumptions.** Do not supply missing content, context, definitions, intent or reliability. A gap is
   written as UNKNOWN / UNVERIFIED with the exact missing item and the probe that would close it. An admitted
   gap is evidence; a filled one is contamination.
2. **No skipped knowledge points.** Keep a concept ledger (§4). Every specialised term, named concept, claim,
   dependency, reference and prerequisite is defined or explained at first use, or listed in the prerequisites
   with a status.
3. **Self-sustaining.** A first-time reader needs no external link and no prior background. Definitions are
   inline, the glossary is complete, and every abstract statement is followed by a concrete example.
4. **Epistemic separation.** OBSERVED, INFERRED, BACKGROUND and UNKNOWN / UNVERIFIED are visually distinct and
   never blended into one unlabelled sentence.
5. **No fabrication.** No invented claims, evidence, file paths, page numbers, section names, numbers, dates,
   names or dialogue. If an identifier is unreadable, say unreadable.
6. **No quotation.** Paraphrase everything. Do not present source wording in quotation marks or block quotes;
   use bold or italics for terms. Names of things — product names, function names, parameter names, headings,
   labels — may be stated because they are identifiers, not prose. Source text that must be discussed is
   described and paraphrased, never reproduced.
7. **No locators in the body.** No page numbers, section numbers, timestamps, reference markers or
   attribution phrases such as "according to the document". The body explains; it does not cite.
8. **Sources only in the appendix, and the appendix names no source.** One final section, **Appendix: Sources**,
   holds the pointer's class and count, the standing of each source, the access method and extraction limits, what
   was withheld and why, and locators written so that only a reader holding the private register can use them. It
   introduces no new claims and no new explanations. Identity — file name, path, URL, title, hash, owner — never
   appears in clear: it travels as a sealed reference such as `{{P:S7K2M9Q4}}`, which opens only with the key held
   in the private register (`references/share-ready-notes.md`).

Two supporting rules that make the eight enforceable:

9. **Explain, do not endorse.** The note reports what the pointer stands for. It does not certify that the
   pointer is right. Reliability is assessed only when the reader asks, and then evidence and opinion are in
   separate, labelled blocks.
10. **Surface before you descend.** For a long pointer, the coverage map and the verdict come first; the
    detailed walk-through follows. Nothing important hides in the middle of a long note.

---

## 3. Procedure

1. **Identify the pointer class and the extraction path** (see §6). Record what can and cannot be extracted
   before reading anything: a scanned PDF has no text layer, an audio file may be partly inaudible, a repository
   cannot be verified without running it, a webpage may render differently than its raw source.
2. **Inventory.** Run `scripts/pointer_inventory.py` on a local path or file set. It reports format class, entry
   count, size distribution, text extractability, structure signals, and emits a skeleton note with the section
   headings already in place.
3. **Read fully, in passes.** First pass for shape and thesis; second for claims and evidence; third for terms,
   dependencies and unstated prerequisites. For long pointers, record the coverage map as you go — a section you
   did not open is a row in that table, not a silence.
4. **Build the concept ledger while reading, not after.** The ledger is the no-skipped-knowledge mechanism, and
   it is also the fastest way to see which parts of the pointer you still do not understand.
5. **Write the note in the twelve sections of §5.** Verdict first; definitions and examples before mechanism;
   claims and evidence as a labelled table; limitations and unknowns explicit.
6. **Run the gate.** `python scripts/audit_note_invariants.py <note.md> --pointer` checks the general invariants
   plus the pointer-specific ones (§8). Fix the note, never the gate.
7. **File it.** Canonical copy in `0.  AP Knowledge Base/notes/`, register in `registers/`, mirror in the artefacts folder (§9).

---

## 4. The concept ledger

The ledger is a table, not prose. One row per knowledge point. It is both the reading aid and the completeness
check: any term a first-time reader would need and that has no row is a defect.

| Column | Content | Example shape (illustrative only) |
|---|---|---|
| Concept | The term exactly as the pointer uses it | Cohort |
| Where it first matters | The part of the pointer that depends on it | The scheduling discussion |
| Plain definition | One or two sentences a newcomer can hold | A fixed group of learners who move through the whole programme together |
| Concrete example | A specific instance, with real numbers only if the pointer gives them | Two groups of twenty, staggered by a month |
| Why it matters here | The decision or claim that changes if the concept is misunderstood | Group size sets facilitator count and per-learner cost |
| Status | Defined in the pointer / BACKGROUND supplied by this note / UNKNOWN | Defined in the pointer |

Rules for the ledger: no row without a plain definition; no definition that leans on another undefined term;
background knowledge is allowed but must be labelled as such; where the pointer uses a term inconsistently,
record both senses and which part of the pointer uses which.

---

## 5. The twelve-section note

```
# [Pointer title or class] — What It Stands For

1.  Verdict: what this pointer is, in one paragraph
2.  Who it is for, and what it assumes the reader already knows
3.  Scope and boundaries
4.  Structure and coverage map
5.  Core content, explained for a first-time reader
6.  Concept ledger
7.  Claims and evidence
8.  Definitions, models and formulas, with worked examples
9.  Assumptions, dependencies and preconditions
10. Limitations, gaps and unknowns
11. Provenance, status and reliability posture
12. Intended use, and the misreadings to prevent

Appendix: Sources
```

**1. Verdict.** What the pointer is, what it argues or provides, what it is for, and the state it is in
(draft, final, signed, superseded). Purpose, thesis and status in one paragraph. No throat-clearing.

**2. Audience and assumptions.** Who the pointer addresses; what prior knowledge, access or authority it assumes;
what it assumes the reader will do with it. Every assumption here is labelled, and any that the pointer does not
state but clearly relies on is INFERRED and named as such.

**3. Scope and boundaries.** What the pointer covers; what it explicitly excludes; what it silently leaves out
(this is an INFERRED finding and must be phrased as one); what it defers to other artefacts.

**4. Structure and coverage map.** How the pointer is organised, part by part, and what each part does. Then the
coverage table:

| Part of the pointer | What it does | Covered in this note | Depth | If not covered, why |
|---|---|---|---|---|
| For example: opening section | Frames the problem | §5.1 | Full | — |
| For example: annex of figures | Supplies measurements | §7 | Partial | Figures unreadable at supplied resolution; the exact values are UNKNOWN |

Depth is one of: full, partial, referenced-only, not covered. "Not covered" always carries a reason and a cost —
what the reader loses by not having it.

**5. Core content.** The substance, in the pointer's own order, explained as to a competent reader who has never
seen the domain. Each paragraph: plain statement, then the mechanism, then one concrete example. Long pointers
are chunked with an explicit marker between chunks (for example, part one of three, then part two). No part is
silently dropped; the coverage map already said how each part would be treated.

**6. Concept ledger.** The table from §4, in full.

**7. Claims and evidence.** Every material claim the pointer makes, in a table, with the claim paraphrased, what
the pointer offers in support, the label, and what would test it. Never merge two claims to make the row
tidier.

| Claim (paraphrased) | What the pointer offers in support | Label | What would test it |
|---|---|---|---|
| For example: the programme shortens time to competence | A client anecdote, no measurement | OBSERVED as an assertion; support is anecdotal | A before-and-after measure on a comparable cohort |

**8. Definitions, models and formulas.** Any model, calculation, rule or formula the pointer relies on, written
twice: once in plain language, once in formal notation if the pointer uses notation. Every formal term gets a
unit or a domain. Every calculation gets a worked example. If real numbers come from the pointer, they are
OBSERVED; if the example is constructed to show the mechanism, it is labelled as an illustrative construction
and uses round numbers, never plausible-looking fake figures.

**9. Assumptions, dependencies and preconditions.** What must be true for the pointer's content to hold: data
quality, availability of people or systems, legal or commercial preconditions, version dependencies, access
rights. Each with a label and, where the pointer is silent, with the label UNKNOWN and the missing statement
named.

**10. Limitations, gaps and unknowns.** Two lists. First, limitations the pointer itself acknowledges or that
follow from its scope. Second, the UNKNOWN / UNVERIFIED register: each row names the missing item, why it
matters, and the exact probe — the file to read, the question to ask, the command to run, the measurement to
take — that would resolve it.

**11. Provenance and status.** What kind of artefact this is, who or what produced it, when, at what version,
for what audience, and whether it is superseded. Provenance is described, not trusted: the note states what the
artefact claims about its own origin and separately what could be verified. Reliability wording stays factual —
which parts are checkable, which are not — with no verdict on whether the pointer is correct unless the reader
asked for one.

**12. Intended use and misreadings.** What the pointer is fit for; what it must not be used for; the specific
misreadings a first-time reader is likely to make (a scope line read as a commitment, a draft figure read as
final, a background assumption read as a claim) and the sentence that prevents each one.

**Appendix: Sources.** Source class and count, the standing grade of each source, how each was accessed, what the
extraction tools could and could not recover, an explicit list of what could not be accessed, one sentence naming
what was withheld and why with the private register reference, and optional locators phrased so that only a reader
holding the register can use them. No claims, no explanation, no new analysis, and no identity: not a file name, a
path, a URL, a title, a hash or an owner. A note that names its sources cannot be sent without being rewritten.

---

## 6. Format playbooks

Each class has its own extraction reality. State the extraction limit before the content, always.

**The extraction that works, by format.** These are the commands that actually produce text; each carries the trap that costs a second pass.

| Format | Extraction | Trap that wastes the pass |
|---|---|---|
| docx | `zipfile` → `word/document.xml`; strip every `<w:pPr>…</w:pPr>` block before harvesting `<w:t>` runs | without the strip, paragraph-property junk lands in every line of the text |
| pptx | `ppt/slides/slideN.xml` → `<a:t>` runs; sum `ppt/media/` `file_size` for the real payload | slide text alone hides that a deck is 98% media, which is often the finding |
| xlsx | a spreadsheet reader with `data_only=True`, read row by row | `read_only=True` raises on unsorted row metadata; drop it and reopen |
| pdf, text layer | `pdftotext -layout` in, native `C:/…` output path out | MSYS `/c/…` paths are not translated for native binaries and the write fails |
| pdf, image-only | DCTDecode streams are raw JPEG: split on `stream`/`endstream`, save each, read with vision | the extractor returns a few bytes, which reads as an empty file rather than a picture-only one |
| pdf, encrypted | read `/V /R /P /Encrypt`, then test the owner-password case by computing the user key from `/O /P /ID` and comparing it with `/U` | never guess or brute-force a password: report the file unreadable and name the password as the probe |
| video | probe streams and duration, then sample frames at fixed offsets and read them with vision | the note must say the video was sampled, not watched |

**Document** (brief, report, proposal, contract, research paper, spreadsheet-as-document). Cover structure,
definitions, claims, references and scope. Note whether the text layer was machine-readable or had to be
converted, whether tables survived conversion, and whether annexes were present. Contracts additionally get
obligations, parties, dates and termination conditions — as paraphrased facts, not quotations.

**Audio** (call, meeting, interview, voice note). State transcript quality, who could and could not be
attributed as a speaker, and which stretches were inaudible or unintelligible. Summarise content and commitments
in the body without timestamps. Speaker attribution from an unresolved transcript is not evidence: label
attribution as INFERRED or UNKNOWN.

**Video** (recording, lecture, demo, screen capture). Explain both channels: what is said and what is shown —
on-screen text, slides, interface actions, physical demonstrations. State recording quality and any segment not
viewable. No timestamps in the body; the appendix may note approximate positions if the reader needs them.

**Repository** (source tree, package, tool). Cover purpose, architecture in components and data flow, entry
points, dependencies and their versions, setup and run steps, tests present versus tests run, licence, security
notes (secrets handling, network calls, elevated permissions), and — explicitly — what cannot be verified
without running the code. Reading a repository is not running it. Name identifiers, not pasted source blocks.

**Dataset** (table, export, fixture). Cover what one row represents, every column with its unit and allowed
values, row and column counts, missingness, provenance and collection method, licence and privacy constraints,
known quality defects, and what analysis it can and cannot support. Numbers quoted are aggregates you actually
computed, labelled as computed.

**Webpage** (article, product page, documentation, portal). State what was rendered versus what was raw, what
was behind a login, paywall or bot wall, what was dynamic and may have changed, and which links were followed.
Do not describe content you did not see.

**Presentation** (deck, slide set). Separate the deck's argument from its slide furniture: what the narrative
claims, what the visuals show, what the speaker notes add, which slides are hidden or appendix-only, and where
the deck's numbers come from when it shows them.

**Image set** (photos, screenshots, scans, diagrams). For each image: what it proves, what it cannot show, and
the resolution limit on reading it. Screenshots of text are a source of paraphrase only — never transcribe them
into the note as if they were a document.

**Other formats** (binary, model weights, archive, hardware log, mixed bundle). State the extraction limit
first, then what could be established about purpose, structure and provenance. An unexplorable file is a row in
the coverage map, not an omission.

---

## 7. Language for a first-time reader

The note is written for someone competent but new to this pointer's world. Four practices carry that:

1. **Define by use, then by example.** Every specialised term appears with a plain definition and an immediate
   concrete instance. "A cohort is a group that moves through the programme together — for example, two groups
   of twenty staggered by a month."
2. **Name the reader's question before answering it.** Each major section opens with the question it exists to
   answer, in one line, so the reader knows why they are reading it.
3. **Explain mechanism, not just outcome.** "Costs rise with group size" becomes an account of what drives the
   cost — facilitator hours per group, materials per head, room time per session — and where the pointer's own
   numbers come from.
4. **Keep the epistemic label inside the sentence that carries the claim.** A labelled claim standing next to an
   unlabelled neighbour reads as if both were established. Every material sentence labels itself.

Prohibited in the body: quotations, locators, timestamps, attribution phrases, invented numbers, unlabelled
adjectives of scale ("significant", "substantial", "robust") where a quantity exists or is UNKNOWN, and any
sentence that reads as approval or disapproval of the pointer's position.

---

## 8. The gate

`python scripts/audit_note_invariants.py <note.md> --pointer` runs the six general invariants plus these:

| Gate | Check |
|---|---|
| P1 Section spine | Verdict, coverage map, concept ledger, claims and evidence, unknowns and Appendix: Sources all present |
| P2 Coverage map | At least one table with a per-part row; "not covered" rows carry a reason |
| P3 Concept ledger | At least five defined rows; every row has a plain definition |
| P4 No locators in the body | No page, section or timestamp patterns, and no attribution phrases, outside the appendix |
| P5 No quotation blocks | No block-quote lines in the body |
| P6 Appendix last | The sources section exists and is the final section |
| P7 Unknowns are actionable | Every UNKNOWN row names what is missing, not merely that something is unclear |

An advisory reports the share of sections carrying an epistemic label. A note whose unlabelled sections
outnumber the labelled ones is a draft, whatever its length.

---

## 9. Storage and naming

- Canonical note: `0.  AP Knowledge Base/notes/` inside the brain folder, one file per pointer, name stem
  `POINTER-<class>-<short-title>` with an ISO date prefix. Its source register sits in `registers/` under the
  same note id.
- Artefacts mirror: the artefacts folder, same stem, for the copy a person opens directly.
- The note is the durable object. The inventory JSON produced by the script is working material and is not the
  deliverable.
- Update, do not fork: when the pointer changes version, revise the note and record the version change in
  Provenance, keeping the earlier understanding rather than overwriting it silently.

---

## 10. What "well rounded" means for this capability

A note produced under this standard is complete on five axes at once, and each axis has a visible artefact:

| Axis | Question answered | Where it shows |
|---|---|---|
| Content | What does it say, in full? | Core content and structure map |
| Meaning | What do its terms and models mean, exactly? | Concept ledger and worked examples |
| Standing | How sure are we, and of what? | Four labels, claims table, unknowns register |
| Boundary | Where does it stop applying? | Scope, assumptions, limitations |
| Use | What is it for, and how is it misused? | Intended use and misreadings |

Remove any one axis and the note degrades into a familiar failure: content without meaning is a summary,
meaning without standing is a confident gloss, standing without boundary is false precision, boundary without
use is academic, and use without content is a pointer pile.
