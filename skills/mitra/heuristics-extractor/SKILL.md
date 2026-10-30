---
name: heuristics-extractor
description: "Use when /learn or /heuristics-extractor: extract rules."
version: 1.1.0
metadata:
  hermes:
    tags: [heuristics, rules, guardrails, guidelines, extraction, prompt, learn, skill-creation]
---

# /heuristics-extractor

Extracts the operating rules, heuristics, guardrails and guidelines from a source: a prompt, a file, a ledger, or the current conversation. Writes them in the five-section injection-ready schema and saves one MD file whose title describes what was extracted. Anirudh merges these files into skills, agents and plugins himself. This skill never does that merge.

The authority is Anirudh's prompt, kept verbatim in `references/extraction-prompt.md`. Load it every run and follow its pipeline and output schema exactly.

## Inputs
`/heuristics-extractor [source] [type: prompt | skill | plugin] [role: <domain>] [learn [skill-name]]`

`/learn [skill-name]` is the same skill with `learn` on: extract, then turn the result into an installed skill (see Learn mode). Without `learn`, the output is the rules file only.

**Source.** One of:
- pasted text
- a file or folder path
- a ledger
- `this` or nothing, meaning the current conversation (read it from state.db: `messages.content` holds the user's typed words, `api_content` holds harness injections)

**Defaults when an input is missing.** Do not stall. State each default in one line of the reply.
- type: `Modular Skill (SKILL.md)`
- role: the agent or domain the source is mostly about

## Run
1. Load `references/extraction-prompt.md` and read the whole source.
2. Run the four extraction steps: invariants, heuristics as IF / THEN / Rationale, methodology with gate checks, edge cases with fallbacks.
   - Every rule needs evidence: a message id, a file and line, or a measured result. A rule with no evidence carries `(inferred)`.
   - Mark each rule's origin: `[prompt]` for Anirudh's words, `[output]` for rules learned from MITRA's work. Never blend the two in one rule.
   - Resolve conflicts in the source with an explicit priority line. The owner's ruling ranks first.
   - Do not copy payloads into a rule: no attack strings, credentials or client-confidential figures. Keep the pattern only.
3. Write the five sections in the prompt's output schema. Keep the section 5 card to 150–250 words, and count it with code.
4. Save the file (see below), re-read it, and report its path, size, rule count and card word count.

## Save
- **Folder:** `C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\Heuristics Extractor\`.
- **Filename:** `YYYY-MM-DD — <title>.md`.
  - The date is when the source work happened, not today.
  - The title says what the rules are about and their main thrust, in 5–10 words. Example: `2026-10-29 — Windows and Android app builds, registry checks and ingest guardrails.md`.
  - Never use generic titles such as "heuristics", "rules" or "extraction".
- **Header block** above section 1:
  - Source (path, ledger or message ids)
  - Target type
  - Role
  - Origin mix (counts of `[prompt]` and `[output]` rules)
  - Status: `unmerged`
- **Never overwrite.** If the file exists, write a new one with ` (2)` and a `Supersedes:` line naming the old file.
- Add one line for the new file to `README.md` in the folder.

## Learn mode (only when the user types /learn or `learn`)
Absorbed from the `learn` skill (pedrohcgs claude-code-my-workflow, never installed). Runs after the Run steps, on the same extraction.
1. **Evaluate.** Continue only if at least one is yes: something non-obvious was learned; future sessions would benefit; the fix was not in the docs; it is a multi-step workflow that will repeat. Otherwise stop and say so.
2. **Check existing skills.** Search `skills_list` and `skill_view` for the same trigger. Same trigger and fix: patch the existing skill. Partial overlap: add a variant to it. Nothing related: create a new one.
3. **Write via `skill_manage`.** Frontmatter `name` in kebab-case; `description` starts `Use when <specific trigger>.` with exact errors or symptoms. Body sections: Problem, Trigger conditions, Solution, Verification, Example. Draw Solution and pitfalls from sections 1 to 4 of the rules file.
4. **Quality gates.** Trigger is specific; the solution was actually run or checked; specific enough to act on, general enough to reuse; no credentials, personal data or client figures; the file reached disk.
5. **Report.** `Skill created|patched: <name>`, its trigger, the problem it solves, and the rules file it came from. Set that file's Status to `merged into <name>`.

This mode is Anirudh's own request to merge, so it is the one exception to the rule below. Never run it unprompted, from a cron job or from a plain `/heuristics-extractor`.

## Do not
- Do not create, patch or merge skills, agents or plugins from the output unless Learn mode was requested in this turn. Anirudh does that otherwise.
- Do not pad. A thin source gets a short file. Do not invent rules to fill sections. An empty section reads `none found in source`.
