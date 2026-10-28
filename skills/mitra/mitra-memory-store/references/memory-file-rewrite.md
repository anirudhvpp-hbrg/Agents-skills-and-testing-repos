# Rewriting a memory file under the Memory Protocol

Applies to MEMORY.md, USER.md, and later card files. The protocol text lives in
`Dropbox\1. All Important Docs\2. Notes and Knowledge\Infrastructure Diagnostics\Brain Spec\MEMORY-PROTOCOL.md`;
the checker is `C:\MITRA\tools\memlint\memlint.py` (stdlib, no model). Keep the previous checker version beside it
(`memlint_v1_0.py`); never overwrite it in place.

## 1. Baseline

- Read the live file, count entries (split on the section sign), record sha256 and char count.
- `py -3.13 memlint.py notes <live file>`: the before-verdict per entry.
- Caps: MEMORY.md 24,000 chars, USER.md 8,000 chars. Staged files must fit, or preflight refuses.

## 2. Map every old entry before writing anything

For each old entry decide: which new `#id` summarises it, which skill gets it verbatim
(`<skill>/references/estate-notes.md`), and whether it goes to the brain (finished project history, client figures).
Assert a distinctive keyword per index so a shifted index fails loudly instead of mis-mapping.

Where things go:
- Always-loaded: standing owner rules, memory location, runtime, tool quirks, model routes, active decisions.
- Skill references: procedures, repair recipes, diagnostics.
- Brain (`memory_add`): project history, client figures (they break the client wall if always loaded).

## 3. Write entries with real, distinct sources

Each kind has required questions (identifier: What, Why, When, Not when, Collides, How sure; rule: What, Why, When,
Not when, How sure; decision adds What else + Follows). The Why must cite a source NOT in the tail `src:` (A2) and add
a claim triple the What lacks (A3). Label companions (A4): observed→`src:`, inferred→`from:`, assumed→`revisit:`,
unknown→`settle:`. An owner ruling is `observed` with `src: owner … <date>`; the reasoning law has no "agreed" label.

Finding dated sources without guessing:
- Owner quotes and dates: query `C:\MITRA\brain\sessions\2026.db` table `sessions` (`text LIKE '%phrase%'`, `ts` is
  epoch seconds); split `text` on ` Assistant:` and match only the User part. Cite as `sessions/2026.db#<id> <date>`.
- Reasons behind his preferences: `Dropbox\1. My Personal\1. Anirudh Important\Anirudh Model\05-PATTERNS.md`
  (AP-P-xxx entries carry claim, evidence and falsifier); decisions in `07-DECISIONS.md` (AP-D-xxx).
- If no independent reason exists, do not invent one: write the entry as `[draft …]` and queue the question.
- A claim that cannot be verified (a file nobody can find) gets label `unknown` with `settle:` naming what would
  settle it, plus a Not when that says not to rely on it.

Watch the parser: field words followed by a colon (`When:`, `How:`) inside prose split the entry; the tail must be
the last parenthetical and contain no inner parentheses.

## 4. Stage, never write live

Staging folder `C:\MITRA\brain\staging\<run>\` holds: new MEMORY.md/USER.md, `SUPERSEDED.md` (every old entry
verbatim with sha256, `superseded_by`, `relocated_to`), `relocations/<skill>.md` + `index.json`, `brain_adds.json`,
`plan.json`, `assimilation.jsonl` (one row per new entry: mode, cards_updated, conflicts with named policy),
`mutation_test.json`, `REPORT.md`, `apply.py`.

`apply.py` order: zip the live files to `C:\Users\aniru\Pruning\<run>\notes-before.zip` and re-read each member's
sha256 → copy the ledger to `local_sync\superseded\` (beside, not inside, the memories folder, which is what loads) →
copy skill references and append one pointer line to each SKILL.md → replace the notes → verify every old entry is
verbatim in the ledger, the zip and its skill file. Preflight refuses if any destination exists or a staged file is
over its cap. Run `--dry-run` first and show the action count in the approval request.

## 5. Measure honestly

- Fan-out: an entry touches another when either cites the other's `#id`. Report isolated-share and
  consecutive-isolated-max; one-line notes are mostly isolated until cards exist, and that is the truthful number.
- Conflicts found while consolidating (old note vs live check): keep both sides, name the policy (recency, source
  reliability, grounding strength).
- Mutation test: for each passing entry, replace the Why with a restatement of the What, reuse the tail source, drop
  the Why source, make the When-not generic, remove the tail date. Every mutant must be rejected. Mutate only inside
  the field being degraded (e.g. the tail), or the test measures itself.

## Known checker limits (state them in the report)

- A3 triples use a hand-built synonym table; a paraphrase from words outside it passes.
- A2 checks that the Why names a different source, not that the source is independent.
- Widening a check after seeing first-run results is tuning toward a pass: add a failing fixture for the case you
  did not mean to admit, and flag the change for the owner.
