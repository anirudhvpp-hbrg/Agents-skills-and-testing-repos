# Claim and assessment discipline

Two things a capability document is judged on after the design is agreed: whether it claims only what a learning intervention can evidence, and whether it assesses six different roles as six different roles. Both are editorial, not layout, and both are usually the last pass before a client sees the file.

---

## 1. The overclaim audit

Sweep the whole document for these, not just the section the brief names. The hero, the pathway cards, the rubric rungs, the capstone evidence column and the closing note are the usual sites.

| Overclaim | Why it exceeds the evidence | Replacement pattern |
|---|---|---|
| "Deployable now" / "Not deployable" | A training programme cannot approve a deployment or withhold one | "Demonstrates the applied competencies required for a client-facing assignment, subject to project-specific readiness" |
| "signed 90-day plan", "signed off at a review board" | A signature is a client or governance act; the programme produces a document, not a decision | "prepared for leadership review"; "reviewed by a board playing the client's own reviewers" |
| "answers for it after go-live", "stays accountable after go-live" | Post-go-live accountability is an assignment, not a course outcome | "carries the solution into a delivery handover"; "sets out what transition to operations would require" |
| "cascade adopted at partner level", "practice mandate confirmed" | Adoption and mandate are organisational decisions taken outside the room | "specific enough for leadership to act on"; "a defensible proposal with priorities, governance and implementation considerations" |
| "Endorsed." as the top rubric verdict | Endorsement is an organisational act standing in for an assessment result | Describe the evidence at that level and let the rubric level be the verdict |
| "certified", "certification awarded" | Certification is issued under a separate agreement, usually by the client's L&D or the assessment function | "assessment outcome against the rubric", stated as the programme's own record |
| "guarantee", "will deliver N%" | Outcome claims need a measurement the programme does not run | "proposed, to agree" measures, with the owner named |

Watch the graphics too: an SVG caption or a diagram annotation carries a claim exactly as loudly as body copy, and it is the place a sweep misses.

**Sweep method:** grep each phrase family (deployable, sign, mandate, adopt, go-live, endorse, certific, guarantee), decide keep-or-replace for every hit, then assert the counts go to zero for the families you ruled out. A residual hit in a caption is the normal outcome of stopping at the body.

---

## 2. The three evidence levels

Every closing claim should name its level. Put this table where the document makes its readiness claim, and let the closing note carry the limit.

| Level | What it is | Evidenced by | What it does not establish |
|---|---|---|---|
| 1. Learning evidence | Knowledge and method demonstrated during facilitated learning | Session artefacts, decision records, peer and mentor challenge | That the method works on a real client estate |
| 2. Applied capability | A working artefact or a defensible solution, demonstrated in a controlled environment | Sprint output, capstone build, evaluation results, panel defence | Production approval, or behaviour under real client load and real data |
| 3. Assignment readiness | Evidence that supports consideration for a client assignment | The rubric outcome on that pathway's own criteria, plus the learner's evidence pack | That a specific engagement or role is the right fit; that decision stays with the practice |

Closing note in the document's own note class: it does not certify anyone, guarantee a deployment, approve a client commitment, or confirm that a sponsor will adopt a plan. Where the document says a learner is ready, it means level 3 and no further.

---

## 3. One scale, six criteria

Keep the shared four-level ladder as the reporting language. Give each pathway its own criteria line and its own rung wording; identical rungs across roles is the tell that nobody differentiated them.

| Pathway archetype | Assessed on |
|---|---|
| Application practitioner | Functional implementation across the lifecycle, verification and cost discipline, security of the AI surface, maintainability by another engineer |
| Subsystem engineer | System architecture, evaluation quality against a baseline, agent reliability under failure, governance of tools and memory, technical defence |
| Operations | Observability that actually detects, reliability against objectives and error budgets, repeatable recovery, operational controls, an incident record an on-call team could act on |
| Data | Correctness and idempotency at volume, quality gates, the contract holding on both sides, lineage end to end, operational readiness accepted at review |
| Client-facing manager | Discovery and framing under a cold brief, architecture and cost case under challenge from both a client and a delivery sponsor, risk named with owners, coherence of recommendation and ask |
| Practice leader | Where value sits and what is realistically winnable, explicit priorities, owners and evidence dates in the 90-day plan, a coaching approach specific enough to use, defence under executive challenge |

**Rung-writing rules:**

- Each rung states what evidence exists at that level, not how good it felt. "The feature works, is tested, and another engineer could maintain it without the author present."
- *Developing* names the missing evidence, not the person's shortfall: "evaluation thin, controls incomplete, or the defence does not connect the evidence to the claim."
- *Not cleared* states the absence of an artefact rather than a verdict on the learner: "no governed system, so no competence is evidenced."
- Keep the top level reachable in the scheduled window. A rung that requires more than the capstone block can hold is an unwritten promise.

---

## 4. Evidence type, stated per pathway

Where a pathway mixes individual and team work, one sentence in the existing note class settles what the panel is looking at:

- The capstone is the learner's own work.
- The mid-programme sprint is team work; the branch, decision log, timeline, charter, review record and demonstration are attributed per learner, so a team result does not carry an individual.
- Say what the artefact is, then what the panel does with it: a walkthrough under challenge, not an individual oral defence for a cohort, because the scheduled window cannot hold one per learner.

This is also the honest answer to "can we assess this?" — panel and capstone durations stay as scheduled, and the evidence statement explains how each learner's own work is separated out inside them.

---

## 5. Weaving named capabilities into a fixed-hours programme

