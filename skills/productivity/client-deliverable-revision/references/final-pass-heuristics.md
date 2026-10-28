# Final-pass heuristics: turning a marked revision into a proposal

Distilled from the PwC GCC Markets TOC passes (coverage revision, language pass, client-ready send). Load this when a client document has already been revised at least once and the ask is now "make it client-ready" or "the language is bland". The revision rules still apply; these are the checks specific to the last pass before a client reads it.

## 1. Two artefacts, not one

A marked revision and a proposal are different documents, and one file cannot serve both.

- Markers (New pills, highlight classes, change tables) exist for the internal review round. They ask the client to compare, which is not what a proposal asks.
- The send strips the marker layer completely: the spans, the CSS rule that styled them, and every sentence that refers to a version of the document the reader is not holding.
- One test separates the states: **does the document refer to any other version of itself?** If yes, it is still a revision.

Inventory to strip, in this order:

| Layer | What to look for |
|---|---|
| Marker elements | change pills, badge spans, highlight classes, and the one stylesheet rule each added |
| Prior-version language | "original design", "as before", "this version", "previously", "revised", "revision", "change log", "version N" |
| Meta-labelling | "option names used here", "Arithmetic:", "stated plainly", "side by side", "what follows" |
| Process naming in chrome | footer or document-type strings that describe the process ("… and approach note on time") rather than the subject |

Grep the **words** after deleting the elements. Removing a pill leaves the sentence around it intact and still talking about the change.

## 2. Register: the noun-compression tell

Learning and delivery prose compresses a process into a noun and deletes the verb, leaving the reader to reconstruct it. That is what "bland" usually means.

| Compressed | Fluent |
|---|---|
| read where AI changes a function | assess where AI changes a function |
| the same read, one read, sector read | the same analysis, one analysis, sector analysis |
| a function and sector pack, given not taught | supporting industry and functional reference materials |
| hold the term, say where it stops | explain the concept confidently and recognise when specialist support is required |
| one re-present where agreed | one reassessment opportunity, subject to agreement |
| the panel agrees the band | the assessment panel confirms the final proficiency rating |
| what the seller can now hold in the room | the concepts sellers can now discuss confidently with clients |
| the next team can act on it without a call | gives the receiving team enough information to determine appropriate next steps |
| how AI choices move cost | how different AI approaches influence implementation and operating costs |
| same read applied to an account they hold | apply the same approach to an existing client account |
| knows the edge, drifts into design | recognises the boundary, moves into solution design |
| hands off cleanly | hands over to a specialist when the discussion reaches solution design |
| checks reality (governance role) | checks application in live work |
| freezes on cost | loses control when cost comes up |

Verbs to distrust: **hold** (a conversation, a term, a room), **run** (an attempt, a session), **drift**, **freeze**, **keep warm**, **clean** (a clean handover), **own/defend** as role verbs. Nouns to distrust: **read, run, pack, band, edge, lift, ask**.

Three tests, in order:

1. Read it aloud. Anything a partner would not say in a meeting fails.
2. Ask what verb the noun replaced. If there is one, restore it.
3. Ask whether the sentence survives being said to the client's own team, who know the business better than the document does.

Other register failures that read as immature rather than bland:

- **Headings that describe the document.** "Pacing options, side by side", "The time ask, stated plainly", "Your five questions, answered" tell the reader what the writer was doing. Replace with the claim the section makes.
- **Count headings.** "Seven rules", "Six conversations" are arithmetic wearing a claim's clothes.
- **Second person.** "you", "your", "what we need from you". Target zero in a proposal; the client is "the business" or "PwC".
- **A generic noun for a known audience.** "Sellers of PwC services into GCCs" is a job-ad scrap. Name the population: roles, tenure, what they own.
- **Fragments in a card.** "No pre-recorded lectures." / "Kept in every recommended option." are notes, not prose. One full sentence per card.

## 3. Claim audits the language pass exposes

A register pass is when false claims become visible, because every sentence is being read for the first time in weeks.

