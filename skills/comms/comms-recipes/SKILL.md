---
name: comms-recipes
description: Use when writing executive comms or reports. Strict grounding.
---

# Comms Recipes Framework

This skill implements a library of high-precision communication recipes designed for zero-fabrication, answer-first, and plain-English deliverables.

## Core Constraints (The Contract)

### User Interaction Rules
- When the user replies with a single word (e.g., "Yes", "No", "OK"), interpret it as an explicit approval or decision without further clarification requests.
- If the user explicitly requests a concise answer, limit the response to a single sentence that conveys the answer first; omit additional context unless asked.
- Avoid unsolicited explanations of process steps; only provide them when the user asks for details.

Every output produced using this framework MUST adhere to these two blocks. If a recipe does not explicitly include them, they must be applied as the final filter.

### 1. Grounding Block (Input Phase)
Use only the text and files provided. Never invent names, numbers, dates, owners, approvals, agreements, or quotes.
- If something is not in the source: write "Not specified / to be confirmed" and add it to open items.
- Numbers: Must carry unit and basis.
- Conflicts: If two sources disagree, show both and the arithmetic; name the decision owner; do not pick a winner.
- Status: Draft only; never mark as sent.
- Sources: Priority given to Meeting Intelligence files, named Gmail threads, and project files under Work/<project>/.

### 2. Output Hygiene Block (Review/Export Phase)
Check and fix the following silently before final delivery:
1. **Bottom Line Up Front:** Sentence 1 carries the answer, the purpose, or the failure.
2. **No Scaffolding:** No drafting notes, [FACT]/[INFERENCE] tags, timestamps, "as an AI", or "Summary:" closures. Evidence goes in a separate section below "--- evidence notes, do not send ---".
3. **Plain English:** Non-expert readable in 5 minutes. Numbers over adjectives. Maintain causal links (because, therefore, which means).
4. **Certainty Mapping:** 
   - Confirmed $\rightarrow$ "We will"
   - Conditional $\rightarrow$ "We can, provided"
   - Preliminary $\rightarrow$ "current working assumption"
   - Unverified $\rightarrow$ "needs to be confirmed"
   - Infeasible $\rightarrow$ "will not be feasible in the current form"
5. **Banned Words:** delve, leverage, synergy, robust, seamless, holistic, journey (client copy), unlock, empower, "touch base", "hope you are doing well". No exclamation marks or emoji. No "guarantee"; avoid "AI" as a marketing term.
6. **Actionable Items:** Every action must have an owner, an artifact, a date/time, and an escalation condition. "Follow up" is not an action.
7. **Closing:** Close on the next decision and its owner, never a recap.
8. **Hostile-Question Test:** For every number: where did it come from, what is not priced, who owns it? If no source, replace with "Not specified / to be confirmed".

## Recipe Library

The library consists of 120 recipes. The most high-value recipes (KEEP+TUNE and New) are indexed in `references/recipe-index.md`.

### Execution Workflow
1. **Identify Recipe:** Match the task to a recipe ID from the index.
2. **Apply Grounding:** Load the recipe's Step 3 prompt and append the Grounding Block.
3. **Generate Draft:** Execute the recipe steps.
4. **Apply Hygiene:** Run the Output Hygiene Block against the draft.
5. **Voice pass (mandatory):** run the draft through `anirudh-writing-engine` — verdict first, numbered spine, forward
   termination, no section sign, no corporate filler. This applies to every artefact that leaves under his name,
   including short client replies. Skipping it because the draft "reads fine" is the commonest failure.
6. **Verify:** Perform the "Hostile-Question Test" on all figures.

### Long-form documents (wikis, briefs, handover notes)

When the artefact is a long document that a stranger will read (an engagement wiki, a handover brief), apply the Hygiene Block as a document-wide pass, not per paragraph: write in third person ("the designer", "the practice", "the reader"), strip scaffolding labels, merge duplicate opening paragraphs, rewrite reader instructions in the imperative as "a reader who needs X should take Y", and keep the banned words out of check tables too. See `engagement-wiki` for the full procedure.

### Adjacent skill

Revising an existing, design-locked client document (a proposal going V2 -> V3 under a change brief) is not a recipe task: load `client-deliverable-revision`. Bring this skill's Certainty Mapping with you — it is the language engine for those edits: unapproved means "proposed, subject to", not "we will", and "needs to be confirmed" is a legitimate sentence in a client document.
