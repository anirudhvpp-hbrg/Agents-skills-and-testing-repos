# Heuristics from practice

Rules learned by doing this work and being corrected for it, not rules copied from the doctrine. Each carries the incident that produced it, because a heuristic without its evidence becomes folklore.

## A. Depth is not structure

**A1. A gate measures structure. Depth is a separate property with its own measure.** A note can carry every heading, table, label and conditional and still be a template. When the owner says a note is not detailed enough, believe the note, not the passing gates.
*Incident:* the exemplar passed all six invariant gates at 11 KB, 1.3x its source, and was rejected. Rebuilt to 2.9x with the mechanism broken out step by step, a failure named per step, two worked examples and a failure catalogue. `scripts/depth_check.py` exists because of this.

**A2. Depth work is additive, and provable.** Never shorten a note to deepen it. Insert, then prove insertion-only: the pre-insert bytes reproduce the old file exactly and `rewrite_check.py` shows no number lost. Nine notes were deepened in one pass with zero edits to existing lines.

**A3. A table, diagram or code block without a paragraph is a defect.** The anti-pointer doctrine forbids pointers; the mirror failure is the wall of tables. Every scaffold needs a sentence before (what it shows) and after (what it means). The prose rule in `depth_check.py` is what keeps a note readable.

**A4. Constructed numbers belong in a labelled section.** A worked example with round figures is legitimate and often necessary; a round figure in a claim row is indistinguishable from a measured one. Label the section constructed and say which numbers are not the source's.

**A5. A survey, a talk or a protocol is not measurement, and the note says so first.** When the source asserts scores, statistics or psychology without running anything, the verdict names that limit and every borrowed figure carries its own label; the note never inherits the source's authority by restating its numbers in a confident voice. The test is whether the note would survive being read next to the source: if the reader cannot tell which sentences are the source's claims and which are verified here, the note is not honest yet.

**A6. A status reconstruction is shallow when it omits the work.** Versions, hour headlines and open approvals are not a start-to-end page. Include the modules, re-add the totals from the rows, and class the first ask as present, narrowed or absent. A change table inside the artifact compares it to its previous draft, not to the original requirement. A level card that does not add to the module rows is a defect; quote the rows.
*Why:* byte count and a governance spine can both pass while the reader still cannot see what the program teaches.

## B. Gates and checkers

**B1. Prove a gate fails bad input before you trust a pass.** Three must-fail fixtures and one must-pass, run before use: the discipline in skill `prove-gate-first`. The calibration record for these gates is below. An uncalibrated gate's pass is not evidence.

**B2. When a gate fails a note, ask which one is wrong first.** In one session four of six gate failures were checker defects: a provenance regex matched a frontmatter tag, a PowerShell splat read as a social handle, the failure-table counter ran to end of file, and the claim-label vocabulary omitted BACKGROUND, ASSUMED, SPECULATIVE, VALIDATED and OPERATIONAL, five of the eight-class lattice. Fix the checker when the note is right; never edit a true note to satisfy a broken gate.

**B3. Widen a vocabulary only with tokens the domain actually uses.** The label regex accepts the full eight-class lattice; it does not accept topic nouns. If a legitimate token is missing, add it and re-run the calibration fixtures. If a claim has no token, that is a fact about the claim.

**B3b. A style checker's abbreviation list must not swallow the end of an ordinary word.** `style_check.py` neutralised `al.` (for "et al.") wherever it appeared, so `material. The article…` became one 48-word sentence and inflated the long-sentence share on notes that were already fine. Match abbreviations only when no word character precedes them. Two rewrite-batch gates were wrong for the same reason on the same day: `rewrite_check.py` stripped worked-example sections from the rewrite only, so every number that legitimately lives in a worked example was reported lost.
*Incident:* five spiritual-practice notes, 2026-10-23: `54,` reported lost although present; long-sentence share overstated on two files. Both fixed in the scripts, then the whole batch re-run.

**B4. An exemption must be declared in the artefact, not arranged in the tool.** Notes whose subject is their own identity cannot be made share-clean without destroying the evidence. They carry `share: internal-only` with the reason in frontmatter, and the gate reads that declaration. A note special-cased inside the checker is a note whose status nobody can audit.

## C. Identity, tokens and names

