# Reading a folder of mixed artefacts for a note

A note on a source folder starts with a census, not with opening files. This is the extraction
sequence that survives workbooks, decks, scanned documents, notebooks and video on this Windows
box, and the checks that stop a note from quoting numbers nobody can reproduce.

## 1. Census before content

```bash
find "<folder>" -type f | wc -l; find "<folder>" -mindepth 1 -type d | wc -l
du -sh "<folder>"
find "<folder>" -type f | sed 's/.*\.//' | tr 'A-Z' 'a-z' | sort | uniq -c | sort -rn | head -12
find "<folder>" -type f -printf '%10s  %P\n' | sort -k2
```

Four numbers decide how the note is written: file count, directory count, total bytes, and the
extension histogram. A folder that is 95% `xlsx` is an instruments folder; one that is 85% `pdf`
by bytes with few files is collateral. The per-file listing gives the size classes, and the size
class usually predicts where the substance is — the three smallest files in a folder are often the
only ones that carry a schema.

State the coverage you achieved in the note: every file enumerated, every workbook opened at sheet
level, N documents read in full. "Sampled" is acceptable; claiming completeness is not.

## 2. Pick the interpreter by what it can import

```bash
C:/MITRA/venv314/Scripts/python.exe -c "import openpyxl"         # the default child interpreter
<managed-gateway-venv>/Scripts/python.exe -c "import openpyxl; print(openpyxl.__version__)"
```

The recorded child interpreter has numpy, openpyxl, xlsxwriter, python-pptx and python-docx absent
in some builds; the managed gateway environment carries openpyxl. Probe with the import itself
rather than assuming, and when no reader is available fall back to the standard library: every
Office file is a zip of XML, so `zipfile` plus a regex always works.

## 3. Workbooks

```python
wb = openpyxl.load_workbook(path, data_only=True)          # values, not formulas
for ws in wb.worksheets:
    print(ws.title, ws.max_row, ws.max_column)             # dimensions first
```

- **Do not pass `read_only=True`** on a file with irregular rows: it raises
  `TypeError: '<' not supported between instances of 'int' and 'NoneType'` while sorting cells.
  Loading normally and reading a bounded window is safer than a faster reader that dies.
- Read the header row plus a handful of rows per sheet, never a whole sheet. A 1,000-row tracker
  contributes its column names and its row count, not its rows.
- Record per workbook: sheet count, per-sheet dimensions, the header row, and any field that is
  present but empty. An empty column is a finding (a value field nobody fills), and an unused
  column is a finding (insight tags declared and never used).
- A sheet named `Summary` is not necessarily a summary. Read it: it may be a cross-client index, a
  link table or a legend. Naming is a claim the file makes about itself, not a fact.

## 4. Word documents and decks

```python
# docx
x = zipfile.ZipFile(p).read("word/document.xml").decode("utf-8", "replace")
x = re.sub(r"<w:pPr>.*?</w:pPr>", "", x, flags=re.S)   # properties first, or you harvest junk
paras = ["".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", m, re.S))
         for m in re.findall(r"<w:p[ >].*?</w:p>", x, re.S)]

# pptx
z = zipfile.ZipFile(p)
slides = sorted(n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n))
media = [n for n in z.namelist() if n.startswith("ppt/media/")]
media_bytes = sum(z.getinfo(m).file_size for m in media)
```

Strip `<w:pPr>` before harvesting `<w:t>`; without that step every paragraph carries formatting
tokens and the character count is meaningless. For decks, report slides, media part count and
media bytes as a share of the file: a deck that is 99% media is a photograph album with slide text
attached, and that ratio is the most useful sentence in the note.

## 5. Portable documents

```bash
pdftotext -layout "<file>" "C:/Users/<user>/.../out.txt"   # native path, not /c/...
pdftotext -layout "<file>" -                              # stdout
```

- **The output path must be native.** An MSYS path (`/c/Users/...`) passed to `pdftotext.exe`
  fails with `Couldn't open text file`; use `C:/Users/...`.
- **Decode stdout as latin-1.** `text=True` raises `UnicodeDecodeError` on common cp1252 bytes
  (0xb7 and friends). Capture bytes and `decode("latin-1", "replace")`.
- **Page count: prove it two ways.** Count the `/Type /Page` objects in the bytes and read the page
tree's `/Count`; the two must agree before the number leaves the desk. A form-feed count plus one is
a third estimate, sound only when extraction actually reached the last page — never let `+1` be the
only method. A set where every document reads exactly one page high is one wrong rule applied N
times, not N mistakes, so treat unanimity as evidence about the method. Page count against byte count
then gives bytes per page, the quickest measure of production discipline in a document set (a
brochure at 1.6 MB per page cannot travel; a brief at 12 KB per page can).
- **A scan returns almost no text.** If extraction yields a few hundred characters across many
  pages, the file has no text layer: say so, extract the images instead, and read them as pictures
  rather than pretending the text layer exists.

