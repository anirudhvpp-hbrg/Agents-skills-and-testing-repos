---
name: meeting-intelligence-archive
description: "Use when working in the Meeting Intelligence archive."
version: 1.3.0
author: Mitra Hermes
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [meetings, archive, transcripts, attribution, handover, knowledge-transfer]
---

# Meeting Intelligence archive

## When to Use

Use it when the task is any of these:

- reading or quoting a meeting — "what did we agree in <meeting>", "where does that stand";
- adding, normalising or re-indexing recordings;
- reporting counts, coverage or health of the corpus;
- handing the corpus, or an extract of it, to someone outside this machine;
- compiling what the corpus establishes about one subject — a tool, a client, a practice, a programme — into a single note;
- writing the requirements for a client or programme from its meetings (see Step 8);
- writing anything that cites a meeting as evidence.

```
C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\Meeting Intelligence\
```

The folder describes itself as sacrosanct: `README.md` fixes the tree shape, `INGEST.md` the intake path, `SCHEMA.md` the record formats. Read those three before writing anything there, then work through `mtg.py` rather than by hand.

## The layers and their one rule each

| Path | Holds | Rule |
|---|---|---|
| `raw/<YYYY>/<Month>/<yymmdd> — <Title Case context>.md` | the file exactly as received | immutable, sha256 recorded; one byte of drift fails the gate |
| `normalized/<YYYY>/<Month>/<yymmdd> — <Title Case context>.md` | one clean transcript: front matter plus `HH:MM` turns | generated only; `--rederive` rebuilds it |

One path shape, enforced since 2026-10-26: month names, not `MMDD`; `yymmdd —` leads the filename; no hash
in the name. `mtg.py check` fails any record whose name does not start with its date or that sits outside its
`YYYY/<Month>/`. Resolve a record from the manifest's path column rather than rebuilding the path by hand.
| `notes/` | schema-validated notes (decisions, actions, owners, risks) | currently empty; a note that fails `SCHEMA.md` goes to `quarantine/` with a written reason |
| `meta/manifest.csv` | 16 columns: hash to paths, date, client, attribution, status | append-only; the spine of everything |
| `meta/attribution.csv` | label to person, with the transcript line that proves it | one row per decision; new rows written by hand carry `decided_by: human` |
| `00-INDEX.md` | every record as one table row | derived from the manifest; regenerate, never edit |
| `CHANGELOG.md` | one entry per run | append-only |
| `mtg.py`, `daily.py` | the pipeline and its scheduled wrapper | stdlib only, idempotent, non-destructive |

Order of magnitude, to be re-measured and never quoted from here: ~3.5k records, ~1.3k normalised, ~5.7M words in the normalised layer.

## Step 1 - count from the manifest, never from the documentation

`README.md` carries a "Current state" table written on the day the archive was built. It goes stale within a day and is the most common source of a wrong number in a report. The manifest is the truth:

```python
import csv, collections
from pathlib import Path
B = Path(r"C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\Meeting Intelligence")
rows = list(csv.DictReader(open(B/"meta/manifest.csv", encoding="utf-8", errors="replace")))
print(len(rows),
      collections.Counter(r["kind"] for r in rows),
      collections.Counter(r["status"] for r in rows),
      collections.Counter(r["attribution"] for r in rows if r["kind"] == "transcript"),
      collections.Counter(r["client"] for r in rows).most_common(15),
      min(r["date"] for r in rows if r["date"]), max(r["date"] for r in rows if r["date"]))
```

For byte sizes sum `Path.stat().st_size`. `du` reports allocated blocks and `ls -h` rounds, so neither agrees with the manifest's own `raw_bytes` column; pick one method and name it. Whenever you quote a figure, say the day it was measured.

## Step 2 - run the gate before saying anything about health

```bash
cd "C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Meeting Intelligence"
python mtg.py check          # exit 1 on any finding; --strict also fails on warnings
```

It prints `records N . raw N . normalized N . notes N`, then every `ERROR` and `WARN` line, then `PASS`. Quote the ERROR count and the WARN count separately. "PASS" alone misleads: the normal state carries warnings for undated records and for dates parsed out of non-date filename digits, and a report that says only "the gate passes" has hidden every known defect.

