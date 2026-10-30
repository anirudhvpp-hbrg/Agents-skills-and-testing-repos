# The index, as a PDF the owner can forward

A reorganized estate needs a reader's map, and the owner wants it as a **PDF carrying the upGrad
Enterprise logo** — not a chat summary, and not a `.md`. Produce two files from one generator:
`00_INDEX.html` (source and screen copy) and `00_INDEX.pdf` (the deliverable). A markdown index is
not wanted: it reads to a client as an unfinished draft, and the HTML already carries everything it
would. If an earlier pass wrote `00_INDEX.md`, delete it once the PDF exists.

## Build it as HTML first

The PDF is a print of a styled page, so write the page. What makes it readable printed:

```css
@page { size: A4; margin: 16mm 14mm;
  @bottom-center { content: "<Estate> — " counter(page) " / " counter(pages);
                   font: 8pt 'Segoe UI'; color:#8a8a8a; } }
h2 { page-break-after: avoid; border-bottom: 2px solid #E6007E; }
.practice { page-break-inside: avoid; }
```

`counter(page)`/`counter(pages)` in a margin box gives real footer pagination. `page-break-after:
avoid` on headings stops a section title landing as the last line of a page.

## The logo

Embed the asset as a data URI so the file has no path dependency:

```
C:\Users\aniru\Desktop\Custom_Skills\html-deck-generator\assets\logo-upgrad-enterprise.datauri.txt
```

It is a ~31 KB `data:image/png;base64,…` string; read it and drop it straight into
`<img src="…" style="height:15mm">` on the cover. Do not try to extract a logo from a PDF page —
`pdfimages` and `pdftoppm` are not installed, only `pdftotext`.

## Render

```bash
python C:/MITRA/tools/senses/senses.py render 00_INDEX.html \
       --out 00_INDEX.pdf --kind pdf --page a4
```

It prints the absolute output path and byte count, and `"timed_out": false`. Copy the finished PDF
to `Downloads\Mitra Artifacts\<date>_<estate>-Index.pdf` as well — generated artifacts belong there.

## Verify the PDF, not the HTML

- Page count and content: `pdftotext 00_INDEX.pdf - | tr -cd '\f' | wc -c`, then
  `pdftotext -f 1 -l 1 -layout 00_INDEX.pdf -` to read the cover.
- **Never judge the layout from a `--kind png` render of the HTML.** `@page` margins do not apply
  on screen, so the cover renders flush to `x=0` and the logo looks clipped when the PDF is fine.
- Judge it by opening the PDF itself: `browser_exec` → `new_tab("file:///" + quote(path))` →
  `capture_screenshot()` → look at it. Chrome's PDF viewer shows the real page, the logo and the
  thumbnails of the following pages in one shot. Deep-link with `#page=N` times out; screenshot
  page 1 and read the rest with `pdftotext`.

## What it has to contain

The owner's test is "someone who reads the index understands the folder". That means, in order:

1. **Cover** — logo, title, one sentence of what the estate is, file count, subject count, date.
2. **What this is** — engagement, period, and the one-paragraph history of why the tree looks like
   this (the earlier duplicate scheme, and that it is now one way only).
3. **How every folder is built** — a monospace diagram of a subject folder with a comment per line,
   and the sentence naming the single loose file as the current one.
4. **How files are named** — the pattern, then a two-column table of real filenames against their
   reading. A pattern alone is not enough; one worked example per shape (dated, undated, versioned).
5. **One section per top-level shelf**, each with a lede saying what the shelf is for and a short
   description per subfolder.
6. **A table of every subject**: subject · current file · what sits behind it with counts.
7. **Where to look for what** — "if you want X, go to Y", seven to nine rows. This is the part
   a new reader actually uses.
8. **Provenance** — how the estate was assembled, that duplicates are hash-verified, that nothing
   was deleted, and the manifest paths.

## Counts

Exclude the index artifacts themselves (`00_INDEX*`) from the file count in the index, or the number
is wrong by however many index files exist and changes on every regeneration.

## Converting a stray `.md` document to PDF

An estate that must contain no markdown usually holds one or two real documents that exist only as
`.md` — an approach note, a meeting brief. Converting beats deleting, and the renderer is already
there.

1. Write a small md-subset to HTML: `#{1,4}` headings, `**bold**`, `*italic*`, `` `code` ``,
   pipe tables (header row + `|---|` separator + body), `-`/`*` lists, `1.` lists, `---` rules, and
   blank-line-separated paragraphs. Forty lines covers every document of this kind; do not install a
   markdown package and do not shell out to pandoc when it is absent.
2. Style it for print with the same A4 `@page` block and a `#E6007E` rule under `h2`, so the converted
   file belongs to the same family as the other documents in the pack.
3. Render with the command above, then verify content rather than existence:
   `pdftotext <out>.pdf - | wc -c` against `wc -c <source>.md` — within a few per cent is a pass,
   because the source carries markdown syntax the PDF does not. Spot-check two or three distinctive
   strings (a cohort name, an `ASSUMPTION` flag, a section heading) with `grep -c`.
4. Delete the `.md` and any intermediate `.html` only after that check, and say in the reply which
   document was converted and what it became.