- **Participation versus simulation.** "A conversation with a client", "on a live account", "live client" all assert a real person or real data was in the room. In an assessment built on a simulated persona, every such sentence is a false claim and the client will catch it. Fix inside the same sentence: name the simulation and the information basis ("a 30-minute simulated conversation, based on an account they hold, using approved or anonymised information"). Sweep `with a client`, `live client`, `on a live account`, `actual client`.
- **Capability versus promise.** "will be able to", "ensures", "guarantees", "deployable". Replace with what is evidenced, and where.
- **Qualifier placement.** A condition belongs in the sentence that makes the claim, never in a caveat block. A language pass that tidies the caveat away is a regression: "proposed", "subject to", "where agreed", and a long recordings answer are the commitment boundary.
- **Inherited vocabulary.** The audience's own name for their own people is not yours to change in a revision nobody asked to re-scope. Keep it, and offer the rename in one line of the reply.

## 4. Consistency sweeps after any structural edit

Each of these was a real defect in this estate, found by sweep rather than by reading:

- **Numbered cross-references after renumbering.** "Section 10 answers all five" and "allocation in Section 11" both went stale when a section was cut. Sweep `[Ss]ection \d+`, `step \d`, "the table above" after every renumber.
- **Duplicate label and heading.** Renaming an `<h3>` to match its existing `<div class="lbl">` produced a card reading "In scope / In scope". Check `<div class="lbl">X</div><h3>X</h3>` pairs after any rename.
- **One definition point per name.** Programme formats (A, A2, A3, B1, B2) drifted because a table was cut and the names survived in prose. Define once, in a note, and say which sessions belong to which name.
- **Name collision.** Format names and session codes shared letters (A2 as format, A2 as session). State the separation explicitly in the definition.
- **Duration statements.** The same hours appear in summary, band, comparison table, schedule, assessment and next steps. Change one, sweep all five.
- **Instructional weeks versus calendar weeks.** State them in the same sentence, at every place the week count appears.

## 5. Verification battery (run on the saved file)

Never verify the in-memory string; write, reopen, then check.

| Check | Method |
|---|---|
| Mandated phrases removed | exact-substring count == 0 for every phrase the brief named |
| False claims removed | counts for the participation vocabulary in section 3 |
| Revision layer gone | marker class count, prior-version word list |
| Duration arithmetic | re-parse every run-of-show cell into minutes and sum per unit; compare with the stated total |
| Content retention | list the facts that must survive (numbers, names, levels, tables) and assert each present |
| Structural balance | opening versus closing counts, using boundary-aware patterns (`<th[\s>]` not `<th`, which also matches `<thead>`) |
| Anchors and assets | every in-page anchor resolves to an id; every embedded image reports naturalWidth > 0 |
| Rendered widths | CDP device metrics at desktop, tablet and 390: `scrollWidth == clientWidth` at each |
| Print | emulate print media, generate the PDF, read the page count; state whether pages were inspected or only generated |
| Text hygiene | measure double spaces, space-before-punctuation and repeated words on **rendered innerText**, never on tag-stripped HTML — stripping manufactures thousands of false hits |

## 6. Reporting the verdict

- **GO** — no editorial, consistency or presentation defect; what remains open are the client's own decisions, and the document states each as a dependency.
- **CONDITIONAL GO** — only named operational confirmations remain, with no material editorial defect.
- **NO-GO** — a material content, language, consistency or presentation issue survives in the saved file.

Rules for the report itself:

- Every check is Pass, Fail, or **Not tested**. An untested check is never reported as passed, and the reason is named (no second engine available; print pages generated but not eyeballed).
- Separate a defect (ours, fixable) from a client confirmation (theirs, listed in the document). Conflating them turns a clean document into a caveat.
- Deliver only the artefacts the brief names: the file, the change log, the verification, the verdict.
- Name the superseded files sitting beside the deliverable and say which one to send. A folder holding three near-identical HTMLs is how the wrong version reaches the client.

## 7. Editing mechanics that held up

- One anchor, one edit, count asserted before any write. Batch the anchors, dry-run the whole set, print the failures, fix the anchors, then apply — never apply a partial set.
- Locate a block by walking to its matching close tag, not by slicing between two strings; a slice that stops at the first `</div>` deletes the wrong amount and still renders.
- Re-run the whole edit set against the untouched base on every pass, not against your own previous output.
- Where a phrase is mandated verbatim by the brief, search its neighbours afterwards: the same shorthand recurs in cells the brief did not quote.