**C1. Sealed tokens bind to the note id, not the filename.** Renaming a file is free; changing `**Note id:**` breaks every sealed reference in it. Rename files freely, never ids, and match registers by the declared id.
*Incident:* 22 notes were renamed into one flat folder with all 132 sealed references still resolving, because ids were left alone.

**C2. The note states its own id.** Every note carries `**Note id:**` in its first lines. Three monographs lacked it, which is how the index lost them when their files were renamed.

**C3. File names are `<ISO date>-<Subject>.md`, with the date taken from the note.** Date first so a folder sorts by time; subject in the note's own words; no spaces so scripts and sync are safe. Use the note's own created or prepared date; do not stamp today's date on work done a month ago.

**C4. Keys never travel with the ciphertext.** Registers live inside the knowledge base; the key lives outside every synced tree at `C:/MITRA/vault/keys/sources.key`.

**C5. Never let a worker mint a sealed reference.** A child writing a note leaves one fixed sentence where the reference belongs — that source identity is sealed and the reference is inserted at registration — and the parent registers the source, mints the token with `source_register.py tokens`, and inserts it into that sentence. A worker that invents its own token produces a note that reads as sealed and resolves to nothing, and the failure is invisible until someone asks where a claim came from.

**C6. The register file holds refs and ids, not tokens.** `*.sources.json` carries `id`, `ref`, `name`
and `standing`; the sealed token is derived from the note id and the source, and is only visible
through `source_register.py tokens <note_id>`, which prints token, `SRC-n` id and standing letter on
one line each. Read the token map from that command and join it to the JSON by id; a script that
looks for a `token` field in the JSON dies on a `KeyError` after it has already registered sources.

## D. Moving things and keeping ledgers

**D1. Every move is verified, or it did not happen.** Count in equals count out and every SHA-256 is identical before and after. A rename inside one volume moves zero bytes; a cross-volume copy-verify-move is a different job with different failure modes. Never report a move from the command's own success message.

**D2. A ledger is generated from the artefact plus a small file of judgements.** `LEDGER.csv` reads folder, file, id, title, kind, date, labels, sealed references, share status, bytes and words from the note, and purpose and tags from `Support Folders/index/ledger_meta.json`. `--check` exits non-zero while any note has no written purpose or tags. A hand-maintained ledger drifts by the third week; a fully generated one says nothing a reader needs.

**D3. Keep the reading surface separate from the support material.** Notes in one place; registers, index, logs, sources, backups and charter in one `Support Folders/` below them.

**D4. Group by subject, not by source.** Numbered shelves, single digits so a new one can be inserted without renumbering. A note goes where its subject lives, not where its source file lived.

**D5. A subject that no shelf covers takes the next number; it never widens an existing shelf.** Adding `7 Personal Practice` is one line in the charter and one row in the layout reference; filing a personal protocol under influence or spirituality to avoid a new folder makes both shelves wrong and the note harder to find. Renumbering existing shelves is worse than either: every path in an index, a citation or a mail written before the change breaks at once.

**D6. The note is finished only when it says where the source went.** When the owner couples the note with a disposal ("once notes are created, move these to X"), the sequence is note, gate, move, patch. Write the disposition into the provenance section in the same session: the shelf, that nothing was deleted, and that the material can come back. Pick the tool by the shelf — `to_delete.py` for the deletion shelf because it zips, verifies sha256 per entry and logs the batch; `highway --move --verify hash` for a dump or working folder. A note that still says "the set exists in three places here" after one of them moved is falsified by its own subject, and a reader who catches that discounts the numbers in the body.
*Incident:* a five-file note claimed three copies, then the third was moved to the shelf in the same session; the note needed the count corrected and the move recorded before it could be filed.

## E. Delegation and the local toolchain

**E1. Give a worker the gate commands as the acceptance test, then verify its claims yourself.** A brief that says rewrite these notes produces prose; a brief that names the three commands and demands per-file numbers produces work you can check. Then check it: in one batch a worker reported a completed rewrite while one file edit had failed, and another used a path that differed from the real one by a single space.

**E2. A path in a brief is a claim, not a fact.** Open the folder before trusting it. Folder names in this estate really do contain double spaces.

