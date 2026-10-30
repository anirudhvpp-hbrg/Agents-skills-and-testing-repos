# Document dates and version order

How to date a document and order its versions when the filesystem cannot tell you.

## Why the filesystem lies

Any folder that arrived as a zip, a browser download bundle, a sync restore or a re-extract
(`PwC-20261029T061524Z-1-001/...`) carries the **extraction** timestamp on every file. `mtime`,
`ctime`, `find -printf %T` and `ls -l` then report one identical day for the whole tree, so:

- the newest file cannot be identified by `ls -t`;
- a plan that sorts by mtime produces an arbitrary order and looks plausible;
- the date you put in a rename is wrong, and it is wrong in every file at once.

The document's own metadata survives the extraction. Read it.

## Reading the real date

### OOXML — `.docx`, `.xlsx`, `.pptx` (stdlib only)

```python
import zipfile, re

def doc_dates(path):
    """(created, modified) ISO strings from docProps/core.xml, or (None, None)."""
    try:
        x = zipfile.ZipFile(path).read("docProps/core.xml").decode("utf8", "ignore")
    except (KeyError, zipfile.BadZipFile):
        return None, None
    def g(tag):
        m = re.search(rf"<dcterms:{tag}[^>]*>([^<]+)", x)
        return m.group(1) if m else None
    return g("created"), g("modified")
```

`cp:lastModifiedBy` in the same file names who saved it last — useful when two files of the
same size differ and you need to know whether the difference is a real edit or a re-save.

Fallback when `core.xml` is absent (older or stripped Office files): the zip entry dates.
`[i.date_time for i in zipfile.ZipFile(path).infolist()]` — take the max; it is the archive's
write time, good to the day, and better than the extraction stamp.

Use full `T..:..:..` precision, not just the date: two files of one deck saved 05:34 and 10:18
on the same day are different drafts, and the date alone cannot order them.

### PDF

No parser needed — the info dictionary is in the raw bytes:

```python
import re
dates = re.findall(rb"/(?:CreationDate|ModDate)\s*\(D:([0-9]{8,14})", open(path, "rb").read())
```

`D:YYYYMMDDHHmmSS` is usually UTC. A scanned PDF may carry no dates at all — then it is undated;
say so rather than falling back to the file stamp.

### Everything else

Images, plain text and legacy formats carry no reliable internal date. Take the date from the
filename prefix if it has one, else the nearest dated ancestor folder, else leave it undated and
report it as undated. Do not date it from `mtime`.

## Duplicate or version

Hash first, then decide. Never by name.

| evidence | verdict | action |
|---|---|---|
| identical sha256 | duplicate | quarantine one copy into `_Duplicates/`, keep the other in place |
| different sha256, same stem | version pair | keep both under the SAME stem, ordered by document-modified |
| different sha256, sizes within a few KB | version pair, likely re-save | same as above; read `lastModifiedBy` before calling either current |
| metadata equal or missing | order not established | keep both side by side, dated by the best evidence you have, and say the order is a guess |

### `- Copy`, `- Copy (2)` and trailing ` 1` are not evidence of an older copy

The suffix records when someone duplicated the file, not when the content changed. The copy is
made **from** a file, so it is at least as recent as its base — and it is routinely the one that
kept being edited. In one folder `Construct Approach 1.pptx` (04-28) superseded
`Construct Approach.pptx` (03-13), and `D&A Track Sample Approach - Copy.pptx` (05-08) superseded
its base (03-14). Treating the base name as canonical would have archived the current deck.

### The filename is a claim; the document is the evidence

When a name and its content disagree about the version, the content wins. A file called
`260904_…_TOC_V4.html` whose own `<title>` reads `(V5)` *is* V5 and is misnamed; two files then
claim V5 in one folder and whichever the reader opens first decides the answer. Read the internal
title (`<title>`/`<h1>` for HTML, the first slide for a deck, the heading for a docx) for every file
in a version chain, then either rename the file to its content's version or archive it as misfiled.

A document that states its own version is also the one case where `v1`/`v2` belongs in a filename:
it is the document's fact, not the organiser's guess.

## Picking which file is *the* current one

When every file in a subject folder is a version of one deliverable, one of them has to be promoted:
loose in the subject folder, everything else in `01 Design/`.

Candidate key, in this order — **not date first**:

1. Drop anything marked superseded (`(superseded`, `(earlier`, `(copy`, `(email copy`).
2. Prefer the client-facing output over the working input: a `TOC`, `Blueprint` or `Approach`
   export beats a `Tracks & Details` or `Program Design` workbook of the same family. The workbook
   is what the deck was built from; the deck is what went to the client.
3. Then the highest version number in the series (`V9` over `v8`, `CM8` over `CM7`, `TOC_v6` over
   `Blueprint_V5.1`).
4. Then the document's own modified time.
5. Filename date prefix last, because the files that carry one are typically the early working
   spreadsheets while the later exports are undated.

