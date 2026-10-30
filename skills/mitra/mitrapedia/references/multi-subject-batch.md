# Writing many Mitrapedia articles in one run (one per practice, client, system)

Use when the owner asks for an individual article for each item in a folder or list, and the work will run unattended.

## Procedure
1. **Inventory the subjects.** List the folder tree and file sizes; one article per top-level subject folder. The loose file at a subject's root is its current design; subfolders hold history, support, commercials and delivery material; "(2)", "alternate export" and "earlier variant" files are duplicates or variants. Cross-cutting items (a dashboard, a program layer) get a smaller article, scoped as such.
2. **Build one evidence pack per subject before authoring** (a deterministic script, not the author's memory). Per subject write: `inventory.md` (path, size, chars extracted), `local.md` (text of every file, oldest first, each truncated at about 60 KB), `meetings_index.md` + `meetings.md`, `brain.md`, `gmail.md`.
   - Local extraction: HTML by stripping script/style/svg then tags; xlsx via openpyxl `data_only` row text per sheet; docx paragraphs plus table rows; pptx slide text; pdf via pypdf. Use the interpreter that has these libraries (the 3.13 venv), not the gateway venv.
   - Meetings: filter the Meeting Intelligence `meta/manifest.csv` to PwC-related rows, match a per-subject regex on the title or on at least four body mentions, give budget (about 300 KB) to title hits first, restore date order, and excerpt long transcripts around the mentions. Noisy words (deals, qa, eb, climate) need a phrase regex, not the bare word; a too-loose regex pulls 100+ irrelevant meetings.
   - Brain: FTS over the corpus shards in `C:/MITRA/brain/chunks/*.db` (`chunks_fts match`, join on rowid), keep chunks that mention the client.
   - Gmail: query `(terms) (client OR program)` per subject with the google-workspace token via the gateway venv. The API enforces a per-minute query-cost quota: cache every fetched message by id in a pickle, retry 403/429 with growing sleeps, fetch sequentially with a short delay, run it in the background and let authors start without it.
3. **Delegate authoring in batches of up to ten** with `templates/practice-author-brief.md` plus per-subject context (pack folder, practice folder, `meta.filename`). Each author writes `article.json`, runs `--check` and the build into `<pack>/out`, and may not edit the builder, tests or other packs. Results return only after the parent ends its turn, so do other prep (packs, gmail) before dispatch and do not poll.
4. **Collect**: re-run `--check` on every `article.json` yourself, confirm both HTML files exist per subject, then copy them into two folders (normal, unabridged) and report per subject: current design used, release class, sources per channel, gaps.

## Pitfalls
- Do not run a broad public search (GitHub code search, generic web) as a connector sweep: it returns megabytes of unrelated hits into the context. Query with the client's own repo or skip it and say it was not searched.
- Report only connectors that actually answered. Unconnected hosted connectors (Notion, Slack, calendar and meeting tools) return CONNECTION_REQUIRED; list them as not connected, not as searched. A Dropbox search that returns zero matches is a result to report, not proof of absence.
- Transcript speaker identity is unresolved in the archive: authors must attribute to the room or the team, never to a named person.
- Internal commercial terms (rate cards, margins, negotiation positions, mentor names) are not design content; they go in `full_only` passages or are omitted, because the normal edition is shared with the client.
- The practice folder, not the article author, decides which file is current: take the loose root file, then confirm by version number and date.