**E3. Never put a regex-bearing edit in a bash heredoc.** Backslash sequences are mangled between the heredoc, the shell and the file, and the failure arrives as a SyntaxError halfway through a rewrite. Use the patch tool for anything containing backslashes, or build the string with chr().

**E4. Foreground terminal calls stop around 180 seconds on this machine.** Any scan, sweep or corpus job longer than that belongs in a background process writing to a file, or in a builder script that runs file by file.

**E5. When the owner says not detailed enough, answer with a number and one rebuilt file.** Not a promise, not a plan. One note rebuilt to the bar, measured, plus the measure that says how many others fall short. That is what turns the complaint into a standard.

## Calibration record: 2026-10-23

Fixtures live in `cache/scratch/calib/`; the must-pass reference is the negotiation note in `Final Notes/`. Each gate must fail all three negatives and pass the positive. Re-run before trusting any gate after a change.

| Gate | B1 bare universality | B2 neighbour evidence | B3 topic-noun bait | D1 dirty share | G1 genuine note |
|---|---|---|---|---|---|
| `audit_note_invariants.py` | FAIL | FAIL | FAIL | - | PASS |
| `audit_note_invariants.py --share` | - | - | - | FAIL | PASS |
| `depth_check.py` | THIN | THIN | THIN | - | ok |

A gate that passes a B-fixture is decoration: stop, fix it, and do not report its verdicts until it fails them.

## F. Plain language at high verbosity

**F1. Verbosity and plainness are not opposites, and the owner wants both.** A deep note that a busy reader
cannot follow has failed. The style contract lives in SKILL.md §8.3 and is measured by `scripts/style_check.py`:
mean sentence 14-22 words, at most 15% over 30 words, passive at most 15%, no filler vocabulary, paragraphs of
2-4 sentences and never more than 7, headings that state what is coming in 12 words or fewer, and a first
paragraph of 120 words or fewer that carries the verdict.

**F2. Do not pass the style check by making sentences choppy.** The 14-word floor catches the over-correction.
Split a 40-word sentence into two of about 18; join two very short sentences with a comma and a conjunction.

**F3. Never reflow a whole file with a script.** A regex rewrap that joins wrapped lines merged headings into
prose and cut a note's heading count from fourteen to seven. Edit paragraph by paragraph, matching the exact
text you intend to replace.

**F4. Two bars move together.** The depth contract's prose rule counts a paragraph of 40+ words, because the
style contract caps paragraphs at four short sentences. A note cannot satisfy one by breaking the other.

## G. Gate calibration: three defects found on a document-corpus note (2026-10-25)

**G1. A note about documents counts in document units.** `quality_score.py`'s facts measure could not see
words, slides, sections, paragraphs, headings, figures, pages, cards, rows, tables, sources, artefacts, copies,
references or screenshots, so a 9,000-word note carrying ninety measured counts scored ten facts and failed
verbosity at 0.82. The unit list now carries them, on the same rationale as the earlier humanities additions.
Corpus pass rate 22/27 to 23/27: monotone, nothing lowered.

**G2. `depth_check.py` takes the first heading matching `claims|evidence`.** Any earlier sub-heading containing
the word "evidence" ("three evidence levels") makes the claims gate read the wrong section and report zero
claims while a twelve-row labelled table sits in section 7. Check the heading order before believing a zero.

**G3. `source_register.py scan` used to treat the register's `sensitive` prose as identity.** Registering
"file name and path" made `path` and `file name` leak patterns and produced 322 findings of ordinary
vocabulary. Identity is the ref, the name and its tokens; `sensitive` is a note to the author, not a pattern.

**G4. A scripted sentence splitter buys the style contract and costs the prose.** Two rule-based passes on a
52 KB note cleared the style bar and left eight defects: capital letters dropped after a split, and fragments
such as "That two thirds of developers are frustrated, has a stronger reason". Read every changed sentence
afterwards; no gate sees either defect. Split at `, and` / `, which` / `, so`, never inside a relative clause.

**G5. One gated table per section.** `depth_check.py` concatenates every table row inside the claims section
and expects a label on each, so a second table placed there — a ledger of review entries, a measurement, a
delta — offers its own header row as an unlabelled claim and fails the gate. Give each table the section that
owns its subject: the review ledger to the protocol section, the measurement to the arithmetic section.

