---
name: anirudh-writing-engine
description: "Use when writing anything Anirudh sends or signs."
version: 1.1.1
author: Mitra
license: MIT
metadata:
  mitra:
    source: Dropbox/MITRA Memory/1. MITRA/skills/anirudh-writing-engine/SKILL.md
    kind: capability
    risk: R0
  hermes:
    tags: [voice, prose, client-facing, mail, memo, proposal]
    related_skills: [anirudh-model, comms-recipes, client-deliverable-revision]
---

# Anirudh Writing Engine

Every draft that leaves under his name — client mail, approach note, TOC narrative, escalation memo, exec summary, deck
headers — is written through this engine. Not only the large deliverables: a four-line reply to a client is also a voice
artefact. Load this skill on any writing task; there is no threshold below which it stops applying.

## When to Use

- Any client-facing mail, reply, or follow-up.
- Any approach note, proposal section, TOC narrative, or programme summary.
- Any escalation, scope-change note, or dependency memo.
- Any internal note he will forward, sign, or present.

Skip only for machine-read artefacts: config, code comments, log lines, JSON.

## The seven laws

1. **Verdict first.** Sentence one carries the number, the yes/no, the decision, or the finding. No scene-setting, no
   "I am writing to", no restatement of the ask.
2. **Numbered spine, for documents.** Two to four declared points, each naming a thing and what it does. A reader must be able to
   answer "what were the points" after one pass. **A short client mail is the exception:** four to six plain sentences, no
   numbering, no headers, no labels. His own sent mail reads "Sharing the revised X. <what changed, plainly>. <what it does not
   change>. Please tell me if anything does not work for you." A numbered list in a four-line mail reads as machine output, which
   is the one thing this engine exists to prevent.
3. **Altitude proportionate to defensibility.** Explain the part the reader will challenge; do not explain what a
   partner already knows. Over-explanation reads as a lack of confidence in the substance.
4. **Numbers carry their basis.** Every figure has a unit and a derivation in the same sentence. Money carries both
   currencies where Indian operations are involved. Small numbers are real money, never "in the noise".
5. **Headers are claims, not labels.** Active, crisp, no nominalisations: "Human-in-the-Loop Validation is Mandatory",
   not "Harnessing Synergies to Drive Transformative Value".
6. **Forward termination.** The last sentence names who does what next, and by when. Never "hope this clarifies",
   never "look forward to collaborating".
7. **No invented specifics.** No date, price, headcount, approval or stakeholder that the source does not carry. A
   commitment is stated as a dependency ("on your confirmation"), not as a date he has not agreed. A deadline assigned to
   him in someone else's minutes is not a date he agreed; do not copy it into a client draft as his promise.

## Register by artefact

| Artefact | Shape |
|---|---|
| Client mail, short | Verdict line · four to six plain sentences · one ask their own message opened · sign-off |
| Client mail carrying a file | The same, plus one sentence naming the marking convention and one naming what did not change |
| Executive decision note | Verdict · evidence with numbers · implications if approved or delayed · the decision requested · owner, date, deliverable |
| Consultative approach note | Business objective in the client's terms · tiered capability architecture · sized pathways and delivery · co-designed measurement |
| Escalation memo | Core finding · chronological dependency record · outstanding inputs · commercial impact · action required |
| Deck headers | Claims under eight words, active voice, no weak verbs |
| Internal build or vendor spec with a client-facing extract | Audience line under the title naming who reads it first and which numbered part alone may go to the client · that part written as finished client prose (quotable as-is) · open conflicts between earlier commitments stated as numbered decisions with a recommendation each, never silently resolved in the body |
| Engagement wiki, history record, or any "production-grade wiki" request | One file, vault-in-a-file (internal and external versions, self-sufficient with a glossary): verdict section, milestone pages, requirements document, program reference, decision records, registers, Mermaid diagrams, sources in a bottom appendix; build and gates in `references/engagement-wiki.md` |
| "Wikipedia page" / "Mitrapedia" article on an engagement | Load skill `mitrapedia`: ONE unabridged encyclopedia-style HTML with a plain subject filename (no edition, version or date in the name), built from a JSON data file by one builder; internal context kept, no second edition |
| Internal operator or career positioning brief | Strategic frame in sentence one · immediate unvarnished cuts (strip academic/passive jargon) · 2-3 core capability pillars with verified evidence · verbatim conversational scripts for high-stakes scenarios · forward termination on rehearsal, owner, and timeline discipline |

**Internal positioning and candidate briefing:** When briefing a colleague on how to position their transition, assemble a portfolio, or present their background, never leak underlying forensic intelligence, tool names, or evaluator psychological models. The intelligence remains strictly implicit. Frame the note around what they must assemble and how they must articulate it: unvarnished diagnostic on what to cut, core capability pillars grounded in verified operational systems, exact scripts for high-stakes questions, and operational discipline (rehearsal, owner, timing). Never name the target executive, evaluator, or decision-maker directly in the candidate-facing note or playbook; anchor the standard to the firm/practice methodology (e.g., 'the method to adhere to what the organization is looking for'). Naming the evaluator creates personality-gaming, causes candidate intimidation, and leaks executive back-channels if the document is shared.

