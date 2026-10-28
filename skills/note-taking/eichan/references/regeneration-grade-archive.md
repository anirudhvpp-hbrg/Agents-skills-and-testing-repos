# Regeneration-Grade Archives

A note explains an artefact. It does not let anyone rebuild it. Prose, tables and sealed references are the
interpretation layer; they are not the archive. This file covers the two layers that sit under the note — a
hashed manifest and a text mirror — the audit that measures whether they exist, and the drill that proves they
work.

Use it when the owner asks whether the notes are lossless, when a source tree is about to be moved or deleted,
when a note is written from material that lives outside every synced tree, or when a batch of notes is reviewed
for durability rather than for readability.

## 1. The measured baseline to audit against

A corpus of 50 notes and 232 registered sources measured as follows.

| Dimension | Question | Baseline |
|---|---|---|
| Locatability | can a reader get from the note to the file? | 47% of sources recorded something path-like; 53% were neutral handles only |
| Integrity | can anyone prove the file is the one described? | 15% carried a SHA-256 |
| Per-file inventory | is every source listed with name and bytes? | 6% of notes carried a manifest; class-level coverage maps are not a manifest |
| Verbatim retention | is raw structure kept? | every note had one fenced block; median 1 |
| Re-derivation | can each number be recomputed? | 46% of notes stated their reading methods |

Composite roughly 42%. Report the five dimensions separately rather than averaging them away: the weakest one
is the one to fix, and it is almost always integrity.

Coverage is not coupled to source size in that baseline: note-to-source ratios ran from 0.004% (453 MB of
sources into 19 KB) to 165% (a 15.9 KB workbook into 26 KB). A spread of four orders of magnitude means note
length is a writing decision and not a coverage rule, which is the defect the manifest exists to expose.

## 2. The three layers

| Layer | Holds | Where | Failure if absent |
|---|---|---|---|
| Note | interpretation, tables, claims, unknowns | `Final Notes/<shelf>/<date>-<Subject>.md` | nothing to read |
| Manifest | path, bytes, SHA-256, extension, mirror flag, one row per file | `Support Folders/sources/<note_id>/MANIFEST.csv` | no proof the note describes the file you hold |
| Mirror | extracted text of every machine-readable source | `Support Folders/sources/<note_id>/mirror/` | a moved or deleted tree cannot be re-read |

A manifest without hashes is a list. A mirror without a manifest cannot be matched back to its originals. The
note without either is a description of something nobody can reopen.

## 3. Procedure

1. **Build the manifest before or immediately after the note is gated**, while the source tree is still where the
   note found it. Enumerating a folder later means enumerating whatever survived.
   `python scripts/source_manifest.py build <note-id> "<source-root>"`
2. **Read the summary it prints.** Files, bytes, type histogram, mirrored count, mirror bytes. A low mirror count
   on a text-bearing folder means an extractor is missing, not that the files are unreadable.
3. **Paste the manifest table into the note** (`... table <note-id>`) under the coverage map, or keep it in the
   support folder and cite it in one line. Either way the note says how many files and how many bytes it covers.
4. **Verify before reporting done:** `... check <note-id>` re-hashes every row and exits non-zero on any missing or
   changed file. Run it after any move, and after any restore from backup.
5. **State the mirror coverage in the note** — files mirrored, bytes mirrored, and which classes did not mirror and
   why (a scanned PDF with no text layer, a binary, a media file that was probed rather than read).

## 4. The four gates

| Gate | Pass criterion | What it converts |
|---|---|---|
| F1 Manifest | one row per source file: path, bytes, SHA-256, class, mirror flag | integrity from 15% to 100% |
| F2 Mirror | extracted text per machine-readable source, with byte counts in the note | a rebuild that survives a move |
| F3 Recipe | every numeric table states how it was derived | 46% to 100% reproducibility |
| F4 Drill | one note per batch rebuilt from manifest and mirror alone; hashes match and its numbers reproduce | the only test that separates comprehensive from regeneration-grade |

F4 is the gate that matters. It is cheap to run on a note whose sources total a few megabytes and it is the only
one that catches a mirror which extracted the wrong thing.

## 5. What the mirror costs

Measured on a 4.87 MB, 11-file programme folder: 9 files mirrored, 165 KB of text, about 3% of source bytes; the
two files that did not mirror were image-only PDFs. A 12-folder batch of 481 files and 0.90 GB produces a full
manifest of about 99 KB at 210 bytes a row. The archive layer is never the expensive part — writing the note is.

## 6. Format reality for mirrors

| Format | Extractor | Trap |
|---|---|---|
| `.md` `.txt` `.csv` `.json` `.html` | read as bytes, decode with `errors="replace"` | a non-UTF-8 export silently empties |
| `.docx` | zip `word/document.xml`, harvest `<w:t>` | strip `<w:pPr>` first or the harvest is polluted with style text |
| `.xlsx` | zip `xl/worksheets/sheetN.xml`, resolve `t="s"` through `xl/sharedStrings.xml` | sharedStrings alone gives headings and no cells |
| `.pptx` | zip `ppt/slides/slideN.xml`, harvest `<a:t>` | text-only mirror loses the media share, so record bytes and durations separately |
| `.pdf` | `pdftotext -layout` | a 2-character result is the finding: the file is pictures, and it belongs in the un-mirrored row with a reason |
| media | `ffprobe` for duration, codec, resolution, bitrate | probe is not content; say what was measured and what was not watched |

## 7. The trap that pays for the layer

The first mirror pass refuted a claim in the note it was built for: a wide evaluation workbook whose first nine
columns held the scores also carried a five-category competency rubric in the columns beyond them, weighted to 80,
which the note had stated did not exist. The mirror text made the category band visible in one glance.

Two rules follow. A mirror pass is a reading pass, so re-check the note's negative claims — "no such table exists",
"the file says nothing about X" — against the mirror before the note ships. And a note corrected this way is
corrected in place, with the earlier reading named as an error, never left standing beside a second note.

## 8. When there is no source tree to hash

Some notes are built from a conversation, a recall, or an inference with no artefact behind it. They carry no
manifest and must say so: `sources: none, composed from session recall` in the provenance line, and the register
holds no entries. A note that quietly omits its manifest reads exactly like one whose manifest was never built.
