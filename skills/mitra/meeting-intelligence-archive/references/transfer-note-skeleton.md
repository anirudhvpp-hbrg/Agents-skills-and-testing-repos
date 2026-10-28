# Transfer note skeletons

Two genres carry the same name. Pick by the object the request names, before writing a line.

| Request names | Genre | Lives |
|---|---|---|
| a download, a folder, an archive, a zip | **package handover** — what ships, how to open and run it | package root, `TRANSFER.md` |
| a tool, a client, a practice, a programme | **subject note** — what is known about it and how to use it | `Downloads\Mitra Artifacts\<date>_<Subject>_<Name>.md` |

---

# 1 · Package handover note

A handover document for a package someone else must now open, run or extend: a data archive, a pipeline, a
folder of deliverables. Written for a named outside audience, so it assumes no knowledge of the estate, no
access to the builder, and no patience for preamble.

File it at the root of the package (`TRANSFER.md`) so it travels with the download, and keep it out of any
manifest or index the package generates about itself.

## The nine sections, in order

1. **Opening lines.** What the package is in three sentences: what it holds, what it is made of, what question
   it answers. Then one line stating when the numbers were measured. No "this document aims to".
2. **What ships.** One table: item, size or count, what it is. Enough that a reader can tell at a glance whether
   the download is complete.
3. **What each part is for.** A row per folder or component, each carrying the one rule that governs it (never
   edited, generated, append-only, derived, empty-by-design). Rules are what stop a new owner from breaking it in
   week one.
4. **How to use it, in levels.** At least three: read one item by hand with no tools; ask questions across the
   whole set; operate or extend the pipeline. The first must work with nothing installed, because the first
   reader is usually not the technical one.
5. **What the features are.** Numbered, each with the mechanism and the consequence: what it does, and what a
   reader would lose without it. Not a feature list from the code, a list of the properties that make the output
   trustworthy.
6. **The one rule that keeps it trustworthy.** Every dataset has one. Name it, quantify how well the package
   currently meets it, and say plainly what must not be done when it is not met.
7. **Where it creates value.** A table of use cases against the volume or evidence in the package that supports
   each one. This is what the reader is deciding about; keep it concrete and countable.
8. **Limits.** Bulleted, blunt, unprompted: what is empty, what is unfinished, what is heuristic, what is
   unverified, what is missing. A limits section that reads as a formality gets found out on first use.
9. **Handling and verification.** Who may hold it, what may not be done with it, and a short record: the gate or
   test that was run, its result including warning counts, and the identifiers of the runs that produced the
   state described. Close with provenance: who built it, from what, and where the rules live.

## Rules that decide whether it is believed

- **Measure everything the day you write it.** Numbers copied from the package's own summary table, from an
  earlier draft, or from a chat message are the first thing a recipient checks and the first thing that is
  wrong.
- **Run the package's own gate or test and quote both halves** of its verdict: passes and warnings. "It passes"
  without the warning count hides every known defect.
- **Say when the package's own documentation is stale**, and which source of truth supersedes it. Naming the
  contradiction costs one line and buys the reader's trust in every other number.
- **State the confidentiality posture explicitly**, including that there is no redaction if there is none. A
  recipient who is not told will assume a sanitised corpus and paste it into a tool that retains prompts.
- **No marketing register.** Plain nouns, counts, units. The reader is deciding whether to trust the artefact,
  not whether the author is enthusiastic.
- **Give the open decisions their own short list at the end** when the package ships incomplete: what you would
  build next (a full package or a scoped extract), and what needs the recipient's answer.

---

# 2 · Subject note

A note on one subject — a platform the client runs, a practice, a client, a programme — compiled from the corpus
for somebody who has to use, teach or design around that subject. The reader never sees the transcripts.

Two variants exist, and choosing the wrong one is the expensive mistake. Both are written from the same
extraction, and neither is a summary of meetings.

## 2A · Dated evidence compilation

Use when the reader has to **audit** the claims: an internal brief, a challenge to a vendor, a decision that will
be defended later. Every claim carries its source date, and the note ends with coverage and confidence.

Eleven sections: one-paragraph picture with the deciding tension · access model · capabilities table with the date
each was observed · where it stops, hardest limit first · how it is taught or used · fit by track with verdicts ·
adoption as measured · a ten-minute brief · questions only the owners can answer · evidence and coverage with
confidence and an explicit *not established* list · five things to remember.

Rules: a source date on every row; date + role, never a named person from an unresolved transcript; the earliest
dated passage sets the floor for every "since"; state the drift when later passages contradict earlier ones; no
`HH:MM` or file paths in the body prose — they belong in the evidence table.

## 2B · Capability note — the default for a colleague or client audience

Use when the reader has to **use, teach or design around** the subject: a platform handbook, a mentor brief, a
team onboarding note. This is the variant to reach for unless the reader is auditing.

### The nine parts, in order

