# The Note Library on Disk

Where notes live, how they are shelved, and how a reader or a retrieval job finds out what a file is for without
opening it. Storage rules are in §10 of the skill; this file is the layout in detail.

## Tree

```
0.  AP Knowledge Base/
  Final Notes/                     every finished note, nothing else
    1 AI and Models/              models, benchmarks, how they compare
    2 Estate and Systems/         this machine: profiles, shells, archives, inventories
    3 Enterprise Capability/      learning-solution and client capability notes
    4 Knowledge System/           the note standard itself, file-organise, harness audits
    5 Negotiation and Influence/  commercial and interpersonal decision procedure
    6 Spiritual Practice/         practice texts, procedures and study notes
    7 Personal Practice/          personal protocols and the psychology behind them
    LEDGER.csv                   the only non-Markdown file permitted here
  Support Folders/
    registers/   one <note_id>.sources.json per note
    index/       INDEX.csv, INDEX.md, REFINEMENTS.md, ledger_meta.json
    logs/        observations.jsonl, OBSERVATIONS.md, RENAMES.json
    sources/     converted/, originals/, MANIFEST.csv
    assets/      figures
    _pre-rewrite/  backups taken before a rewrite
    README.md    the charter
```

A reader opening the knowledge base should see notes and the two folders that hold them. Anything else at that
level — a stray `logs/`, a scratch file, a helper script's output — is a defect the next run inherits.

## Shelves: the rule for where a note goes

A note goes on the shelf of **what it is about**, not the shelf of where its source came from. A vendor whitepaper
about model routing belongs under `10 AI and Models`, not under Estate and Systems because it arrived in a systems
email.

- `1 AI and Models` — how models work, how they compare, what a curriculum or a hire should know.
- `2 Estate and Systems` — this machine and its files: profiles, shells, archives, registries, inventories.
- `3 Enterprise Capability` — learning-solution designs and client capability notes.
- `4 Knowledge System` — the note standard itself, file-organise, harness and runtime audits.
- `5 Negotiation and Influence` — commercial and interpersonal decision procedure.
- `6 Spiritual Practice` — practice texts, procedures and study notes.
- `7 Personal Practice` — personal protocols, the psychology they rest on, and source analyses behind them.

The numbering is single digits and sequential, so a new shelf is added as the next integer without touching an
existing name.

**A new shelf takes the next free number; never renumber an existing one.** The number is an ordering device for
sorting, not a taxonomy version, and renaming shelves breaks every path in an index, a citation or a mail written
before the change. If two shelves start overlapping, that is a merge decision for the owner, not a silent re-filing.

## The ledger

`Final Notes/LEDGER.csv` — one row per note, fourteen columns:

| Column | Read from | Meaning |
|---|---|---|
| `folder`, `file`, `bytes`, `words` | the filesystem | where it is and how big it is |
| `note_id` | the note's `**Note id:**` line | the identity the register and tokens bind to |
| `title`, `labels` | the note | its own headline, and the epistemic tags it actually uses |
| `sealed_refs`, `standing` | the note | how many sealed references, and of which standing letter |
| `share` | the note's frontmatter | `share-ready`, or `internal-only` when the note declares it |
| `kind`, `date`, `purpose`, `tags` | `index/ledger_meta.json` | the judgements: what shelf of work it is, when it was written, what it is for, and its retrieval handles |

Two files hold the machinery apart on purpose. `index/ledger_meta.json` carries the written purpose and tags, one
entry per filename; the script reads everything else from the note itself, so a drifted note cannot report a stale
byte count and a written purpose cannot silently disagree with the note's own labels.

```bash
python scripts/update_ledger.py            # rebuild the CSV
python scripts/update_ledger.py --check    # non-zero if any note has no purpose or tags
```

Run `--check` before reporting a new note as filed. A note with `UNWRITTEN` in its purpose column is visible in the
ledger on purpose: a missing description must surface as a defect, never as a blank cell nobody notices.

## Filing a new note

1. Write it to `Final Notes/<shelf>/<ISO date>-<Subject>.md`, titled so the name says what it is without opening it.
2. Give it a `**Note id:**` line. Renaming the file later is safe; changing this line is not, because every sealed
token in the note binds to it.
3. Add its purpose and three to six tags to `Support Folders/index/ledger_meta.json`.
4. `python scripts/update_ledger.py --check` then `python scripts/kb_index.py`. Both must be clean.
5. Run the three note gates (`audit_note_invariants.py`, `--share`, `depth_check.py`).

## Pitfalls

- **Matching registers by filename breaks on the first rename.** Match on the note's declared id; two names for the
  same note (a register slugified with hyphens, a file named with spaces) are not equal as strings.
- **A helper script can create a folder at the reading surface.** After any script change that writes into the
  knowledge base, list the top level and remove what does not belong — a `logs/` folder beside `Final Notes/` is the
  usual suspect, because a default path was written against the old layout.
- **Bulk renames need a map.** Write old-to-new to `Support Folders/logs/RENAMES.json` in the same run, verify each
  file's sha256 before and after, and resolve one sealed reference afterwards to prove nothing was orphaned.
- **`LEDGER.csv` is the one permitted exception to Markdown-only.** It is allowed by name in `kb_index.py`; do not
  widen that to `*.csv`, or the folder starts accumulating exports.
- **The index and the ledger answer different questions.** `INDEX.csv` is generated from the notes and proves
  registration and size; `LEDGER.csv` adds the human judgement of purpose and tags. Reporting one as the other
  misstates what was checked.
