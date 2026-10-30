# Structure by context

The article's structure is a decision, made per request. The builder imposes none: sections, headings, block order and figures are data. This file helps you decide.

## Step 0: frame the request (before discovery)

Read the request and answer these from what the user said. If one answer would change the structure and cannot be inferred, ask once, with a recommended default; otherwise state your reading in one line and proceed.

| Question | Examples of answers |
|---|---|
| What is the subject? | An engagement, a decision, a system, a person's role, a concept, an incident, a meeting series, a repository |
| What will the reader do with it? | Take over the work, make a decision, learn the idea, audit a claim, onboard, brief a leader |
| Who is the reader? | A successor, a client lead, an executive, an engineer, the author in a year |
| What form did the user ask for? | "Wikipedia page", "short note", "brief", "deep dive", "handover", "one pager", "with visuals", a named template |
| What is the evidence like? | One document, a mail thread, a transcript, a code tree, scattered files |

**The user's stated form wins.** If they name sections, order, length or style, follow them. If they change the form mid-session ("make it shorter", "start with the decision", "drop the timeline"), change the data file's sections and regenerate. Do not defend the previous structure.

## Choose the shape

Pick the nearest shape, then adapt. These are starting points, not templates; drop any section the evidence cannot support, and add the ones the subject needs.

| Shape | Use when | Typical sections | Useful figures |
|---|---|---|---|
| Engagement or program | A piece of client or delivery work with history | Background, Requirements, Design history, Program design, Assessment, Status and open decisions, Evidence | Timeline, hours or cost composition, ownership matrix, dependency flow, coverage donut |
| Decision record | One choice and its reasons | Context, Options, Decision and rationale, Consequences, Open questions, Evidence | Options comparison (`heat_table`), dependency flow |
| Handover or onboarding | A successor must continue work | Where things stand, People and roles, Commitments and dates, How the work is done, Risks, Where evidence lives | Timeline, ownership matrix, dependency flow |
| Concept or explainer | The reader should understand an idea | The idea in a paragraph, How it works, Worked example, Limits and common mistakes, Sources | Flow, one worked-example table, composition bars |
| System or codebase | A technical system | Purpose, Architecture, Components, Data and flows, Operations, Known issues, Evidence | Flow, dependency chains, ranges for capacity |
| Incident or investigation | Something went wrong | Summary, Timeline, Cause analysis, Impact, Fixes and follow-ups, Evidence gaps | Timeline, paired bars (before and after) |
| Person, team or role profile | Who does what | Purpose, Responsibilities, Working relationships, Open items, Evidence | Ownership matrix, range bars |
| Brief or summary | The reader has two minutes | A verdict paragraph, Three to six supporting points, What is unknown, Sources | At most one figure |

## Scale the evidence apparatus to the context

The evidence rules never go away, but their weight follows the context:

| Context | Source register | Claims register | Discrepancy register | Figures |
|---|---|---|---|---|
| Short brief or explainer from one or two sources | A few rows | Only claims a reader could dispute | Empty list, or a single row if something conflicted | None or one |
| Normal article | Full register | High-impact claims | All conflicts and gaps found | As the content needs |
| Audit, dispute or handover with money or commitments | Full register with all five ratings | Every material claim | Complete, with severity | As the content needs |

Never delete a gap or conflict to make a short article look cleaner. If the form leaves no room for a register, keep the rows in the data file and put the single most important gap in a sentence in the text.

## Where provenance goes

Both editions share the same narrative structure. Whatever it is, put the evidence apparatus (source register, versions, claims, discrepancy register, known gaps, revision history) in sections marked `"audit": true`, usually at the end. The narrative sections above them stay in subject-knowledge voice (`writing-doctrine.md`). A short brief may carry a three-row source register and a single sentence of uncertainty in the text; it still does not narrate how the evidence was gathered.

## Mechanics

- Sections and blocks: `sections` is a list; reorder, rename, add or drop freely. Block types are in `data-schema.md`.
- Top-level lists may be empty. A subject with no versioned artifact leaves `versions` empty; one with no timeline leaves `timeline` empty; no figures leaves `figures` empty. The builder checks only what is present.
- `infobox` can be an empty list.
- Reusable generated blocks (`timeline_table`, `decisions`, `claims`, `discrepancies`, `uncertainties`, `versions`, `revisions`, `glossary`, `sources`) can sit anywhere in the section list, once or not at all.
- If a needed block type or figure kind does not exist, add it to the builder only if the requirement is real and will recur; otherwise use a `table` or `ul`.
- Headings state something or name a plain topic. Choose them for this reader, not from this file.

## Regenerating when the context changes

1. Re-frame (the questions above) and say the new reading in one line.
2. Edit `sections` (and the infobox, lead and figures that go with them) in the data file. Keep the evidence lists (`sources`, `claims`, `discrepancies`, `uncertainties`) intact unless the evidence itself changed.
3. Bump `meta.version` and `meta.last_updated`; add a `revisions` entry such as "Restructured for a handover audience; content unchanged".
4. Rebuild to the same filename; re-run checks.