Ranking by filename date alone promotes a 13 May tracks workbook over a June blueprint and a May
spreadsheet over the CM8 deck that replaced it; six of twenty-eight subjects came out wrong that
way in one pass and had to be reverted. State in the index that the choice is a judgement from the
version series and document type, not a date sort, so the reader can overrule one file instead of
distrusting the folder.

### Parsing a date out of a filename

`\b` does not fire between a digit and `_`, so `\b(\d{6})\b` and `\b([2-3]\d)(\d\d)(\d\d)\b` miss
`260618_upGrad_…` — the underscore is a word character, there is no boundary. Use lookarounds:

```python
def datestr(name):
    m = re.search(r"(?<!\d)(20\d{2})[-_.]?(0[1-9]|1[0-2])[-_.]?(0[1-9]|[12]\d|3[01])(?!\d)", name)
    if m: return "".join(m.groups())                      # 2026-10-26, 2026_10_26, 20261026
    m = re.search(r"(?<!\d)(2[3-9])(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])(?!\d)", name)
    return "20" + "".join(m.groups()) if m else ""        # 260813_
```

Validate month and day ranges before accepting a match; a part number, a cohort size or a phone
extension otherwise reads as a date. When a `YYMMDD` prefix resolves to a year far from the
estate's own dates (`220526_` on a 2026 estate), treat it as a typo in the prefix, not a 2022 file.

## Naming the result

- **When the owner asks to unify the solutions, apply one convention to every deliverable.** The
  estate accumulates several prefixes for one house style (`upGrad_`, `uGE_`, `uGe_PwC_`, `PwC_`,
  bare titles, spaces and em dashes). Unifying them is its own pass, not a violation of "don't
  rewrite every name": the owner asked for it in those words, and a tree where half the files say
  `uGe_PWC_…` and half say `PwC-DnA-…` never reads as one estate. Shape:

  ```
  [YYMMDD_]<Author>-<Subject>_<Descriptor>[_vN].<ext>
  260813_PwC-Deals_Program-Design_v8.xlsx
  260314_PwC_AI-Academy-Construct-Approach.pptx      (no subject token: cross-cutting section)
  PwC-DnA-AI-Engineering_Blueprint_v5.1.html        (no date: the author supplied none)
  ```

  Date prefix only when the file carries one — in the prefix or in a trailing `(YYYY-MM-DD)`, which
  you lift into the prefix. Subject token from the folder that owns the file. Descriptor from the
  remaining words with separators normalised to single hyphens, **keeping the meaningful ones**
  (`Designation-x-Competency`, `Hospital-Dealtool-Template`, `TOC-External`, `Ladder-TOC`). Reducing
  every descriptor to a generic type token destroys the only thing the name was telling a reader.
  Version lowercased `_vN`, `.1` sub-versions preserved. Copy markers from an earlier pass
  (`(duplicate download)`, `(sent copy)`) survive as a trailing parenthetical.

  Mechanics, in this order — each of these cost a wasted pass:
  1. Split separators first (`_`, `-`, `·`, `&` → space), **then** drop noise words. `\bupgrad\b`
     never matches `upGrad_PwC_…` because `_` is a word character; run the noise filter on the
     split string, never on the raw filename.
  2. Protect acronyms before camel-splitting. `(?<=[a-z0-9])(?=[A-Z])` turns `iBT` into `i-BT`,
     `iGT` into `i-GT`, `OneCloud` into `One-Cloud`, `DnA` into `Dn-A`. Substitute an all-caps
     placeholder before the split and restore it after (`DnA`→`DNA`→`DnA`).
  3. Run the renamer with `--dry` and read twenty lines before the first rename. A rule that mangles
     tokens mangles all 150 files at once and every count still closes.
  4. De-dupe destinations with ` (2)`, ` (3)` **after** the rewrite: flattening several prefixes
     collapses names that were distinct on disk.

- Rename the files whose names are actively misleading even outside a unification pass: the ones
  that clash on the same stem, and the ones whose suffix (`Copy`, `1`, `(2)`) claims a relationship
  that is false.
- Outside the unified scheme, disambiguate with a **date suffix in parentheses**:
  `Name (2026-05-08).pptx`. Dates sort, read as dates, and need no explanation. Skip `v1`/`v2`
  unless the document itself carries a version number.
- **Superseded versions stay inside the subject folder that owns them.** The owner's rule: keep
  them in their respective subject folders, not in a global `_Old Versions/` or `_Archive/Superseded/`.
  A global archive splits one document's history across the tree and reads as a second, competing
  scheme; the version chain should read in place. Mark the version in the filename —
  `(superseded by V5)`, `(earlier variant)`, `(duplicate export)` — and leave it beside its successor.
  Only a byte-identical copy goes to `_Duplicates/`.
- An exact duplicate keeps its **original** name in `_Duplicates/` — renaming it destroys the only
  evidence of what it was a copy of.