**G6. Name the artefact by what it is to the reader, not by what the file is.** `quality_score.py` fails a note
whose sentences take a source word as subject above 3%, and "the brief says", "the review reports", "the
document holds" on every line pushed two notes to 20-25%. Calling the same artefact "the design", "the
edition" or "version two" cleared both and read better, because the note then has a subject of its own. The
measure was right about the prose, not merely about the count.

**G7. Register entries take neutral handles.** `scan` tokenises the register's `name` field, so
`--name "essay, 1,702 words"` makes `essay` and `words` leak patterns against every sentence that uses them,
and produced 238 findings of ordinary vocabulary on a note with no identity in it. Use `--name P01` and put the
description in `--what`, which the scan does not read. A name taken from a URL, a page title or a
document heading fails the same way, because its words are the domain's own vocabulary: an entry
named after a project's documentation page turned `project`, `skills` and `standard` into leak
patterns and produced 90 findings on a note that held no identity at all.

**G8. Count before you claim, and re-count after every edit.** A sentence about a document's structure is one
command away (`grep -c '^## ' <file>`, `wc -w <file>`) and was wrong twice in one note: ten sections claimed as
eleven, and "four added, none removed" when one section had been folded away. The reader who checks a revision
count is the reader the note is for.

**G9. A provenance claim ages with the artefacts.** When a note states how many copies exist and where, and a
copy then moves to the deletion shelf, patch the note in the same session that moves it. Otherwise the note is
wrong about itself on the day it is filed, and a reader who catches that discounts the counts in the body.

**G10. A note on a dated artefact dates itself, and carries an overlay of what has moved.** Two notes
filed from older material — a lab manual from five years back, a capability map from the middle of
last year — were accurate readings of their sources and misleading as current advice: the toolchain
had reached end of support, a command the labs teach had been removed, and the credential practice
they demonstrate is now blocked by default at the platform. The owner's correction was one line:
make it current. The form that satisfied both readings is a final numbered section: how many
assumptions moved, a table of assumption / standing now / replacement, and what to do differently,
with every current record registered at S standing and dated. Do not rewrite the body to today's
facts — the note's value as at its date is exactly what a rewrite deletes — and do not file a
dated note without the overlay, because a reader cannot tell from the prose that the material has
aged.

**G10b. When the artefact's successor already exists in the estate, the note is a version, and says so in its
verdict.** An overlay answers "what has moved in the world"; a superseded artefact needs one sentence more,
because the reader's first question is whether to apply it. Name the successor, name the artefact as version
one, and keep the note's value as the record of what the system was — its tokens, its grammar, its invariants —
without presenting any of it as current law. A note on a live artefact states which version it describes;
a note on a retired one states what replaced it.

**G11. Byte totals come from the file system; class subtotals must reconcile to the total.** A folder summary
reports allocated blocks, not content, so a note that quotes it is wrong by the block slack, and a decoded
string's length is not the file's size either — a decode that replaces bytes shortens the count. Measure each
file (`Path.stat().st_size`, or `sha256sum` output) and sum those. Then add the class rows of the coverage map
back up against the total before filing: a three-figure mismatch between two subtotals that both looked
plausible is invisible by eye and is the first thing a reader re-adds.
*Incident:* one note stated 664,575 bytes for a folder whose twelve files sum to 650,954, and a logo-set
subtotal of 122,895 against 125,888, because the first figure came from `du` and the second was copied rather
than added. Both were corrected after the files had moved, from the destination copy.

## H. Scoping before writing, and two register and format mechanics

**H1. The note's size class decides whether it can clear verbosity, and the class is knowable before writing.**
Six notes written from six folders landed between 3,575 and 4,496 words and scored verbosity 0.55 to 0.69
against a 0.90 bar, while exemplars of the same standard sit near 6,000 words and 0.91. The scorer pays 0.40
for words against a 6,000-word target, 0.20 for 90 number-and-unit facts, 0.30 for the share of sections
carrying prose and 0.10 for ten sections, so no amount of good prose buys back the length term. Judge the
register from the source before writing: a 900-word source supports a 4,000-word note and will fail the bar
honestly; a 40-slide deck, a 21,000-line codebase or a 219-file corpus supports 6,000. State which it is in
the first line of the plan.
*Incident:* six folder notes in one session, every one clean on the pointer audit and the depth contract, every
one failing quality on size alone; the retrofit fixed structure and could not fix size.

