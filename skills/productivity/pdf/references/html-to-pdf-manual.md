# Designed documents from HTML → PDF (manual, report, proposal)

Use when the deliverable is a *document a stranger can learn from* — a manual, a reference
guide, a report with cover and contents — rather than data dumped into pages. reportlab's
`pdf_create.py` spec is for structured data; layout quality and typography come from HTML
plus print CSS rendered by a headless browser.

## Why this path

- Chrome's print engine gives real typography, running footers, repeating table headers,
  vector text (so the PDF is searchable, not an image) and CSS page breaks.
- The whole document is one reviewable artifact: the HTML is the source, the PDF is the build.
- Verification is cheap: page count, word count per page, and rasters you can actually look at.

## Pipeline

1. **Author one self-contained HTML file** in the scratch directory. No external CSS/JS/fonts
   (no network at render time, no font substitution surprises). Structure it as sections, each
   starting a new page:

   ```css
   @page { size: A4; }
   .part { page-break-before: always; }
   thead th { /* Chrome repeats thead on every page a table touches */ }
   .steps { counter-reset: step; list-style: none; }
   .steps > li { counter-increment: step; position: relative; padding-left: 7.6mm; }
   .steps > li::before { content: counter(step); position: absolute; left: 0; /* numbered bubble */ }
   .note, .warn { page-break-inside: avoid; }
   ```

   A cover page is a flex column with `height: ~246mm` inside a ~265 mm content box (A4 minus
   0.55 in top / 0.72 in bottom margins) and `page-break-after: always`.

2. **Render with headless Chrome over CDP** (`browser_exec`) rather than shelling out
   `chrome --headless --print-to-pdf`, because the CDP call returns the bytes and controls the
   footer:

   ```python
   import base64
   goto_url("file:///" + html_path.replace("\\", "/")); wait_for_load()
   res = cdp("Page.printToPDF",
             printBackground=True,
             paperWidth=8.27, paperHeight=11.69,          # A4 in inches
             marginTop=0.55, marginBottom=0.72, marginLeft=0.62, marginRight=0.62,
             displayHeaderFooter=True, headerTemplate="<div></div>",
             footerTemplate=("<div style='width:100%;font-size:7.5pt;color:#6b7580;"
                             "padding:0 15mm;display:flex;justify-content:space-between;'>"
                             "<span>Doc title &middot; v1.0</span>"
                             "<span class='pageNumber'></span></div>"),
             preferCSSPageSize=False)
   open(pdf_path, "wb").write(base64.b64decode(res["data"]))
   ```

   `preferCSSPageSize=False` keeps Chrome's own margins; leaving it True overrides the margin
   arguments and can push the footer off the page.

3. **Measure, then fix pagination** before looking at anything visual:

   ```python
   from pypdf import PdfReader
   r = PdfReader(pdf)
   for i, pg in enumerate(r.pages, 1):
       flat = " ".join((pg.extract_text() or "").split())
       print(i, len(flat.split()), flat[:60])   # words per page + first words
   ```

   Read the word counts, not just the page count: ~300–700 words per A4 page at 10 pt, so a
   page under ~150 words after the cover is an orphan spill. Tighten the stylesheet — body font
   −0.5 pt, line-height 1.52→1.44, cell padding −1 pt, list margins −1 mm typically recovers
   8–10 % of vertical space and folds a 14-page draft into 13 clean pages. Callouts with
   `page-break-inside: avoid` are the usual culprit: they jump whole onto the next page even
   when only a few millimetres short, so also merge short key/value rows rather than deleting
   the callout.

4. **Build the table of contents last.** Detect where each section actually landed by matching
   the header in the extracted text (letterspaced headers extract as `P A R T 3`), then write
   those numbers into the TOC. Single-digit changes do not reflow the document, so patching the
   TOC after pagination settles is safe and needs no second iteration.

5. **Look at it.** Raster a few pages and inspect them as images:

   ```python
   import pymupdf
   d = pymupdf.open(pdf)
   for i in (0, 1, 2, 6, 8, 10):
       d[i].get_pixmap(dpi=100).save(f"p{i+1}.png")
   ```

   Check the cover, the contents, one prose page, one table page, one numbered-list page. Look
   for clipped cells, cramped rows, bubbles misaligned against their text, and a table header
   stranded at the foot of a page.

   A 100-dpi render can make a short word look cut in half ("Tree" reading as "T"). Before you
   edit any text on that evidence, confirm it is real: `pg.get_text("blocks")` gives each block's
   `x0/x1`, and `pg.get_pixmap(dpi=300, clip=pymupdf.Rect(x0,y0,x1,y1))` gives a crop that shows
   what is actually printed. Most such truncations are a rendering artefact, not a content bug.

## Diagrams as inline SVG

Hand-drawn SVG inside the HTML is the right way to make a teaching document illustrated: it stays
vector at any zoom (the finished PDF then reports zero raster images), needs no assets, and is
editable with the rest of the source.

- **Style from the document stylesheet, not inside each `<svg>`.** Inline SVG inherits document
  CSS, so define `svg .ln{stroke:...}`, `svg .f1{fill:...}`, `svg text{}`, `svg .sm/.xs{}` once and
  keep the markup to geometry plus `<text class="sm">`. Every figure then matches the page.
- **Cap the height or one diagram eats a page.**
  `.fig svg{max-width:100%; max-height:70mm; width:auto; height:auto; display:block; margin:0 auto}`
  keeps a wide `viewBox` from claiming 90 mm and re-flows every page behind it.