`check` re-hashes every raw file, so it costs seconds, but do not call it inside a loop.

## Step 2a - the date is the field that lies

Four places carry a date and they disagree: the body's `**Date:**` line, the manifest `date` column, the
`YYYY/MMDD` folder, and the leading `yymmdd` of the filename or title. Authority runs body > column > folder >
filename. The filename is last because it is the one that invents years: a legacy name `290429-…` (29 April, year
dropped) is read by `mtg.py` as `yy=29`, so a folder of April-2026 notes appeared under `raw/2029/`. `parse_date`
looks for an ISO date in the header, then a 6-digit run in the path, then the first 6 digits of the filename — and
never reads `**Date:** 29 April 2026`. Since 2026-10-26 `parse_date` also reads `D Month YYYY`, validates every
candidate against the calendar and against today (a future date is refused), and the gate fails any record whose
filename or folder disagrees with its date column. The year-2029 class of error now fails loudly instead of
silently filing records under a plausible-looking year.

Run `scripts/audit_dates.py` before quoting any date, and before reshaping the tree. It compares all four sources
per record and reports future or impossible dates, folder mismatches and naming deviations, read-only.

How to read what it prints:

- **body and column agree, title differs** — the title is wrong. Export filenames carry the export date, a day or
  three off, or `000000`. Correct the title; leave the file where it is.
- **body and column differ** — the record is misfiled. Before moving it, search for the same meeting under its
  correct date by title tokens and by content: a wrongly dated record is almost always a duplicate of one already
  filed right.
- **future or impossible date** — a filename digit parse until proven otherwise. Check the body before repeating it
  to anyone.

Correcting one is a supersession, never a move-and-copy: set `status: superseded` and `superseded_by` to the hash of
the record that stands, move the file to its true folder, update every path column, add one CHANGELOG entry, then
`mtg.py index && mtg.py check`. The whole procedure, the naming convention and the bulk-rename recipe are in
`references/date-and-naming-integrity.md`.

## Step 3 - read one meeting

`00-INDEX.md` row to `normalized/YYYY/MMDD/<hash8>-<slug>.md`. The front matter answers what a reader would otherwise guess: `date`, `title`, `source` (twinmind/wispr/teams/zoom/other), `source_file`, `hash_raw`, `attribution`, `speakers`, `client`, `lines`. The body is one line per utterance with `HH:MM` kept, turns neither merged nor reordered, chrome removed. It is evidence, not a summary: do not paraphrase it anywhere a reader could mistake the paraphrase for the record.

## Step 4 - add material

```bash
python mtg.py add <file-or-folder> --source <label> [--move]    # hash, copy into raw/, manifest row, changelog
python mtg.py migrate <inbox-root> --source <label> [--limit N] # same, recursive over .md
python mtg.py normalize [--limit N] [--rederive]
python mtg.py index
python mtg.py check
python daily.py            # intake + normalise 200 + index + gate, scheduled 07:00 IST
python daily.py --check    # gate only, strict
```

Intake is hash-keyed so re-running is free; normalise only touches transcripts with no output yet; check is read-only. Nothing here deletes: a superseded file stays and the manifest records what replaced it.

`daily.py` skips an inbox that is not present. One of the two legacy inboxes has been relocated off this machine, so if new material stops arriving, inspect `INBOXES` in `daily.py` before inspecting the transcripts: the run prints `[skip]` for the missing root and still exits clean.

## Step 5 - attribution is the rule that gates every quote

Every transcript carries `attribution:` as `resolved`, `partial` or `unresolved`. Quote a person only from a `resolved` transcript, or from a `partial` one where that person's label is specifically mapped. Never from `unresolved`, never from context or plausibility: a confidently misattributed line from a client meeting is the worst failure this archive can produce.

Roughly eight in ten transcripts are unresolved, so expect to quote "the room" far more often than a named person, and say so rather than reaching for a name. To resolve a speaker, append a row to `meta/attribution.csv` with the timestamped transcript line as `evidence`, set `decided_by: human`, then `normalize --rederive`.

Even `resolved` is weaker than it sounds. Check the `decided_by` and `confidence` columns before you call any attribution solid: the existing rows were mapped by pattern at low or no confidence, and none was confirmed by a person. Say so in one line whenever you quote a named speaker. And in `resolved`/`partial` files the normaliser has already swapped the label for the name in the body (`HH:MM Anirudh: ...`). So to find one person's turns, match the name at the start of the line; do not look up `Speaker N` through attribution.csv.

