---
name: commercial-proposals
description: "Use when costing, pricing or auditing a proposal commercially."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [Proposals, Consulting, Sales, Pricing, Excel, PDF, Commercial]
    related_skills: [pdf, powerpoint, xlsx]
---

# Commercial Proposals

_Upstream description: "Separate commercial/pricing data from narrative approach in proposal documents. Create client-ready deliverables: narrative PDF (no pricing) + editable Excel (all pricing)."_

## When to Use

Load this skill whenever the user asks you to:
- Separate commercial/pricing data from a narrative approach document
- Create a "client-ready" proposal where pricing is in an editable spreadsheet, not hard-coded
- "Remove the commercials and send them in an Excel" from a combined PDF
- Prepare proposal deliverables with a clean approach doc + companion pricing workbook
- Any business/consulting proposal where pricing needs to be editable by the recipient
- Review a costing, pricing sheet or commercial model against the design or TOC it is meant to price (see "Reviewing a costing against the design" below)

## Core Principle

**Never send a client a PDF with hard-coded pricing they can't edit.**
Always deliver:
1. **Narrative approach document** (PDF) — strategy, scope, deliverables, gates, exclusions. **Zero pricing numbers.**
2. **Editable pricing spreadsheet** (XLSX) — all commercial data, fully editable, so the client can restructure, recalculate, or reformat to their procurement requirements.

## Workflow

### Step 1: Extract Data from Source PDF

```python
import fitz  # pymupdf

doc = fitz.open("path/to/proposal.pdf")
for i, page in enumerate(doc):
    text = page.get_text()
    print(f"=== PAGE {i+1} ===")
    print(text)
```

**Install first:** `uv pip install pymupdf`

**Pitfall:** Image-based PDFs (ReportLab with embedded images) return GET_TEXT but the text IS there — pymupdf extracts it from the compressed stream. Try it before assuming you need OCR.

### Step 2: Create the Approach-Only PDF (no numbers)

Use **reportlab** to generate a clean narrative PDF:

```bash
uv pip install reportlab
```

Key patterns:
- `SimpleDocTemplate` with decent margins (2.5cm left/right, 2cm top/bottom)
- `HRFlowable` for section dividers
- `ParagraphStyle` for consistent hierarchy (title → h1 → body → bullet)
- Reference the separate Excel workbook with a note: "Detailed commercial figures are provided in the accompanying editable Excel workbook."

**Pitfall:** Keep the approach PDF focused on WHAT and WHY, not HOW MUCH. Include scope, layers, offer models, included/excluded items, and margin-control gates. Leave pricing entirely to the Excel.

### Step 3: Create the Editable Pricing Excel

Use **openpyxl** for professional multi-sheet workbooks:

```bash
uv pip install openpyxl
```

**Styling conventions for professional output** (see `references/excel-styling.md` for full examples):
- `header_font` = Calibri bold 11pt, white, on dark blue `#2F5496` fill
- `data_font` = Calibri 10pt with thin borders
- `green_fill` = `#E2EFDA` for total/summary rows
- `auto_width` helper that sizes columns to content (min 12, max 40 chars)
- `write_header` / `write_row` helper functions for consistent styling
- Use `sheet_properties.tabColor` for color-coded sheet tabs

**Sheet structure pattern:**
1. Main overview (Year 1 / Year 2+ breakdown)
2. Offer comparison (side-by-side options)
3. Cost-to-price rules (component-by-component)
4. Scale economics (volume pricing + included/excluded)
5. Margin gates / validation steps

### Step 4: Place Deliverables

Copy both files to the client folder:

```bash
cp "$SOURCE/Approach.pdf" "$DEST/Proposal_Approach.pdf"
cp "$SOURCE/Commercials.xlsx" "$DEST/Commercial_Breakdown.xlsx"
```

## Reviewing a costing against the design

Full method and check list: `references/costing-review.md`. The order matters.

1. **Fix the source document first, before touching a number.** Match the costing's own row labels (service-line or route names, hours, session counts) against the candidate design file's text. Do not accept a design just because it has the same number of tracks as the costing has rows — two client designs sit side by side in the same folder and both have three. If the labels do not appear in the file, you have the wrong file: ask for the path rather than guessing the newest one.
2. **Recover the sheet's formulas before judging them.** A pasted tab-separated costing arrives without headers. Fit candidate formulas to the money columns and accept a reading only when the identity reproduces every row exactly. Then state the reading in the report and name which findings would move if it is wrong.
3. **Compare hours, sessions and population against the design's own ledgers**, not against the sheet's summary columns. Rebuild every route total from its session rows (weekday blocks, weekend blocks, reflections) and use that as the reference.
4. **Look for what the model structurally cannot express**: headcount, cohort count, panel size, content-build effort, environment or clearance work. A per-delivery-hour model prices one cohort; the design almost always leaves cohort count open, so name the multiplier and its sensitivity.
5. **Reconcile three numbers that are usually allowed to disagree**: sum of line prices, the deal-level total, and the tax line. Report the margin at each of the first two — a deal total set below the line items is a margin change, not a rounding difference.
6. **Report in the user's shape**: verdict in sentence one, numbered findings each carrying its figure and its basis, an explicit line for what you could not verify, and one closing offer to rebuild. No preamble about which documents you read.

Review pitfalls:

- **A costing whose hours match the design can still be wrong in rate and population.** Matching totals is the weakest check; rate per delivery hour, faculty count per route and per-learner exposure are where the money moves.
- **Check the direction of seniority in the rates.** The route needing the scarcest faculty (architect, partner-level, build experience) is often the one costed with a single trainer at the lowest rate, because the row was cloned from the simplest route.
- **A 40% margin is usually cost ÷ 0.6, not cost × 1.4.** Read the divisor before quoting a markup; the two differ by roughly a quarter of the price.
- **Never accept the tax line as a percentage without naming the rate the jurisdiction allows** for the service (training in India is 18% GST). A 3% figure is a placeholder until shown otherwise.
- **Deal-level cells pasted into every row triple-count when summed.** Detect them: they are identical across rows, and a residual column reproduces only against the deal figure, not the row figures.

## Pitfalls

- **Don't embed pricing tables in the approach PDF** — the entire point is to separate them. The approach PDF should contain zero INR/₹ figures.
- **Don't forget the "pricing note"** in the approach PDF — explicitly state that pricing is in the companion Excel workbook so the client knows where to look.
- **Don't use plain openpyxl without styling** — unformatted Excel looks unprofessional. Always add headers, borders, fills, and auto-width.
- **Don't skip the margin-control gates** — clients need to know what assumptions the pricing is based on. Include a validation checklist so they understand the pricing isn't final until scope is confirmed.
- **Include/exclude clarity** — always spell out what's included and what's excluded in both the approach PDF and the Excel. This prevents scope creep.
- **Windows path note:** OneDrive paths with spaces need quoting in bash. Use `/c/Users/...` (MSYS) or `C:\Users\...` (native). MSYS paths work in terminal() but not in execute_code().
- **Library availability:** On fresh Windows installs, pymupdf, openpyxl, and reportlab typically need `uv pip install` first. The Python version is 3.11 for the main Hermes runtime.

## Related

- `pdf` skill (`references/ocr-extraction.md`) — scanned/image-only PDFs, OCR, equations
- `powerpoint` — if the proposal needs to become a slide deck instead of a PDF