- **Draw each solid object as ONE closed filled path.** Building a cantilever out of a separate
  filled bar plus an open path that closes back down the wall silently adds a second leg, so a
  shelf over air renders as a bridge — plausible at a glance, wrong in meaning. Write the outline
  once (`M x0,ybase L x0,ytop L xend,ytop L xend,yshelf L xwall,yshelf L xwall,ybase Z`), fill and
  stroke that single path.
- **Keep labels outside the geometry they describe.** A caption placed inside a dashed "empty
  air" region collides with the arrowheads in it; put the text above or beside the shape and let
  the arrow carry the meaning.
- **Verify figures the same way as text**: raster the page, look at it, and crop to any figure
  whose labels sit close together.
- **Check what the figure MEANS, not only that it fits.** Layout-clean drawings still teach the
  wrong thing: a support that stops short of the part but reads as touching it, an arrow pointing
  the wrong way, a comparison whose left and right panels are not actually the same object, an
  axis or slider whose direction contradicts the text. Raster the figure page and ask "would a
  beginner learn the right rule from this?" — that check caught three diagrams drawing a bridge
  where the text described a cantilever.
- **Give every `<svg>` a unique `aria-label` and replace figures by that anchor.** A regex
  (`r'<svg viewBox="[^"]*" role="img" aria-label="LABEL">.*?</svg>'` with `re.S`) swaps a whole
  figure without touching coordinates or neighbouring markup, and the label doubles as the
  accessibility name. Keep the label describing the teaching point, not the file.

## Papers and reports: let sections flow

For a technical paper or long report, do not put `page-break-before: always` on every section. On a 22-page paper it produced 6 orphan pages of 90–240 words. Force breaks only on the cover, the contents page, the start of the body, the references and the appendices, and keep `h2/h3 { page-break-after: avoid }`. Write section headings as unique strings (e.g. `7 The mathematics of memory`) so that a TOC pass can find them in the extracted text, and match only from page 3 onward so the contents page itself is not counted.

## Revising a published paper (v1.0 → v1.1 after review)

1. **Copy the part files into a version subfolder** (`paper/v11/`) and edit only the copies; the
   published source stays reproducible. Copy the placeholder TOC part (`{{1}}`…), not the filled one.
2. **Land code fixes and their test results before the text that describes them**, so every new
   number in the paper is a real output, not a promise.
3. **Apply edits from one script of `(file, old, new)` triples** that asserts each `old` occurs
   exactly once and writes nothing if any miss. Scattered sed edits silently skip changed text and
   double-apply on re-runs; the all-or-nothing script makes a 70-edit revision safe to rerun.
4. **Grep the assembled HTML for every stale token** (old version, old counts, old function totals,
   "four releases", old enum values) after applying; reviewer fixes usually ripple into the cover,
   abstract, figures, tables and appendices, not just the section named.
5. **Answer each review point visibly**: retitle tables whose evidence class was wrong, add a
   change appendix mapping point → change → section, and put new negative findings in the abstract,
   not only in the body.
6. Render, run the TOC pass, fill, re-render, confirm the TOC numbers did not move, raster the cover
   and the densest new tables, then update the footer version and the metadata subject.
7. Save as a new file with the version in its name beside the old one; never overwrite the published
   version.

Evidence tags in a self-describing paper: keep **T** (a code test passed, on fixed inputs) separate
from **M** (state of the system measured), state that tags apply to the sentence or table carrying
them and that an untagged number is S (read from spec/source). A table of engine outputs on fixed
inputs is verification, never measurement.

## When a section is one-and-a-bit pages

Tightening the stylesheet folds most spill pages, but a section that genuinely needs ~1.15 pages
turns into an orphan if you force it. Split it deliberately instead: close the section, open a
`<section class="part">` with a `<div class="part-no">Part N · continued</div>` header, and give
the second page real content (a decision table, the remaining figure, a worked example). Cramming
produces a worse page than continuing the part honestly — and a page carrying under ~150 words
reads as a mistake, not as a divider.

A simpler edition can legitimately be longer: when the ask is "make it easy for a first-time
reader", the gain comes from plain vocabulary and pictures, not from a lower page count.

## Deliver the source beside the build

Copy the finished HTML next to the PDF (`<name>.source.html`) and say where it is. The user's next
request is usually a revision, and editing the source renders an identical-styled second edition
in one pass; reconstructing the layout from the PDF is hours of work.


6. **Set metadata** in the same pass and re-open to confirm:

   ```python
   d = pymupdf.open(pdf)
   d.set_metadata({"title": ..., "author": ..., "subject": ..., "keywords": ...})
   d.saveIncr(); d.close()
   ```

## Tooling without touching the harness venv

The managed environment has no `pip`, so `python -m pip install pypdf` fails with
`No module named pip`. Run PDF tooling through uv instead — it resolves packages per call and
installs nothing permanently:

```bash
uv run --quiet --with pypdf --with pymupdf --python 3.13 python verify_pdf.py
```

## Overflow scan caveat

Checking that no text block exceeds the page box is useful, but the running footer sits near
y = 827 pt on an 842 pt A4 — a naive `max(y1)` assertion flags every page. Exclude the footer
band (y > 800) or assert against the content box.

## Content rules for a teaching document

- Cover carries: what it is, a one-line subtitle, software/engine/machine/edition in a meta
  block, and one honest sentence about how the numbers were obtained.
- Open with why the subject exists before how to configure it. A manual that starts at the
  settings panel teaches nothing.
- One decision rule per knob: what it does, which direction adds material or time, and the
  symptom that means move it. Never a wall of numbers without the reasoning.
- Troubleshooting as symptom → likely cause → first change, one row each.
- Close with an appendix that separates **measured on this machine**, **verified from the
  application's own strings or files**, **general practice / rule of thumb**, and **not checked**.
  A document that labels its own evidence survives being read two years later; one that does not
  becomes a liability the first time a number changes.
