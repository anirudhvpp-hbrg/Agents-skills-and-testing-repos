---
name: client-deck-review
description: Use when reviewing a client-facing HTML deck or proposal.
version: 1.0.0
author: Mitra
license: MIT
metadata:
  hermes:
    tags: [review, html, client-facing, learning-solution, deck, accessibility, print, verification]
    related_skills: [client-deliverable-revision, claude-design, comms-recipes]
---

# Client Deck Review

The ask is "review this" on an already-designed client document — a single-file HTML proposal, capability deck, TOC or programme design. The deliverable is **findings, not edits**. Do not modify the file. Close by offering a V2 pass; wait for the word.

This is not `client-deliverable-revision` (that one mutates a document under a brief) and not `claude-design` (that one produces the artifact). Load those to fix what the review finds.

## When to Use

- "Review this design" / "what do you think of this deck" on a client-facing HTML file.
- A pre-send check on a proposal, capability deck, TOC, programme design or info-session page.
- "Review this update against the mail" on a TOC or deck the client has already seen. The latest client mail on that thread is the spec; a meeting note that only says the feedback is on mail is not.
- A second opinion before a version is locked, when the ask is critique rather than edits.

Do not use it for a revision brief ("apply these corrections") — that is `client-deliverable-revision` — or for building the artifact, which is `claude-design`.

## The two halves

A client deck fails in two independent ways, and a review that covers only one is half a review:

1. **Substance** — will the buyer believe it, and does the design hold when the room fills with people who are not the average learner? Checklist in `references/learning-design-checks.md`.
2. **Deliverable** — does it survive being forwarded? Print-to-PDF, scripts-off, phone width, contrast. These are measurable; measure them.

Rank findings from both halves in one list by cost to the user: what fails in the room, then what fails in the sale, then what fails on the page.

## Procedure

1. **Read the whole document first, including its JavaScript.** Plain tag-stripping is not reading. A deck built from data arrays renders into empty containers, so a strip yields a document whose objectives and phase tables are simply absent and you will review the wrong file. Before judging:
   - strip tags with stdlib `html.parser` (no third-party HTML parser needed) and note every empty container: `<div id="objGrid">`, `#trident`, `#covPanel`, `#flowEnd`.
   - grep the script for `$('#<id>').innerHTML` and for `var UG_` style data arrays; read those arrays — that is where the objectives, the phase detail and the session tables actually live.
   - read the CSS for claims as well as looks: what is hidden in print, what is hidden below a breakpoint, what only appears under `prefers-reduced-motion`.
2. **Load it in a browser and measure.** Never report a rendering defect you assumed.
   - desktop and 390px width: horizontal overflow, element counts for every JS-filled container.
   - print-to-PDF and compare word counts against the DOM (the recipe lives in the `client-deliverable-revision` skill, revision-mechanics reference, §3). Whole sections printing blank is the most common real defect in these decks.
   - scripts disabled: reload with `cdp('Emulation.setScriptExecutionDisabled', value=True)` and count what must exist. If forwarding through a mail preview or a PDF converter is plausible, this is a delivery defect, not a nicety.
   - contrast: compute every small-label pair in code. AA is 4.5:1 for normal text; 3:1 applies only at ≥24px, or ≥18.66px bold. The house red `#FF2500` is 3.81:1 on white and 3.60:1 on cream — it fails wherever it is used as small text (`#E01F00` clears both at 4.81 / 4.54).
   - assets: compare natural size to rendered box. A lockup with a sub-line under ~28px tall is legible-by-luck; report legibility, not "the logo is wrong" (a correct aspect ratio means the asset is doing what it was drawn to do).
3. **Review substance** against `references/learning-design-checks.md`.
4. **Sweep contradictions.** Build one list of every number and commitment in the document, then check each against the others. Recurring classes: a percentage of the deliverable claimed in two different weeks; teams formed in one section and formed again later; a single-track programme whose copy still says "all tracks reconverge", keeps a "specialization track" tablist, or carries another client's context inside a confidential document; stated hours that do not equal session count × block; a claim that a pre-read "saves" minutes of a fixed-length session; a cohort size or panel count updated on some pathway tabs and left at the old figure on others; taught-week numbers (Week 1–6) and calendar-week numbers (an eight-week elapsed shape) used in the same document without both labels on each pathway header.
5. **Report** in the shape below.

## Review against the client's own need ("check it against the mail / discovery")

