# Memory-key dependencies and fallbacks

The skill works without any memory system. Where it normally reads a stored preference or rule, the fallback below applies. Memory keys are labels in Anirudh's MITRA memory (for example `#user.simple`); none is required to run the builder.

| Key (label in MITRA memory) | What it says | Where the skill uses it | Fallback if memory is unavailable |
|---|---|---|---|
| `#user.answerfirst` | Lead a status reply with the number or verdict | Step 8 reply | Put the verdict in sentence one |
| `#user.coverage` | State evidence and coverage when reporting done | Release gates | Always list what was read, not read and what remains |
| `#user.simple` | One simple design; add machinery only after a measured failure | Scope of the builder; review loop | Keep one builder; add features only for a stated requirement |
| `#user.correct` | Apply a correction rule across the whole artifact | Revision procedure | Search the whole data file for the same issue when one is corrected |
| `#own.voice` | Drafts that leave under Anirudh's name go through the writing-engine skill | Covering notes for an article | Use plain, direct, specific writing; verdict first |
| `#own.artifacts` | Work products are saved to `Downloads\Mitra Artifacts` with a date prefix | Where files go | Save where the user says. **For Mitrapedia articles the plain filename rule overrides the date prefix.** Default folder: `C:\Users\aniru\Dropbox\1. Anirudh Mitrapedia` |
| `#own.bulk` | Plan and approval before any bulk file action | Not used by this skill | None needed; this skill moves and deletes nothing |
| US English standing instruction (2026-10-30) | Write in US English, US date and time forms | Writing and lint | Builder enforces it; keep the lint list current |
| Two editions (2026-10-30, supersedes the one-article rule) | Always deliver an unabridged edition and a normal edition that is written without the Evidence section | Output contract | Builder enforces it |

## Reading memory, when it exists

Use `memory_search` for a person, client or project before relying on a remembered fact, and cite the source of a fact in the article, not the memory entry. A memory entry is a pointer to evidence, not evidence.

## Writing memory

Only durable, session-independent facts go to memory (a standing instruction, a rule about where files go). Article content never does. If the always-loaded memory file is full, use the searchable memory store instead.