To mine one person's voice, method or style across the corpus, follow `references/person-voice-mining.md`. It covers what to extract for Anirudh (framing, models, equations, frameworks and introspection, in English, without his spoken tics), building and deduplicating the attributable pool, a verdict for each file, how to split the reading across parallel readers using a brief file, checking quotes, and turning the reading into a deterministic voice engine (plan, fill, check) fitted on his Sent mail and validated against mail written to him.

Never assume a `resolved` label is right. In practice, around one in five "resolved" dialogue files carries Anirudh's label mostly on another person. Files where 100% of the lines carry his name collapsed every voice onto him. Filter line by line on content: a line that addresses him by name, or speaks as the client or CAM, is not his.

## Step 6 - the gaps that belong in any report or handover

Say these unprompted; each changes how the corpus may be used.

- The `notes/` layer is empty: no structured decisions or actions exist, so "what was decided" needs a model reading transcripts, not a query.
- Around a thousand imported `legacy-note` files sit in `raw/` as unstructured text: useful context, not citable structure.
- A normalisation backlog of roughly a thousand transcripts is raw-only: readable, but without front matter.
- Tens of records are undated, and a future date in the manifest is a filename digit parse until the body says
  otherwise: read the `**Date:**` line before repeating any date from this archive.
- These are speech captures, not minutes: Hindi and English mix mid-sentence and recognition errors are present. Where exact wording matters, the recording outranks the transcript.
- Client tagging is a regex over the title and the first lines of the body, so every per-client count is a floor.
- No redaction: commercial figures, names and internal escalations are in clear text.

## Step 7 - transfer notes: two genres

"Transfer note" names two different documents here. Decide from the object the request names, not from the word:

- **A package is named** — a download, a folder, an archive, a zip. Then it is a handover note: what ships, how
to open and run it, what it will not do. It lives at the package root as `TRANSFER.md`.
- **A subject is named** — a tool, a client, a practice, a programme. Then it is a knowledge note: everything
the corpus establishes about that subject, dated, with an evidence index. It lives in
`C:\Users\aniru\Downloads\Mitra Artifacts\` and nowhere else.

A request phrased as "a transfer note on X I can give anyone related to X, how to use it, what the features are,
how it can be leveraged" is the second genre: the reader is deciding how to use the subject, not how to open a
package. Building the first when the second was asked for is the expensive mistake — it re-describes the corpus
the recipient never receives.

For the handover note: file it at the package root beside `README.md`, leave it out of the manifest (it is
documentation, not a record to be hashed, and a row for it would appear in `00-INDEX.md` with no meeting behind
it), keep one copy inside the package, and copy it to `Mitra Artifacts` with a date-prefixed name — that folder
is the owner's default home for every artefact, and the in-package copy is the one that travels.

Both genres are specified in `references/transfer-note-skeleton.md`: nine sections for a package handover, and the
subject note in two variants, plus the extraction recipe. The subject note splits by what the reader has to do
with it:

- **2A · dated compilation** — the reader will audit, challenge or defend a claim. Eleven sections, a source date
  on every row, a coverage-and-confidence close, an explicit *not established* list.
- **2B · capability note** — the reader will use, teach, onboard or design around the subject. Nine parts, no
  dates, no evidence table, no references in the body; the work of grounding stays in your build, not in their
  document. Reach for this one unless the reader is auditing.

**The capability note's style law.** This genre has been corrected repeatedly, so treat the following as fixed
rather than as a matter of taste:

- **Positive, direct, non-confrontational.** Describe what the subject enables and how to get the most from it. Do
  not organise the document around failure modes, "what it will not do", or what kills adoption. Constraints are
  properties to work with, carried in one short section late in the document ("working with its grain"), never a
  deficit list.
- **Elaborate the features, not persona scenarios.** Give each capability the same five beats — what it is, what it
  does, where it shines, how to use it, what you get. Drop illustrations anchored to one function (a CFO
  challenging a figure, a partner reading one page): they narrow a general note and read as invented. Illustrate
  with the material the capability works on and the output it produces, so the note reads true in any function.
- **No schedules and no coverage statistics.** No day-by-day ramp, no week-one/month-one staging, no adoption
  percentages. Express fluency as practice at three levels (personal craft, team practice, organisational memory),
  never as a calendar.
- **Context-agnostic usage.** A "ways of working, in any context" section earns its place; a worked example tied to
  one practice does not. Where a concrete example is unavoidable, keep it about the material — a document set, an
  extract, a thread — never about a named role's opinion.
- Close with a chooser table ("if the task is X, reach for Y") and a one-block quick reference: what it is, the
  capabilities, the loop, the habit that compounds.

Platform facts for a ChatPwC or Copilot subject note are condensed in `references/pwc-ai-tooling.md` — entitlements,
the capability surface, the agent surfaces, the adoption split. Start from that file rather than re-deriving from a
thousand passages, and re-verify every feature against a live account before the note depends on it.

The non-negotiables either way: every number measured the same day (and, in 2B, the measurement does not appear
in the body — it goes in the message that accompanies the file), a limits section that carries each gap in Step 6,
and a confidentiality paragraph where the material is client-confidential. Only 2A carries the evidence section
with dates and provenance.

## Step 7a - consolidate a draft by verifying its provenance

When the owner pastes a draft and asks you to "go through the transcripts and consolidate it", the draft's stated
provenance is a hypothesis, not a map. Verify it before writing, and report the corrections in the reply rather
than absorbing them silently.

1. **Find the meeting by content, not by title.** Titles here are ASR-derived and unreliable: the subject gets
   mangled (a ChatPwC walkthrough landed as "Chat BWC") and some files are named after the participants instead of
   the meeting. Grep `raw/` and `normalized/` for two distinctive terms that must co-occur — a product name plus a
   feature, or a feature plus a person — then read the file that answers.
2. **Check who was actually on the call, and when.** Grep the transcript for each person the draft credits. If they
   are mentioned but never speak, they were on a different session; a passing "last time when we did it with X"
   names an earlier meeting, not this one. Quote the date and the span the conversation actually occupies.
3. **Compare the draft's capability list with what was demonstrated, then look for what it omits.** Read the
   transcript whole before writing. The omission that costs most is a whole surface — a marketplace, a prompt
   library, a connector — which no amount of prose editing recovers once the structure is fixed.

Two traps that distort a duration or a date claim:

- The front-matter `duration` is the capture window, not the meeting. A 2h14 header can sit over a call that ended
  after 59 minutes: trust the last spoken `HH:MM` in the body and the point where thanks are exchanged.
- `start`/`end` and `recorded_at_twinmind` diverge whenever the recorder keeps running after everyone leaves. Use
  the span the conversation fills.

## Step 8 - requirements for a client or programme

When asked to "write the requirements on <client/practice>" from the meetings, follow `references/client-requirements-extraction.md`. In short:

1. Find every hit with a tight pattern plus the ASR spellings of the name.
2. Read the one client-facing call whole, and only the subject passages from the internal calls.
3. Pull the client's own deck or request email, found through `memory_search`, because it usually lives outside the archive.
4. Write tables that separate what the client stated, what we proposed, and the gap between their deck and their call.

## Step 9 - "status of X" from mail plus meetings

When asked for the full context or status of a programme, track or person from Gmail and the archive together:

1. Mail gives the dated commitments and who owes what (see google-workspace, "Gmail research across a thread"); meetings give the reasoning, the technical detail and the tone. Build one timeline from mail and attach the call passages to it.
2. Search names under every ASR spelling (a PwC technical lead appeared as Divyanshu, Divanshu, Diyanshu and Diwyanshu) and the subject under its variants ("agentic automation", "agent automation"). Get the true spellings from the mail headers and signatures first.
3. Grep `normalized/<year>` for the pattern, then print only the matched lines with one line of context, capped in width; the Hindi/Kannada transcripts are long and a whole-file `cat` floods the context.
4. A named person is safe to attribute on an `unresolved` transcript only when the call itself introduces them by name on the recording. Say that this is the basis and that the archive's attribution table is unresolved.
5. The archive lags the day: the newest folder is usually yesterday. If the user pastes today's call, treat it as the source for today, mark the speaker mapping as inferred, and list it as not in the archive.
6. Close with the conflicts between what mail committed and what the latest call said, and with what is promised but has no draft or date anywhere. Save the note per the Mitra Artifacts rule.

## Step 10 - Colleague profile, resume and transition cross-analysis

When analyzing a colleague's career trajectory, resume/profile positioning, or resignation/handover dynamics against meeting records:

1. **Resolve aliases across informal speech and formal documents.** Spoken transcripts frequently use colloquial aliases, honorifics, or Kannada/Hindi forms ("ಅರ್ಜುನ್ ಅವರೇ", "Arjun", "Arjuna") while formal resumes, HR rosters, and client lists cite the official name ("Nagarjuna S", "Nagarjuna Srinivasamurthy"). Map these upfront before querying.
2. **Contrast sanitized resume claims against verbatim transcript reality.** Resumes tend to flatten technical depth into generic management jargon (e.g. "Senior Project Manager", "delivery lead", "TNA/ADDIE frameworks"). Dig into 1:1 discovery transcripts to surface real engineering contributions (e.g. batch scripting, VBA/Power Automate prototypes, outlier metrics, QMS queue balancing, technical PMO rescue) and deliberate resume omissions (e.g. non-technical undergraduate degrees like B.Com omitted due to perceived pedigree bias).
3. **Trace organizational exit and transition drivers.** Extract the real push/pull factors: under-appreciation of core executors, commercial friction (e.g. irrational lab revenue recognition, margin distortion), executive pressure, client escalations handled on personal face value, and strategic career repositioning (e.g. moving from a thankless delivery trap to technical program/solutions architecture).
4. **Structure the analysis by contrast.** Present: (a) Document Profile Findings (what the resume states/omits), (b) Conversational & Technical Reality (ground truth from verbatim calls), (c) Exit & Transition Dynamics (timelines, leverage, notice periods, and interpersonal friction), and (d) Actionable Positioning Recommendations.

## Step 11 - Executive mental model deconstruction and multi-order positioning

When evaluating an executive decision-maker to position a candidate (or yourself) for hire, sponsorship, or role transformation, superficial transcript analysis (summarizing recent meetings or quoting tactical rules like "cap calls at two") fails. Follow `references/executive-mental-model-and-positioning.md`.

In short:
1. **Deconstruct the five underlying cognitive layers:** (1) Epistemology of competence (how they evaluate talent: autonomous "observe & absorb" vs hand-holding), (2) Crisis demeanor filter (stoic "respond vs react" under delivery pressure; anti-gossip/anti-politics), (3) Pragmatic anti-theater filter (visceral rejection of academic bloat, methodology matrices, and slide decks; preference for concrete prompt workflows and sandboxes), (4) Commercial gatekeeping (IP protection, SOW boundaries, gross margin defense), and (5) Talent taxonomy (historical archetypes of who they value vs dismiss).
2. **Apply multi-order positioning:**
   - *1st Order (Tactical):* Rebuild the resume and narrative to purge toxic operational/academic markers and match target capability definitions.
   - *2nd Order (Evaluative Risk Calculus):* Neutralize the hiring executive's specific unstated fears (e.g. down-routing an architect into delivery operations, fear of unbilled pre-sales drag).
   - *3rd Order (Systemic Equilibrium):* Protect the executive sponsor's credibility, candidate career trajectory, and prevent post-hire role regression.
3. **Deliver an actionable dossier:** Structure the complete work product as a date-prefixed folder under `Mitra Artifacts` containing the executive thesis, forensic analysis, cognitive model, risk mitigation matrix, overhauled resume, candidate interview playbook, and direct sponsor pitch note.

## Pitfalls

- Never bulk-rename a permutation in one pass. When 30 records swap names inside a folder (the plain name moving to
the fullest rendering, the others taking `(2)`, `(3)`), a loop that skips "destination already exists" silently
strands files while still rewriting the manifest — 27 files were left on temp names and two rows claimed one path.
Park every affected file to a temp name first, keyed on content (raw: sha256 against the manifest hash; normalised:
the `hash_raw:` front-matter line, because a normalised file's own hash never equals the record hash), then land
them, then write the manifest. Verify afterwards: file count == row count, 0 hash drift, 0 orphan temp names.
- Never derive or repeat a date from a filename, a folder name or a title. A six-digit prefix that is not a real
  `yymmdd` parses silently into a real-looking year, and the error then propagates into the folder tree, the index
  and every report built on it. The body's `**Date:**` line is the record's own claim; use it, and report the
  disagreement when they differ.
- Before moving a mis-dated record, search the archive for the same meeting under its correct date. A record in an
  impossible year is usually a duplicate of a correctly filed one, and the right action is to supersede it, not to
  file a second copy beside the good one.
- In a discovery call, our side's pitched formats (cadence, hands-on ratio, assessment levels, track splits) are not client requirements just because the client did not object. Label them as proposed and record the client's reaction; an earlier artifact that calls them "stated" must be corrected, not reused.
- A volume claim in a handover ("N records touching pricing", "N design records") must be an exact title match on the manifest, with the basis named. Approximate or body-text figures drift by a factor of two against a title match (590 claimed versus 426 measured for costing/pricing/proposal/RFP), and the recipient checks exactly these numbers first. One script run settles it.
- Count passages per layer and report the pair. `rg -o` emits one line per occurrence, not per matching line, so an occurrence count inflates the coverage claim; and `raw/` and `normalized/` hold the same meeting twice, so summing the two layers double-counts every normalised meeting. Count files and matching lines separately in each layer and say which layer each number belongs to — that pair is the coverage claim.
- Date every claim lifted from a transcript, and for a product or tool add the re-test cadence to the note. Capability statements in this corpus expire: a feature was absent in one season's sessions and present-but-off-by-default in the next, so an undated compilation hands the reader a fact that is already wrong. The corpus's earliest dated passage also bounds the claim — "since <month>" requires checking the first mention, not assuming a year of coverage.
- Quote the word count with its basis: 5.66M words is whole files including front matter; stripping front matter gives 5.60M. Either is defensible, an unstated one is not.
- Write the transfer note as `TRANSFER.md` from the start. A parallel draft under another name (e.g. `TRANSFER-NOTE.md`) plus its html and pdf leaves three duplicate files in a folder whose whole purpose is one canonical copy; retire the drafts out of the archive rather than deleting them. The same rule governs subject notes in `Mitra Artifacts`: one date-prefixed file per subject. When a full rewrite is refused because the file was only ever read pagewise, replace the content of that file (read it whole first) or write the revision and retire the earlier copies in the same pass — three variants of one note, each answering a different correction, is the failure this rule exists to prevent.

- When a document's provenance does not survive a grep, correct the document and say so plainly. A wrong session
  date or a wrongly credited participant is the first thing the recipient checks and the last thing an editor
  thinks to re-verify.
- Never walk the whole Dropbox root. The tree is hundreds of thousands of entries; a recursive search from `~/Dropbox` exhausts the foreground time limit and returns nothing usable. Point `search_files` at the archive path, or answer from the manifest, which is one file.
- When locating transcripts or personal artifacts by filename across user home or large trees, pass target='files' with pattern='*name*'. Defaulting target='content' with regex pattern='.*' and file_glob triggers an exhaustive full-tree content scan, timing out or returning 0 matches.
- Do not hand-edit `00-INDEX.md`, `meta/manifest.csv` or anything under `raw/`. Regenerate instead: `check` fails on hash drift and on an index row with no manifest row behind it.
- A note needs `schema_compliant: true` in its header or the gate rejects it, even though the example in `SCHEMA.md` does not show the field.
- Build any download outside Dropbox. The archive sits in a synced folder, and a multi-hundred-megabyte zip written in place adds a full sync pass. Build it under `Downloads`, or hand over a link, and say where it is.
- A filtered client slice must ship with its filtered `manifest.csv`, or the extract arrives without provenance and cannot be checked.
- `ls -h` rounds and `du` counts blocks: when the manifest and the shell disagree on size, the manifest's `raw_bytes` column is the one a reader can reconcile.
- There is no pandoc on this box. To ship a printable copy, generate a styled HTML beside the markdown (outside Dropbox) and print it with `chrome.exe --headless=new --no-pdf-header-footer --print-to-pdf=<archive>\TRANSFER.pdf <file.html>`; a 250-line note lands at about 9 A4 pages.