## 6. An encrypted document, without guessing a password

Read the encryption dictionary and name the scheme:

```
/Filter /Standard  /V 1  /R 2   -> 40-bit RC4, the oldest handler revision
/P -4                           -> every permission bit cleared
```

Whether a real password is needed is a computation, not a guess: for revision 2, derive the user
key from the padded empty password plus `/O`, `/P` and the first `/ID` string, run RC4 over the
32-byte padding, and compare with `/U`. A match means owner-password-only (any reader opens it);
no match means a user password exists. Report the second case as unreadable, state the handler
revision and key length, and never attempt a brute force or a guessed password — a 40-bit key is
weak, and saying so is the finding.

## 7. Video, notebooks and images

```bash
ffprobe -v quiet -print_format json -show_format -show_streams "<file>"
ffmpeg -v error -ss 90 -i "<file>" -frames:v 1 -q:v 3 "<out.jpg"
```

Probe duration, resolution, frame rate and whether an audio stream exists; then sample frames at
chosen timestamps and read them. A demonstration is often the only evidence a vendor pack carries,
so state which timestamps were sampled and that the footage was not watched end to end.

Notebooks are JSON: count cells, read markdown cells, and never execute a submission you are only
cataloguing. A dataset over a few hundred megabytes is described by name, size and purpose, and not
opened.

## 8. Second and third passes: what one pass cannot see

A first pass answers what is in the file. Three later passes answer what the file can support being
claimed about it, and each costs one script run.

**Workbook pass two, formulas.** Reload without `data_only` and read the formulas as text. The
extent of a prepared formula block is the author's intent; the populated rows are the author's
practice, and the distance between them is a finding. A block running `=B3-C3` down to row 46 over
two rows of data says a 44-row journal was built and used twice. A totals row touching the last
formula row is an overwrite hazard worth naming.

**Workbook pass three, formats and the used range.** Read `cell.number_format`,
`ws.column_dimensions`, `ws.freeze_panes`, `ws.merged_cells`, and the gap between `ws.dimensions`
(declared) and the last row holding any value (used). Report the fill rate: a declared 999-row body
with 45 populated rows is 4.5%, and that ratio is often the note's verdict. Mixed conventions inside
one sheet — inputs unformatted, derived columns at two decimals, a blank first row, a column width
with no column — mark it hand-built rather than exported, which is provenance evidence a broker
export cannot supply.

**Deck pass two, text signatures.** Normalise every slide's text to lower case and its first 120
characters, then intersect the two sets when a folder holds sibling decks. Identical signatures
count duplication objectively: 22 of 104 slides being word-for-word identical proves two files cover
one event, and the differing slides are the seam between them.

**Portable documents with no text layer.** When extraction returns single-digit characters, read the
bytes: `/Producer`, the `/Subtype /Image` count and the `/Type /Page` count give producer, image
streams and pages in one pass. Half a megabyte per page across two pages is a printed screenshot
rather than a document; say so and mark every commercial question as unknown instead of inferring
terms from file names.

**Embedded media.** Extract each media part and probe duration, resolution, frame rate and bitrate.
Total duration against total bytes converts a payload into a rate — 159,840,711 bytes over 587
seconds is 2.18 Mbit/s — and that one sentence explains why a file cannot travel. Inconsistent
bitrates across parts say the clips were encoded separately, not as a set.

A note that reports the wrapper without these three passes is reporting the wrapper only, and every
measurement above is a claim a reader can re-run.

## 9. Before the note is written: three checks

1. **Every number comes from one run.** Sheets, rows, words, bytes and pages are counted once and
   quoted from that output. A remembered figure is the thing a reader re-runs and disproves.
2. **Every artefact class has a stated coverage.** "All thirteen workbooks opened at sheet level;
   the first rows of every sheet read; deeper reading confined to four" is a claim a reader can
   check.
3. **Personal data never enters the note.** Classify identifier and participant classes by count
   and structure; then prove the exclusion by grepping the finished note for the candidate names
   harvested from the source (`grep -l "\b<name>\b" *.md`) and report how many were checked. An
   assertion of exclusion is weaker than a count of names searched and none found.

## 10. When the file cannot be read at the path you were given

