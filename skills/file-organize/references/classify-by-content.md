# Classifying leftovers by content

For the files whose name gives no category. Order of evidence: file name, then the document's own first page, then the extension. Name rules first because they are free; content only for what survives them.

## Extract the first page, per format

All of this runs on the recorded venv (`C:\MITRA\venv313\Scripts\python.exe` carries pypdf, python-docx, openpyxl, Pillow). Keep each extraction to ~900 characters and never let one bad file stop the run; record the failure and carry on.

| format | how |
|---|---|
| `.pdf` | `pypdf.PdfReader(path, strict=False)`, `extract_text()` over the first two pages |
| `.docx` | `docx.Document(path).paragraphs` texts; if empty, the first table's rows joined by ` \| ` |
| `.pptx` | no python-pptx needed: `zipfile.ZipFile`, list `ppt/slides/slideN.xml` in numeric order, regex `<a:t>(.*?)</a:t>` over the first four slides |
| `.xlsx` | `openpyxl.load_workbook(read_only=True, data_only=True)`, first sheet, `iter_rows(max_row=12, values_only=True)` |
| `.zip` | `zipfile.ZipFile(p).namelist()[:25]` — member names tell you what the archive is |
| images | `PIL.Image.open(p)`: `format`, `size`, `mode` — a 1200x628 png is a slide, a 3024x4032 heic is a photo |
| `.md` `.txt` `.py` `.json` `.yaml` `.html` | first 4 KB, decoded utf-8 → cp1252 → latin-1 |

Two failure modes worth naming rather than guessing at: an encrypted PDF raises `File has not been decrypted`; a scan returns empty text. Both are "leave it with a reason", not "pick the nearest category".

## Two passes, in this order

1. **Automatic pass.** Ordered, boundary-safe rules on the normalised name (see the pitfalls in SKILL.md): clients first, then spiritual / career / money / learning-work / external-report families, then extension. First match wins; no scoring, because a scored rule set hides which rule fired and is impossible to debug.
2. **Read-back pass.** After applying, read the destination folders back — group the ledger by destination and look at the names. This is where a McKinsey report in Finance and a phone voucher in Essays get caught. Fix them with an explicit `old path -> new folder` list; do not rerun the classifier.
3. **Hand override pass.** For the tail that resisted, an exact `relative path -> category` JSON map, applied directly. Rules that were loosened until they caught the tail start catching the wrong files everywhere else.

## Category families that work on a mixed personal/work archive

`01–05 Spiritual` (vedanta, puja, stotra, jyotish, culture) · `10 Work - Clients/<Client>` · `11 Work - Method and Approach` (proposals, curriculum, TOC, blueprints) · `12 Work - Analysis, Pricing and Trackers` · `13 Work - Meeting Notes and Transcripts` · `14 Work - Email Exports` (.msg) · `15 Work - Archive` (former employers) · `20 AI, Agents and Prompt Engineering` · `21 Research Papers` (external reports and journals, including vendor whitepapers) · `22 Essays and Thought Leadership` · `30 Books and Reading` · `40 Career - Resumes and Profiles` · `41 Career - Employment Records` (payslips, Form 16, offer and relieving letters) · `50 Finance` (statements, invoices, insurance, receipts) · `51 Travel` · `52 Personal Documents and ID` · `60 MITRA and Systems` · `61 Code, Skills and Repos` (source trees, build output, skill trees) · `70 Courses and Training Material` · `80 Notes` · `90 Photos and Images` · `91 Audio` · `95 Templates and Assets` · `99 Unsorted - Review`.

Content signals that are worth a rule because the name never says it: `Form No. 16 / certificate under section 203` → Employment Records; `Detailed Statement / Account Number` → Finance; `tax invoice / original for the recipient` → Finance; `PNR / Order ID / Travels` → Travel; `Registration Certificate of Vehicle` → Personal; `Participant Report / Calculation Sheet` → Analysis; `Abstract / arXiv / Keywords` → Research Papers; `IMG_…HEIC` member names → Photos.

## What to leave in the review folder

Empty or zero-byte files, encrypted PDFs, text-less scans, unnamed print output (`finalPdf.pdf`), failed web captures (the page that was saved is a "blocked" or "access denied" page), and artefacts that are not documents at all. Each one gets one clause of reason in the ledger and in the reply. Never invent a category to make the review folder empty.