When the ask is to test the deck against what the client said, the latest client statement is the spec and the deck is the thing under test. A later mail outranks an earlier transcript on the same point. A note that says the feedback is on mail is not the feedback.

1. **Get the mail before the archive.** There is no hosted Gmail connector; use the google-workspace skill. Search the existing thread by subject, then read the latest client reply in full. A keyword search for "feedback" returns trainer-profile noise and misses a reply whose subject is unchanged. HTML-only mail comes back with an empty body: walk the MIME parts and take text/plain, else strip text/html. Do not paste phone numbers, addresses or other contact lines from the mail into the review.
2. **Find every meeting for this practice, not the first memory hit.** memory_search chunks can carry stale paths (folder layouts get renamed), so grep the archive by filename and body: `grep -ril "<practice>\|<spokesperson>" "Dropbox/0. AP Persistent AI Brain/Meeting Intelligence/normalized/2026"`, then read the discovery call in full (`sed '1,/^---$/d'` past the front matter). Check later meetings for a promised follow-up (a partner call, a proficiency answer); if none exists, report it as not held yet. Dropbox search that only finds a note mentioning the mail does not substitute for the mail.
3. **Extract the asks as said:** the role tracks they proposed, the use cases they named, the tools and limits they described, the change they said they want ("we want to move off X"), the delivery format they suggested, and what they explicitly left to another person. A "leave this pathway as is" line freezes that pathway's content, not programme-level numbers (headcount, panel minutes, start window). Sweep every tab for the old figure.
4. **Test each ask against a session or lab row, not against an overview sentence that claims the change was made.** Sort the gaps into four kinds: missing (they spent call time on it and the deck has no use case for it), under-served (the deck makes optional what they asked for as the outcome), contradicted (a deck line that argues against their ask, such as a "not X for its own sake" headline when X is what they requested), and over-claimed (the deck implies coverage of parts of the practice they said were still to be briefed). A lab whose tool line still says "to be confirmed" fails a mail that asked for the tools by name, even when the task, artefact and pass bar are otherwise complete. Name those tools in the verdict.
5. **Watch what we pitched on the call.** If upGrad pitched specific platform features in discovery and the deck then hedges them as "not assumed", the deck reads as not knowing the client's tool. Name the features and keep the confidentiality caveat as a guardrail. The reverse also holds: a later mail that names products overrides an earlier internal rule that those products must not be named.
6. **If the client names a start, extra elapsed weeks, and a close already promised, compute the calendar before treating any two as satisfied.** Print the resulting Saturday for the capstone and for any untaught consolidation window. Taught-week labels and calendar-week labels in the same file are a send-blocker unless each pathway header carries both. An hour cut that makes a ceiling (81 becoming 80 by shortening one block) is a content change: name the minutes cut, not only the new total.
7. **Lead the verdict with the biggest ask the deck under-delivers on**, then what holds. State coverage up front: which mail was read in full, which transcripts were read in full, and which follow-ups are missing. Review the path the user named; if a same-named older copy exists, say which file and its save time so the verdict is not applied to the wrong version.

## Voice-fit review ("does this sound like me")

A separate deliverable from the substance review: findings on register, not edits.