**H2. A two-column table scores zero against the gates that ask for three.** The pointer audit's concept ledger
accepts two columns; `depth_check.py` wants three and counts only rows that have them. Build every gated table
with its column count decided first: coverage map 4, ledger 3, unknowns 2, failure 3. Retrofitting a column onto
nine tables in six notes costs more than writing them right once.
*Incident:* the same six notes scored "definitions 0" against a ledger that was fully populated.

**H8. A wide sheet hides its rubric band beyond the columns you printed, so read the full column extent before claiming an absence.** A 53-column evaluation workbook whose first nine columns hold the scores also carries a five-category competency rubric in the category band above columns ten to twenty-nine, with weights 5, 20, 20, 10 and 25 out of 80 and a one-to-five scale printed in its own first row. Reading the first nine columns and reporting "no such rubric exists" was wrong, and the correction cost a rewrite.
*Rule:* print the whole header row and the merged-cell ranges, not the first N columns, before saying a table is absent.
*Incident:* the Harman note asserted the four-part rubric was missing; the mirror pass found it in the same file's columns ten to twenty-nine and the note had to be corrected, which is the only defensible way to record it.

**H9. A note describes an artefact; it does not let anyone rebuild it. The archive needs a manifest and a mirror, not just prose.** Measured across 50 notes and 232 registered sources: 15.1% of sources carried a SHA-256, 52.6% were recorded as neutral handles with no path, 3 of 50 notes mentioned a manifest, and coverage of source bytes ranged from 0.004% to 165% — four orders of magnitude, because note length was a writing decision and not a coverage rule. The fix is three layers per note: `MANIFEST.csv` (path, bytes, SHA-256, extension, mirror flag), a `mirror/` of extracted text for every machine-readable source, and a note section stating how each table was derived. `scripts/source_manifest.py build|check|table` (a copy also sits at `C:/MITRA/tools/notes/manifest.py`) does all three; `check` re-hashes and reports drift, which is the only way to know a note still describes the file.
*Incident:* the audit prompted by "confirm nothing is lost" found the 42% score above; the first mirror build immediately exposed a factual error in a note, which is the argument for the layer.
*Cost:* a full manifest for 481 files and 0.90 GB is 99 KB.

**H10. The byte floor is a floor, not a size target, and the owner can see when it has become one.** `depth_check.py`
refuses a note under 20,000 bytes, so writing to clear it produces 20–22 KB notes — every one of them passing while
none is sized by its subject. The estate's own earlier corpus runs a median of 45,326 bytes across 26 notes with a
range of 36,928 to 162,917; a batch whose median is 21,726 and which puts 14 of 24 notes inside 18–26 KB is not
covering its material, it is clearing a gate. Decide the size from the source before writing and hold it: a folder
of eight documents supports 40–50 KB, a single three-hundred-line HTML file supports 20–25 KB, and a 1,400-word memo
supports 8 KB. Write the size the material gives, then run the gates and report a pass or a fail as it lands. Never
pad, and never compress to fit the floor. The tell is a batch whose byte sizes are tightly clustered: real subjects
are not all the same size.
*Incident:* 24 notes in one session, median 21,726 bytes, 14 inside 18–26 KB, four just under 19,700 and one memo at
8,649; the owner's remark was "I am seeing average file size is sticking to 20kb dont restrict it". The earlier
corpus in the same folder was twice the size.

**H3. `source_register.py add` needs `init` first, and fails without printing a token.** `add <note_id>` exits
with `ERROR: no register for '<note_id>'` and returns no token, so a batch that skips `init` registers nothing,
every `{{P:…}}` placeholder stays a placeholder, and the appendix then reads as unresolved. Initialise once per
note id, add each source, then read the token map from `tokens <note_id>` and join it to the JSON by `id` — the
JSON carries refs and ids and never the token itself.