A synced folder can list a file — name, size and modification time all present — and still refuse to
open it. `OSError: [Errno 22] Invalid argument` from `Path.read_bytes()` and `Permission denied` from
`cp`, on every file in the folder at once, is the signature of a cloud placeholder whose client is
not running: the directory entry is real and the content lives elsewhere.

Do not report the material as unreadable and stop. Resolve it in three steps.

1. **Look for a same-named copy elsewhere in the same tree.** The working path and the archive path
   of one folder usually hold the same files; `find <root> -maxdepth 7 -name "<file>"` finds the
   readable one, and a curated shelf often holds a third.
2. **Prove identity by exact byte size, file for file, before reading.** A directory listing gives
   the placeholder's size, so compare every file's size at both paths; eight files matching on the
   byte at both locations is evidence the two trees hold the same objects, and one mismatch is a
   reason to stop and say so.
3. **Hash the copy you actually read, and say which path in provenance.** The manifest records the
   readable path and the SHA-256 of the bytes the note was built from; the note states that the
   working-path copies were placeholders and how identity was established.

A blocked open is a reason to find the same bytes elsewhere, never a reason to write the note from
the folder listing. The listing tells you what exists; only a read tells you what it says.

## 11. The file's own total is a claim, and it is wrong more often than the rows

Any total a workbook prints — a revenue pipeline, a duration sum, a count — must be re-derived from
the rows before it is quoted. Two failures account for almost all of them, and both are invisible to
a reader who trusts the figure at the bottom.

- **A range that starts below its first row.** The sum covers rows 3 to 14 while a row sits at 2, so
  the printed total is short by exactly that row's value. Re-sum the column, subtract the printed
  total, and look for a row whose value equals the gap: an exact match confirms the mechanism rather
  than merely suggesting an error.
- **A range that swallows a subtotal.** The sum includes an intermediate total or a repeated
  section header, and the figure is too high by that amount.

Procedure, four minutes per file: sum every row carrying a value and count those rows; compare with
the printed total; compute the gap; locate the gap as a row value; then re-sum from the first
plausibly excluded row to confirm the range. Report the row count beside the money, because a total
over 13 rows and a total over 12 are different claims.

Where a value column carries **no** total and several rows are blank, say the book cannot be summed
in principle rather than summing the priced subset and calling it the pipeline: 8 priced rows out of
15 is a floor, not a total, and the sentence that says so is worth more than the number.

## 12. A dated-notes folder holds registers, not entries

A folder of daily notes, a journal, a log or a diary is read differently from a folder of documents:
the object is the habit and what it carried, not any one file. Four measurements establish that, one
script run each over the whole set.

**Register mix by period, not by file.** For each month, compute bytes, word count and two or three
indicators that discriminate *registers* rather than topics: task lines (`^\s*-\s*\[[ xX]\]`),
characters in a non-Latin script when the corpus mixes scripts, link count, heading count. A folder
whose task lines fall from 64 in one month to 0 in the next while script characters rise from 0 to
572 is not one habit decaying — it is two habits sharing a container, and the crossover month is
where the files that mix both live. Put that table in the note; the handover is the verdict.

**Copy-forward duplication.** Normalise every task line — strip the checkbox, strip a completion
stamp (`✅ <date>`), strip an appended wiki link — then group identical texts. Repeats across files
mean the list was maintained by duplication rather than by reference: one item can be open in three
files and complete in a fourth, so the only reliable signal is the latest tick and a reader asking
"was this done" has to read every copy. Report distinct texts, how many repeat, and the maximum copy
count.

**Extract-versus-entry duplication.** When an undated scratch file sits beside the dated ones,
measure containment rather than similarity: take each dated file's lines above a length floor (25
characters is a workable cut, since short lines collide by accident) and compute the share that also
appear verbatim in the scratch file. A dated note at 100% containment is not an entry written that
day; it is a section lifted out of the pool and saved under a date. That single number changes what
the folder can be used for, and it is why a duplicated folder cannot be read as a diary.

**Convention breaks.** Two structural checks finish the read. Filenames the naming scheme cannot
address — an undated pool, a month aggregate carrying several dates in its body, a month file whose
date headers repeat. And content dated outside its filename: a completion stamped months later
inside a file named for an earlier period proves the folder was still being edited, which no file
time can show because a sync copy stamps every file with one date.

Then say what the folder is: the registers it holds, the period each dominates, the duplication mode
it uses, and what a later reader can and cannot reconstruct from it.

## 13. A deleted set is a surface, not an absence