1. **Build the comparison base from his own text, and say what it is.** Prefer copy he sent (a cover email, an approach note) over his chat register; if the only sample is an agent draft, name it as such.
2. **Read the deck's change notes for provenance first.** Revision notes often record that a hero line or slogan was borrowed from another deck or talk track; that settles "is this his" faster than any style judgement.
3. **Quote each tell with its location and pair it with his plainer equivalent**, then the fix in one line. Tells and fixes are in `references/voice-fit-checks.md`.
4. **Include content errors the read exposes** (copied rubric text that contradicts a track's own criteria) — the voice pass is often the first full read.
5. Close with one offer to apply the language pass with design and hours unchanged.

## Report shape

Answer first, plain text, no tool narration, no praise padding. Sections, in this order:

1. **Verdict** — two or three lines. Is the architecture sound, and where will it actually be judged? Name the one or two things that matter most.
2. **What holds** — three or four lines, honest and specific. Reviewers who only tear down get discounted.
3. **Fix before this goes out** — ranked, numbered, each finding carrying the fix in the same paragraph. A finding without its repair is a complaint.
4. **Numbers and contradictions** — flat list, one line each, both locations named.
5. **Verified deliverable defects** — each with the measurement that proves it (word counts, ratios, element counts). State plainly what you did not check.
6. **What is missing that the buyer will ask for** — short.

Close with one offer to run the fix pass on a copy; do not start it.

**Follow-up "write a note like me on the feedback":** turn the findings into an internal review note to the drafter through `anirudh-writing-engine`. Sentence one is the verdict. Then come the numbered fixes, each written as a claim followed by its repair, and a closing ask for the next version with the structure locked. Paste the full note text in the chat reply, because he copies it straight into mail or chat; a file path alone makes him ask again. A file copy is optional and never replaces the text. Recipient and deadline are guesses unless the archive states them: put a placeholder or name them as assumptions when you deliver, rather than writing an invented date into the note as fact.

When he asks for track-wise feedback to make the changes, the note is edit instructions, not a second review. Shared defects once (calendar, headcount, week labels, unnamed tools), then one block per pathway: what already meets the mail, the one repair, and "do not add a session" where the labs hold. A pathway the client said to leave unchanged gets the programme-number repair only.

A date he corrects in a note just pasted is a full reprint, not a delta. Recompute only what that date moves. A Tuesday or Wednesday start inside a Monday-Saturday week shortens week 1 by the missed masterclasses; that week's Saturday, and every later Saturday, stay put. Keep the client's "aiming for" date and our start as two sentences. Do not print the client's aim as the start in the instructions. A form like "3/4th" means both days of the window already proposed, not one date and not a month-day fraction.

## Pitfalls

- **A JS-rendered section looks like a content gap.** Before writing "there is no Week 5–7 table", count it in the loaded DOM. Text extraction reports absence that the browser would never show.
- **Harness injections are not document defects.** A tab title, badge or cursor changed by the automation layer must be checked against the source file string before it enters the report.
- **The document's own honesty flags are strengths, not gaps, unless the client asked for that item by name.** "To confirm", "proposed use", "not fixed in the source note" mean someone already did the discipline. Report the claims that lack a flag, and say the flagged ones are fine. The exception is a mail that asked for the labs and the tools: a lab that still says the framework is to be confirmed is the gap, and it belongs in the verdict, not only under what the buyer will ask.
- **Arithmetic in a tool, numbers in the report.** Sum the run sheets, multiply the teams by the panel minutes, divide the budget by the contact hours. Eyeballed arithmetic in a review is how a reviewer's credibility dies.
- **Do not fix overload by adding sessions.** In a locked-hours programme the hours are a commercial fact; the fix is cut, move to pre-read, or convert to a reference library.
- **A critique of the client is a content defect.** An unsourced claim about the client's current practice ("tokens spent inefficiently", "steps are skipped") makes the reader defensive in paragraph one; it needs a baseline or a hypothesis framing.
- **Check weekly load phase by phase.** Divide each phase's hours by its weeks and compare that with the stated weekly commitment; an 18-hour pathway over three weeks is 6 h/week, even when the totals sum correctly.
- **Do not name a client individual on their own productivity claims.** A deck that says "<name> reported X days to Y minutes" will be read by that person's partner, and a general remark can get misattributed as a personal example. Call these "discovery examples".
- **Internal guardrail lines leak into client copy.** Lines like "no fabricated improvements" or "not a reduction in ambition" are notes the drafter wrote to themselves. Flag them for cutting, because the deck's "to confirm" flags already do that job.
- **Check names against the transcript.** A partner's name spelled differently in the deck and the transcript is a send-blocker. Report it as "confirm the spelling".
- **Never invent a measurement you could have taken.** If you did not open it at phone width, say you did not.
- **Do not copy contact lines out of the source mail.** A review that repeats a mobile number or a street address from the spec mail is a leak, not evidence. Name the sender, the date and the subject; stop there.
- **A pathway marked unchanged still carries programme numbers.** Headcount, panel minutes and the start window are not content. After updating them on the pathways the mail named, grep every other tab for the old figure before calling the sweep clean.
- **A mid-week start does not slide the Saturdays.** In a Monday-Saturday rhythm, starting Tuesday or Wednesday only drops that week's earlier masterclasses. Place those hours in an existing untaught window. Do not rebuild the capstone Saturday, and do not put the missed hours on a Saturday that is already two applied blocks.

## Support files

- `references/voice-fit-checks.md` — the tells that mark copy as not Anirudh's (slogan cadence, counted headings, consultant shorthand, dramatised consequences, paraphrase presented as client quotes, code density, verb stacking, unhedged promises, spelling register), each with the plain replacement.
- `references/learning-design-checks.md` — the substance checklist for capability-programme decks: evidence model, traceability, audience fit, level spread, per-session load arithmetic, operating economics, calendar realism.