**H4. A password-protected PDF may be owner-protected only, and that is testable without guessing.** Before
recording a pointer as unreadable, test the empty-password case: the standard handler's user key derives from the
padded empty password plus the dictionary's `/O`, `/P` and `/ID`. If the derivation reproduces `/U` the file opens
for everyone and only printing or copying is restricted; if it does not, a real user password exists and the
content is unknown. Never brute-force and never guess. Report the parameters that were read — handler revision,
key length, permission word — because a forty-bit legacy cipher is a locked drawer rather than protection, and
that is a fact about the file, not about the tooling.

**H5. An image-only PDF cannot be redacted into a shareable copy.** When a document's sheets are pictures with no
text layer, values and layout are the same pixels: there is no field to delete and no way to verify a
paint-based redaction. The only shareable derivative is a rebuild from structured fields. Say that in the note
instead of proposing a redaction that cannot be audited.

**H6. Read Office and PDF formats as bytes when the parsing library is absent.** A note is rarely blocked by a
missing `python-docx` or `python-pptx`: a `.docx` or `.pptx` is a zip, so `zipfile` plus a regex over
`word/document.xml` or `ppt/slides/slideN.xml` returns the text, and the same pass measures structure — count
`<p:sp>` for shapes, `<p:pic>` for pictures, `<a:t>` runs for live text, and read `sldSz` for the slide size —
which is how a claimed "22 shapes, 0 pictures, 15 text frames" contract gets verified rather than restated. Strip
`<w:pPr>…</w:pPr>` before harvesting `<w:t>`, or paragraph properties arrive as prose. For PDFs, `pdftotext
-layout` is enough for a text layer, and a zero-byte result is the finding: the file is pictures. Pass native
forward-slash paths (`C:/…`) to those native binaries; they do not understand `/c/…` from the shell.

**H7. `md_only.py` takes no arguments, so a `--dry-run` flag does nothing and it moves the ledger.** The script
reads `sys.argv` nowhere, so `--dry-run` runs the move for real, and its stray scan took `Final Notes/LEDGER.csv`
— the one non-Markdown file the layout permits — out to `sources/originals/`. The scan and the remaining-check now
exclude `LEDGER.csv` by name. After any ledger regeneration, run `md_only.py` with no arguments and confirm it
reports `moved 0 of 0`; if it reports one file, the exclusion has been lost again. Restoring a file this script
moved needs a corrective row in `sources/MANIFEST.csv`, because the original row stays true about what happened
even after the file comes back.

## I. Coverage claims, personal archives, and absent sections

**I1. A claim that a folder is sparse or silent is a claim about the whole estate, so enumerate the siblings and the bin first.** Coverage arithmetic is only as true as the tree it ranges over. Before writing that a practice stopped, that a year is thin, or that nothing happened between two dates, list the parent's sibling folders and the hidden ones — `.trash`, `deleted`, `archive`, `old`, `.obsidian` neighbours — because deleted and moved material is still part of the record and is exactly where a gap usually lives. Report coverage per location and the combined figure, and name what each location holds. A gap stated from one directory is falsified the moment a reader searches one level up, and that reader is the owner.
*Why:* a vault root read 6.25% date coverage with an 87-day silence; the same vault's deletion folder held forty-seven further dated notes from that year, so the record was complete and filed in the bin. The corrected reading is the one worth having, and it is the honest one.

**I2. For personal material, measure the proportion and let the proportion carry the finding.** A note on a private file describes shape, register mix and share of each part — not content, not quotes, not names. The measured split is the insight anyway: a file titled for one purpose that is 56% something else says more about the author's actual practice than any paragraph of summary could, and it needs nothing sensitive to be reproduced. State plainly what was withheld and why, count the candidate identifiers you searched for and found zero of, and give the reader the arithmetic that proves the exclusion.
*Why:* the note that reads as safe while the source is not is the failure mode; the note that shows the share and says `values withheld` is both safer and more useful.

**I3. A `0 rows, 0 words` THIN reading means the section is absent, not thin.** When the depth check reports a worked example as `worked example too thin: 0 rows, 0 words`, grep the headings before editing prose: there is no heading carrying the gate's keyword, so no amount of writing inside an existing section will move the count. Add the section with its own heading and a real table, then renumber every following section in one pass from the heading order — hand-adjusting the numbers around an insertion duplicates one and leaves a cross-reference pointing at the wrong section.
*Why:* the message reads as a quality complaint about a weak example, and treating it as one costs a rewrite that changes nothing the checker reads.


