# Estate structure: reading the shape before planning moves

The routing tables for trees that are one engagement, client or programme rather than a folder of
loose files. Apply these before inventing a category scheme.

## The three shapes, and what each one wants

| what you see | what it is | destination shape |
|---|---|---|
| `1.0 Design…/` and `2.0 Coverage/` both holding `Deals/`, `Risk Consulting/`, `EB/`… | one taxonomy built twice | one tree keyed on the subject; generation lives in the filename date |
| `Sent Designs/`, `Drafts/`, `_final/` with the same subfolder names | same as above; naming differs, problem identical | same |
| practice folders whose names are also a sub-practice (`DNA/QA`, `DNA/Full Stack QA`) | a merge artefact — two practices in one folder name | split to the subject each file's own title declares |

## Merging parallel generations

1. Build the practice/subject map once, keyed on folder name, and route both generations through it:

```python
PRAC = {"DNA/AI Engineering": "02 Practices/D&A/AI Engineering",
        "D&A AI Engineering": "02 Practices/D&A/AI Engineering",
        "IBT/IBT TMT":        "02 Practices/IBT/TMT",
        "IBT/Fuel and Resources": "02 Practices/IBT/Fuels and Resources"}
```

   The two generations spell the same practice differently (`DNA/AI Engineering` vs
   `D&A AI Engineering`, `IBT/Fuel and Resources` vs `IBT Fuels and Resources`). Normalise to the
   canonical name in the destination, never in the source lookup — the source keys must match disk
   exactly or the whole generation falls through.

2. Match the **longest** key first. A tree with both `EB/` and `EB/Older Versions/` routes the
   nested one wrongly if you test the short prefix first; sort keys by descending depth.

3. Dedupe **across** the two generations before merging, not after. The newer tree usually carries a
   copy of the older one's file under a renamed-but-identical name, which is how the duplicate groups
   appear. Hash first; the group tells you which tree absorbed which.

4. Keep the copy that carries the better name and the older tree's round, and quarantine the other.
   Never merge and leave both: the next session re-discovers the same duplicate groups.

## Routing by role, not only by subject

An engagement splits along a second axis worth honouring:

- **inputs** — transcripts, discovery notes, survey exports, diagnostic summaries;
- **cross-cutting construct** — the decks and methodology that apply to every practice, including
  generic vendor capability pages that are reference material rather than client design;
- **per-subject design** — the one folder per practice/project, chronological inside;
- **commercials and delivery** — costing models, sizing, lab configuration, staffing, schedules,
  execution packs;
- **archive** — duplicates and superseded, never deletion.

Name them so sorting reads in working order (`00 Inputs`, `01 Construct & Methodology`,
`02 Practices`, `03 Commercials & Delivery`, `_Archive`). A trailing `_` keeps the archive at the
bottom; a leading `00` keeps inputs at the top.

## Personal data does not travel with design

A raw survey export (learner names, emails, designations) is an input, not a design artefact. Route
it to the inputs tree, say so in the delivery note, and flag it as not-for-circulation in the index.
It is also the one file class you must not open for keyword matching.

## The index file

One generated `00_INDEX.md` at the destination root, built from the finished tree, not from the
plan:

- one line per populated folder with its file count and the current file in it;
- the convention the filenames follow, so the next reader knows the date prefix is the version order;
- what `_Archive/Duplicates` and `_Archive/Superseded` mean.

Skip any folder with no files — an empty heading per parent directory is noise and makes the index
look unfinished.

Deriving "the current file" is where the index silently lies. Two prefix forms coexist
(`260813 - Name.xlsx` and `2026-10-26-Name.html`), and a regex that only accepts `20\d\d[-_.]?\d\d`
fails on the bare six-digit form and then falls back to the alphabetically last name, which is
rarely the newest:

```python
m = (re.search(r"(20\d\d)[-_.]?(\d\d)[-_.]?(\d\d)", f)
     or re.search(r"\b([2-3]\d)(\d\d)(\d\d)\b", f))
```

Guard the month and day ranges (`1 <= mm <= 12`) so a typo like `220526` does not sort as 2022 and
silently become "oldest". With no date anywhere, fall back to the highest explicit version token
(`v6`, `CM8`, `V2.1`) and only then to the largest file.

## Scale: read the contents before you route

At a few dozen files you can open each. At a few hundred you cannot, and routing by folder name is
then guesswork on top of the mess you were asked to fix. Build one inventory JSON first — path,
size, sha256, and a content summary per file — and then print it as a digest, one block per source
folder, before writing a single mapping row. The summary that earns its keep is three or four
significant strings per file: for a spreadsheet the first two sheets' names, their dimensions and
header row; for a deck its slide count and the first slide's title lines; for a PDF the first lines
of page one; for HTML the `<title>` and `<h1>`; for a transcript its own header line, which carries
the real meeting date.

That digest is what makes the four misfile classes in SKILL.md visible, and it is also what reveals
that two files with different names are the same document — a hash check will not tell you that a
`…TOC_V4.html` is internally titled V5.
