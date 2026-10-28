---
name: data-explainer-html
description: "Use when turning a workbook into a visual HTML explainer."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [html, charts, explainer, xlsx, slicer, analysis]
    related_skills: [xlsx, upgrad-client-html, diagram-design, document-to-action-items]
---

# Data explainer HTML (workbook/report to one self-contained page)

For requests like "a detailed HTML with visualizations so a first-time reader understands the data, the current stand, the breakdown and the approach", optionally with a filter tool ("slicer"). Output is ONE .html file with no external libraries or CDN.

## Procedure

1. **Read the sources fully before planning.** Dump the .docx (paragraphs, headings, tables) and every workbook sheet (name, size, first rows, headers). Use `openpyxl.load_workbook(path, data_only=True)`. Find the row-level sheet, the summary sheet, the exceptions/duplicates sheets and the rules sheet.
2. **Write one generator script** (Python, stdlib plus openpyxl) in `Downloads\Mitra Artifacts` and emit the HTML from it. Every number on the page is computed from the workbook; narrative numbers are f-string values, never hand-typed.
3. **Assert the headline numbers against the existing report** at the top of the generator (row count, High/Medium/Low counts). A mismatch means a mapping error or a source discrepancy; do not paper over it.
4. **Page order for a cold reader:** (1) the short version in one box plus 4 KPI tiles; (2) background: what the programme is, the yardstick, a glossary of every coded label (L1, L3A, provisional, diagnostic); (3) where things stand; (4) the result; (5) did the inputs fit the result (nominated vs recommended heatmap); (6) the approach as numbered step cards; (7) data weak points with counts; (8) next actions; (9) how far to trust it. Put the filter tool right after the result and link to it from the header.
5. **Charts with no library:** horizontal bars as CSS divs (width = value / max), stacked bars as flex segments with a count label and a legend, a heatmap as a table whose cell background alpha scales with the value (green on the diagonal, red off it). Colour per category is fixed once in a dict and reused everywhere.
6. **Slicer:** embed rows as JSON (`json.dumps(..., ensure_ascii=False)`) in a `<script>`; one `<select>` per categorical field built from the distinct values, one text search over name/role/flags, a Reset button, a live count line broken down by label, and click-to-sort headers. Escape cell text in JS. Define any derived label (e.g. Good fit / Check first / Moved / Cannot place) in a visible note above the table, with its exact rule.
7. **Verify, then ship:** parse the embedded JSON back from the output and compare counts per category to the workbook; run `node -e "new Function(<script text>)"` to catch JS syntax errors; strip tags and read the text back for contradictions. Save to `Downloads\Mitra Artifacts` with a date prefix; copy beside the source files when they live in a project folder.

## Pitfalls

- **Check what each status label means before turning it into a percentage.** In a classified/low-confidence/blank split, "classified" can already exclude the low-confidence rows; a first-draft headline that added them overstated the share (96% instead of 87%). Re-derive each headline from the source report's own definition.
- **Workbook cells can hold the literal string `None`** next to real None values. Normalise both to blank in one escape helper, then assert `'>None<'` is absent from the output; otherwise empty cells print "None" in tables.
- **When the workbook and the narrative report disagree by a small count** (e.g. 14 vs 13 re-routed), say so on the page and in the reply instead of choosing silently.
- **Keep JS in a plain (non-f) string with `__DATA__` placeholders** and `.replace()` them; f-strings turn every `{` in JS into a format error.
- **The slicer exposes names and designations.** Say so in the reply so the file is treated as internal.
- **"Simplify the dashboard" means a one-screen cut, not a trimmed copy.** Keep: headline tiles, one chart (recommended track stacked by confidence), the filter table with 4 selects plus search, and three next actions. Drop background tables, glossary, heatmap and exceptions. Ship it as a separate file so the long explainer survives, and offer the one piece worth restoring (the nominated vs recommended heatmap).
- **Client-shareable or house-styled version:** build it as an upGrad page instead of this plain template. Load `upgrad-client-html` (house CSS, assemble script, release gates) and `anirudh-writing-engine` (verdict-first claim headings, numbers with basis, forward-terminating close). Page-local chart and filter CSS goes in a `<style>` at the top of the body, and the assemble script's missing-class report will list those classes, which is expected. Bars and tags use only red, black, grey and cream: confidence is black (High), red (Medium), grey (Low); fit labels use `tag.s|o|ip|v`.
- **When Jobs is named as the designer:** its brain is a separate model alias that a session may not be able to call. Apply its pipeline by hand (one-sentence central message, spine tension to diagnosis to resolution to action, filter, single-job sections, meaning-to-visual-form map, no concept stated twice) and tell the user it was applied rather than run.
- **Counting "nominated track kept" needs the same denominator as the source report.** Count only nominations that gave a track and answered its section (diagonal over diagonal plus real moves); including blank rows that named a track inflates the base (403 vs 399).
- **Offer, do not build, extras not asked for** (per-track deep dives, named candidate lists); the filter tool usually covers them.