A corpus can look thin, or a habit can look finished, because the rest of it was deleted. Before any
coverage figure is quoted, enumerate every surface the material could be sitting on: the folder you
were given, its subfolders, the note tool's own trash (`.trash`, `.Trash`, `.local/share/Trash`), and
the operating system's recycle bin. One folder is not the record, and a coverage figure computed from
one folder is a figure about that folder.

```bash
# the note tool's trash, inside the vault
find "<vault>/.trash" -type f | wc -l; du -sb "<vault>/.trash"
find "<vault>/.trash" -type f | sed 's/.*\.//' | sort | uniq -c | sort -rn
# the OS recycle bin: one $R* directory per deletion
find /e/\$RECYCLE.BIN -maxdepth 2 -type d -name '\$R*' -exec du -sb {} \;
find /e/\$RECYCLE.BIN -type f -name '*.<ext>' -printf '%s  %p\n'
```

Four rules follow, and each one is a claim the note can carry.

**Hash across surfaces before counting anything twice.** Two copies of one file, byte-identical, mean
one deletion recorded in two places — a folder removed while the note tool was open. Two files with
the same name and different hashes mean two versions, which is a different finding. Compare SHA-256
across the surfaces and report which case you have; counting both as separate records inflates the
corpus, and deleting one because the other exists throws away the only copy of a variant.

**Measure before anything is emptied.** A deletion folder is inside the vault, so it syncs: material
the owner believed was removed is still being uploaded, backed up and indexed on every device. The
recycle bin holds the same risk against a size limit. Manifest the folder, mirror the text, and put
the keep/discard call to the owner class by class; never empty, restore or move a bin on your own
judgement, however obviously junk the contents look.

**Classify by weight before reading by name.** A trash folder is rarely uniform: one dated record and
two media files can carry the whole byte count while forty small text files carry the substance. Sort
by size, then group by class — dated notes, book or highlight exports, liturgy and procedure texts,
media, empty artefacts — and state each class's files and bytes as a share of the folder. That table
is what turns "a trash folder" into "2.9% working record and 97% a library", which is the sentence
the owner acts on.

**Handle media and credentials first, and mirror neither.** A recording or a photograph cannot be
re-derived from text, so it is the first thing to lose and the last thing to reconstruct: identify
and size it, say plainly that its content was not opened, and recover it first. A credential or key
file in the dump is read for structure only and never mirrored, since a mirror would deposit a second
plaintext copy in a synced folder.

**A deleted set refutes a filed note, so correct the note.** When a later read finds that material
the library already describes as intact is now in a bin, or that a coverage figure was low only
because the remainder was deleted, patch the note that carries the earlier claim and say in the reply
what changed. Two readings of one source in the library is the failure this rule exists to prevent,
and a recovered set that is worth keeping earns its own note rather than a paragraph inside the old
one.

## 14. Two row numbers per workbook, and the one that may be quoted

`ws.max_row` reports the workbook's **declared extent** — the dimension it claims, padded with
formatted empty rows by every curriculum, tracker and costing template. Counting the rows that
carry content gives a different number, and the gap between them is the most common source of an
unreproducible figure in a note: curriculum templates run 4 to 40 times larger than their content.

```python
def measure(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    content = extent = 0
    for ws in wb.worksheets:
        n = 0
        for row in ws.iter_rows(values_only=True):
            if any(c is not None and str(c).strip() != "" for c in row):
                n += 1
        content += n
        extent += ws.max_row or 0
    return len(wb.worksheets), content, extent
```

Four rules follow.

**Quote content rows by default; quote the extent only when the template's size is the point.**
"A 1,018-row curriculum template holding 26 filled rows" is a finding. "A 1,018-row curriculum" is a
claim the next reader disproves in one cell click.

**State the rule in the same sentence as the number.** The ratio $E/C$ is the diagnostic: near 1.2 is
a filled workbook, near 4 is a template in use, 30 and above is a template nobody finished. A folder
of mixed workbooks lands near 4, so a set of figures taken from `max_row` overstates the collection
by roughly that factor — which is large enough to change what the note appears to describe.

**Re-measure both numbers on every surviving copy before blaming version drift.** Identical sheet
counts, page counts and content rows with different byte sizes are save-version noise: one writer
stored its shared strings differently. Only a changed count is drift, and three variants of one
tracker differing by 20 rows is what genuine drift looks like.

**Measure the copy that survives.** A synced path can empty between the read and the write — the
folder re-organised, a duplicate removed, the client evicted a placeholder. Re-check that the path
still exists before writing, hash the files you measured, and when it is gone measure the same-named
copy elsewhere in the tree and say in the note which copy the figures describe. A note describing a
folder that no longer exists is wrong about itself on the day it is filed.