1. **The platform, in a page.** What it is made of and what it brings together. One mental model the reader can
   hold (for a tool: the capable colleague with limits), then the properties that follow from it. Who it is for
   and how it fits a working day.
2. **The capability layers.** A table from the conversation outward — conversation · documents · computation ·
   the reader's own estate · memory they build · packaging · governance — each with the everyday value it adds.
3. **The capabilities, elaborated.** One subsection per capability, each with the **same five parts** so nothing
   reads thin: *what it is · what it does · where it shines · how to use it · what you get*. This is the body of
   the note and it carries its weight; symmetry across capabilities matters more than length control.
4. **Ways of working, in any context.** Six or seven patterns (interrogate a body of material · produce a first
   draft · compress and reframe · compare and reconcile · retrieve and assemble · standardise · delegate),
   each with the ask and the output.
5. **Prompt or usage patterns.** A small table of shapes (extract, synthesise, critique, transform, simulate,
   specify) with the shape of the ask, plus the two or three habits that lift all of them.
6. **Building fluency.** Three levels — personal craft, team practice, organisational memory — each as practices,
   never as a schedule.
7. **Working with the subject's grain.** The constraints, stated as properties to design around and phrased by
   what they make possible, not by what they prevent.
8. **A chooser table.** Task on the left, capability on the right. This is the page readers return to.
9. **A one-screen quick reference.** What it is, the picture to hold, the capabilities, the loop, the habit that
   compounds.

### Rules for 2B

- **Positive, direct, non-confrontational register.** Say what the subject brings and how to get the best from
  it. Properties are stated as things to work with ("it works from the material you give it") rather than as
  deficits ("it cannot browse"). No "failure modes", no "what kills adoption", no verdict on the reader.
- **No references, dates or evidence tables in the body.** Grounding is a build-time discipline: measure, verify
  and discard the scaffolding before writing. A capability note that shows its sourcing reads as a draft to the
  reader who asked for a handbook. Keep provenance for the accompanying message, not the document.
- **Elaborate the features, not illustrative personas.** Worked scenes tied to one role (a CFO, a partner, one
  client's deal) make the note unusable to every other reader and read as filler. Describe capability in terms of
  the **material** it works on and the **output** it produces, so the same paragraph serves advisory, assurance,
  tax, consulting and internal teams.
- **No day-by-day ramp and no adoption statistics.** Fluency is practices at three levels, not a calendar, and
  coverage percentages date the note and invite a fight about the number instead of the method.
- **Comprehensive is the brief.** Roughly 400–450 lines for a platform note. When asked to elaborate, expand the
  feature subsections; do not add more scenarios.
- **State the constraint section last but keep it.** A note with no limits is not usable with client material; a
  note whose limits are accusations is not read. One short section, phrased as design grain.

## Choosing between 2A and 2B

| Reader's job | Variant |
|---|---|
| Audit, challenge, defend a claim | 2A — dated, evidenced |
| Use, teach, onboard, design around it | 2B — capability note |
| Hand over a package | §1 — package handover |

When the request is ambiguous, write 2B and offer the dated version. A reader who needed dates will ask; a reader
who needed a handbook will not read a table of evidence.

---

## Extraction recipe (both subject variants)

```python
# 1. how much is there, per layer (never sum the layers - raw and normalized hold the same meeting)
rx = re.compile(r"<subject>", re.I)
for layer in ("normalized", "raw"):
    files = lines = 0
    for p in (MI/layer).rglob("*.md"):
        n = sum(1 for l in p.read_text(encoding="utf-8", errors="replace").splitlines() if rx.search(l))
        files += bool(n); lines += n
    print(layer, files, lines)

# 2. rank files by passage count, then read the top ~20 in full
# 3. for each, print only matching lines with their HH:MM prefix, capped ~450 chars
body = text.split("---", 2)[-1]
[l.strip()[:450] for l in body.splitlines() if rx.search(l)]
```

Read the densest transcripts whole rather than grepping for keywords: the useful statement is usually the one
without the subject's name in it ("it does not remember anything", "you cannot take a key"). Extract snippets
for breadth, read whole for the causal sentences.

## Rules that hold for both variants

- **Let the corpus set the claim's floor.** The earliest dated passage bounds every "since …"; check it, do not
  assume a year of coverage.
- **A product that ships monthly needs a re-test line.** In 2A that is a dated note; in 2B it is one sentence in
  the grain section. Capability statements in this corpus expire: a feature absent in one season's sessions can
  be present-but-off-by-default the next, so a compilation that quietly averages two eras is worse than one that
  names the drift.
- **Quote the room, attribute the role.** These transcripts are mostly speaker-unresolved: cite date + role and
  paraphrase. Name a person only from a resolved transcript, or when the fact is theirs to own publicly.
- **Volume claims must be exact and must name their basis.** Word-boundary match on the title field, or an
  explicit "titles mentioning X"; a loose substring count inflates by half again and the recipient checks it.
- **A capability note that must also serve as a decision record gets a companion message, not a second section:**
  state there what was measured, where, and what was not established.