When a brief requires specific capabilities to be visible but forbids adding sessions, the capability has to land inside work already scheduled.

1. **List the capability and the session that already teaches that ground.** A protocol belongs with tool integration; memory belongs with retrieval and context; interoperability belongs with agent design or agent operations; the security boundary belongs with identity and access.
2. **Enrich that session's coverage cell, one clause.** Name the capability and its boundary in the same breath: which tools an agent may reach, under whose identity, with what approval recorded. The boundary is what makes it a competency rather than a keyword.
3. **Name it in one objective, in the pathway that owns the depth.** Where a pathway already has an objective covering the same ground, extend that objective rather than adding a card.
4. **Add a row per capability to the topic-ownership matrix**, one cell per pathway, so the depth split is traceable: implement, engineer, operate, model, decide.
5. **Keep the depth in the pathway that owns the subsystem.** Operations operates what the subsystem engineer builds, the client-facing manager decides it, data feeds it, the application practitioner consumes it. If two pathways carry identical depth, one of them is wrong.
6. **Nothing enters without a session behind it.** A capability with no session and no artefact is decoration; cut it and say you cut it.

---

## 6. Sector distribution

Four sectors per pathway multiplies learner effort for a single idea. Breadth comes from distribution, not repetition.

- One sector per technical pathway, carried through that pathway's cases, clinics and capstone.
- The client-facing pathway works all of them as a portfolio: choosing between constraints is the decision that role actually makes.
- The leadership pathway stays cross-sector and separates the patterns that are reusable across clients from those that are estate-specific.
- One overview table: sector, the constraint that drives the design, where it is worked, what changes in the answer. Four rows, no more.
- Name the estate in each pathway's own facts (a sector line beside role focus and audience), so it is visible where the work happens.

Pick the assignment by which constraint changes the answer most sharply for that pathway's subject: regulated evidence and audit for a retrieval system, partial availability and long asset life for pipelines, cost per interaction for a product feature, always-on scale for operations. Say that in the table's "what changes" column; it is what proves the sectors are doing work rather than decorating.

**One sector at seller level: the five-column row.** When the ask is "use cases for these sectors" rather than a pathway split, the unit is one row per sector with five columns: sector · business problem · AI opportunity · discovery questions · handover trigger. The first two establish what the seller is walking into; the third names what AI could change without promising a build; the fourth is what the seller actually asks, so the row teaches an opening rather than a fact; the fifth is the boundary — the sentence the seller says out loud when the conversation reaches the edge of their remit, which is what keeps a discovery programme from reading as a design programme. Three sectors is a table, five is a syllabus. Work it inside minutes the session already holds (a pairs read, a pack block) and say in the note that it costs no additional session, module or hour.

---

## 7. Assessment feasibility: what happens in the window, and what happens after it

A capstone that promises a reviewer in the room for every learner attempt is a staffing commitment the document cannot make. Split the claim into the two paths that actually exist.

| Path | What it is | What it depends on |
|---|---|---|
| Synchronous | A reviewer sits in the scheduled window and scores the attempt as it happens | Reviewer availability per window; the cohort split across windows |
| Asynchronous | A reviewer scores a recorded attempt afterwards | Platform recording and playback; the client's approval to record; storage and retention terms |

Write it as one clause each, inside the rule that makes the claim: assessment is synchronous where a reviewer sits the window, and where the platform supports recording and the client approves it, reviewers may also score recorded attempts afterwards. Two failure shapes to sweep: a session row that says only "the reviewer scores the run" when the rules above allow asynchronous review (the two now disagree, and only the rule is right), and a per-learner allocation such as "1.5h per learner" read as simultaneous capacity — it is time per person, not a room of reviewers running at once, so say so where the allocation is stated.

Three dependencies govern the arrangement, and naming them is the difference between a plan and a promise: cohort size (how many windows), platform capability (whether recording and playback exist at all), and client approval (whether anything may be recorded). Automated scoring is never assumed; if no sentence in the document needs it, one clause saying so removes the promise.

Never state a reviewer count. A number in the rules reads as a commitment even when the same section calls it indicative — make reviewer count and the slot pattern delivery-planning inputs set against cohort size.

### The attempt is a simulation, and every sentence must know it

Where the assessment runs on a practice platform, the learner completes a **simulated** conversation, not one with a real client on real data. "Each seller holds a 30-minute AI conversation with a GCC client" reads as live client participation and access to confidential information — the two things the confidentiality clause exists to rule out — and the document then contradicts itself two sections later.

The sentence to use is the one that names the basis and the safeguard together: *a simulated discovery conversation, based on an account they hold and using approved or anonymised information*. Write it once and then carry it to every place the attempt is described, because each is read alone:

- the hero promise and its chips ("capstone on a live account" is the chip that gives it away)
- audience role cards ("owns the first conversation on a live account")
- the coverage table row for the first conversation
- every session row that runs one (session outcome, run of show, work product)
- the level definitions and each rubric criterion that scores it
- the capstone rules: format, panel, reassessment, evidence, floor
- the governance row for what the learner brings
- the risk and confirmation tables, and the out-of-scope list — which should already say "live client participation in sessions" is excluded, and is the sentence that proves the rest is consistent

Sweep for `live client`, `with a client`, `on a live account`, `actual client` and `live account` in prose; the last of those usually survives in the recordings clause, where "any segment in which account details are discussed" is the correct replacement. Keep the account-based work: the exercise stays anchored to an account the learner holds — what changes is that the conversation is simulated, not that the material is invented.