**"Very short" is a limit on items, not on adjectives.** When he says the mail has to be very short, the cut is content: the arithmetic, the reason the design holds, the per-file inventory and the forward commitment move into the document and the change log, and the mail keeps the verdict, the one thing that changed in the client's own terms, and the single ask their message opened. Compressing the long mail instead of dropping from it reads just as long, because a reader counts decisions, not words — and a tightened version that then re-adds a numbered spine and a closing promise is longer than the plain one it replaced.

**A mail that carries a file has one extra duty: orient the reader to what is inside it.** Name the marking convention early ("every change marked by a red New oval, so you can see exactly what moved and what did not"), give the substance in the body so a reader who never opens the file still knows what changed, and when two files go out say which is for reading and which is for circulating. A covering mail made of "please find attached" plus a recap of the reader's own document is not a covering mail. The attachment is the deliverable; the mail is the instruction for reading it, and it still has to carry a verdict and a forward termination of its own. A spine goes in only when the body is long enough to need one — a four-sentence covering mail with a numbered list in it is the failure this engine exists to prevent.

## Procedure

1. **Extract the spine.** Write the verdict as one declarative sentence. Declare the two to four points that support it.
   If the verdict will not fit in one sentence, the thinking is not finished — go back to the content, not the prose.
2. **Choose the register** from the table above.
3. **Strip.** Remove: throat-clearing, restatement of the request, internal debate, the reasoning that led to the
   verdict, hedges stacked more than one deep, and any sentence that only defends the writer.
4. **Terminate forward.** Owner, action, timing. If the ask is on the client, say what unlocks what.

## Delivery

- **Put the draft text in the chat reply.** When he asks you to write a note, mail or reply, the deliverable is the text itself, ready to paste. A file path without the text fails the ask, because he sends from mail or chat and not from a file. Save a file copy only if he asks for one or the artefact is a document (a deck, a long approach note).
- **Use a bracketed placeholder for any unknown specific, such as `[date]` or `[recipient]`.** Never write a guessed deadline or addressee into the text as if it were fact.

## Hard bans

- No section sign. Ever. Refer to a numbered part in words ("section 06", "the use-case inventory").
- US English in everything written for him: program, optimization, decarbonization, artifact, specialization, enrollment, center, defense, percent; dates as "October 29, 2026", times as "2:00 PM". Sweep every deliverable for British forms in code before delivery, and write the standing rule into any builder script that generates text. (The spellings in this skill's own prose predate the rule; do not copy them.)
- No "I hope this finds you well", "as discussed earlier", "please find attached", "reaching out".
- No "delve", "leverage", "synergy", "robust", "seamless", "holistic", "unlock", "empower", "journey", "landscape".
- No exclamation marks, no emoji, no bold-for-emphasis in a plain-text channel.
- No guarantee of an outcome. Guarantee the work product, the evidence, the artefacts.
- No "I will remember to" — do the thing.
- **No question the client did not open.** One ask per mail, and it must be one their own message raised. Asking whether a list they supplied is the right list reads as not having accepted the brief; if the list is genuinely wrong, state it as a finding in one sentence rather than handing them a question that makes them re-decide what they already decided.

## Self-check before sending

Ten questions; any "no" means rewrite, not patch.

1. Does sentence one carry the verdict?
2. Are the points numbered and countable in one pass?
3. Is every number sourced, unit-bearing, and arithmetically consistent?
4. Is there any sentence whose only job is to sound thorough?
5. Are the headers claims rather than labels?
6. Does the last sentence name owner, action and timing?
7. Is any unverified specific present — date, price, headcount, approval?
8. Would a hostile reader find an overstated claim? Cut it now.
9. Is it shorter than the last version of the same artefact? It should be.
10. Does it sound like him speaking, read aloud?

**Run the check; do not assert it.** Claiming the register without running the list is the same as not checking, and the failures surface in the reader's inbox rather than in the draft. Run the mechanical subset in code — banned tokens, the opening words of sentence one, the numbered-point count when the artefact is a document, forward termination (an owner verb plus a timing word in the closing sentence), word count against the previous version — and put the result in one line when you deliver. A draft that fails two questions is a rewrite, not an edit; reporting the failure costs less than being asked whether you actually checked.

## Two failure shapes

- **The verdict buried in a caveat.** "While the five asks are achievable, subject to confirmation, we believe it is
  possible that…" is not his voice. State it, then state the condition.
- **Comprehensiveness as camouflage.** Padding a thin answer with structure. If there are two points, write two.
- **The receipt note.** "Received, starting work, file follows" is not his client mail. He sends the file and says what
  changed and what did not, or he forwards with no cover. If the file does not exist, do not write the mail that refers to it.

## Related

Read `anirudh-model` for what he needs from a deliverable at all, and `comms-recipes` for the grounding contract.
This skill governs the prose; those govern the substance and the facts.
