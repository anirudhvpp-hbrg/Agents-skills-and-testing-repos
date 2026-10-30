---
name: upgrad-client-html
description: "Use when building a client-shareable upGrad HTML document."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [html, client-facing, upgrad, proposal, requirements, pwc]
    related_skills: [client-deck-review, client-deliverable-revision, claude-design, meeting-intelligence-archive]
---

# upGrad client HTML document

## When to Use

- "Make a version I can share with the client in the upGrad HTML format".
- Turning an internal note (requirements, approach, design) into a client-facing page.
- Building a new proposal, TOC or programme design page for a client who has already received upGrad HTML files.

- Rebuilding a curriculum, TOC or programme design the client has already seen into the next version (new hours, new pathways, refreshed content, new session mix).
- “Create the detailed TOC / the document based on the feedback” — a build request, not a discussion request.

The output is one self-contained `.html` file in the house style that prints cleanly to A4. HTML only: no PDF beside it unless Anirudh asks for one. Reviewing an existing deck is `client-deck-review`. Revising a locked one under a brief is `client-deliverable-revision`.

- A figure inside the document: load diagram-design first. It decides whether a figure exists, which one type it is, and how it is drawn. This skill owns the file format only.

## Procedure

1. **Pick the style source: the latest file already sent to the same client family.** Do not design a new look. For PwC, look in `C:\Users\aniru\Downloads` for `upGrad_PwC_*_Final.html`, then `*_V<n>.html`, newest first (e.g. the iBT SC&O Final). Find it with
   `rg --files <dir> -g '*.htm*' | rg -i 'upgrad|pwc|<practice>'`, and point it at a few known folders, never the whole Dropbox root.
2. **Learn its vocabulary before writing.** Dump the `<style>` block and the section headings (`grep -oE '<(section|h2|h3)[^>]*>[^<]{0,80}'`). Write only with classes that exist. The house set: `nav` with `nav-links a`, `hero` with `hero-ctx`, `h1 em`, `hero-promise`, `chips`, `sec`/`sec-alt` > `shell`, `eyeb-num`, `h2.st`, `lede`, `h3s`, `tw`>`ts`>`table`, `tr.sub`, `card`(.b/.g) with `lbl`, `g2`/`g3`, `lv`(.b/.d) with `num`/`meta`, `xform`>`xrow`, `obj-grid`>`obj`, `band`, `answer`, `planrule`, `note`, `ladder`>`rung.expert|competent|developing|notcleared`, `confirm` with `ck`, `tag.o|v|s|ip`, `footer`.
3. **Write the body only, to a scratch file,** with `{{NAVLOGO}}` and `{{FOOTLOGO}}` placeholders. Keep the source's styling: logo in the nav and footer, numbered eyebrows (`01 · ...`), a black band for headline numbers, a confirm box and a next step at the end, and a footer line reading `<Client practice> · <Programme> · <Doc type> · <Month YYYY>` plus the confidentiality line.
4. **Assemble and check with the script:**
   `python scripts/assemble_upgrad_html.py --style <source.html> --body <body.html> --out "<Mitra Artifacts>\YYMMDD_upGrad_<Client>_<Programme>_<Doc>_V1.html" --title "..."`
   It copies the style block and both logo data URIs verbatim. It reports any class missing from the CSS and runs a banned-term scan on the body only. Scanning the whole file throws false hits from inside base64 logos.
5. **Render and look.** Do not ship on the assumption that it renders.
   `chrome.exe --headless=new --hide-scrollbars --window-size=1280,6600 --screenshot=<scratch>\p.png file:///<url-encoded path>`
   then `--no-pdf-header-footer --print-to-pdf=<scratch>\p.pdf`. Inspect the top crop and the bottom crop with vision; the footer must be visible. Raise the window height until the footer appears.
6. **Reply:** the path, the section list, what was removed for the client, and the items the owner must check before sending (anything you proposed, any open conflict). Do not mention style mechanics.

## Rebuilding an approved curriculum into a new version

The full recipe, including the source-dump snippet and the type table, is in `references/curriculum-rebuild-from-source.md`.

1. **Base on the file the client already holds, not on the last thing you wrote.** Their feedback is a delta against that file, so read its session tables before planning anything. Locate it by name in `Downloads\Mitra Artifacts\<Client>\` or the sent-designs tree; a search across the Dropbox root will time out.
2. **Dump its tables to text, one table per block.** Reuse the coverage and evidence wording verbatim; write new prose only where the content genuinely changed. Retyping 150 session cells is how hour totals drift.
3. **Type every session from its code prefix, never from its length.** `CS` is a case, `C` a capstone, `R<n>` a reflection, `H` a hackathon, `S0` the zero-hour kickoff; only fall back to duration for the rest. Duration alone silently turns capstones into cases and turns a code like `RA1` into a reflection.
4. **Mark every session Retained, Refreshed or New, and name the delta in six words or fewer** beside the mark. A refresh claim with no named change is the thing the client's review will attack.
5. **Recompute every number in the generator** — per-pathway hours, session counts, the type mix, long-format hours and the derived Saturday count — and round derived counts to whole numbers. Do not hand-type a total anywhere.
6. **Run `scripts/verify_html_toc.py` before rendering**, then render and look. Ship the HTML only. Do not write a PDF unless Anirudh asks for one in that turn (his standing rule, 2026-10-26: HTML is sufficient and correct). A print-to-PDF into scratch for a page-break check is fine; it is never saved beside the deliverable.
7. **Match the depth of the file the client benchmarks against.** "Same depth as EB" is a structural request, not a length one: dump the reference's headings (`grep -o '<h[123][^>]*>[^<]*' <reference.html>`) and mirror each artefact it carries. A rebuild that keeps the session tables but drops the argumentation reads thinner than the file it replaces even when every number is right. The EB checklist is in `references/curriculum-rebuild-from-source.md`, section 6.

## Content rules for a client-shareable version

- **Strip everything internal:** status timelines, escalations, delivery delays, internal risks (including our own capability gaps), trainer supply, transcript and attribution notes, every individual's name, and internal prices or margins.
- **Label your own additions as proposals** ("we propose", "for your confirmation"). Keep the client's stated architecture intact and build within it. Tag each requirement with its source in the client's terms ("your design deck", "<date> discussion").
- **Keep the client's tool rulings exact.** For PwC: ChatPwC and Microsoft 365 Copilot Chat only. Never write Copilot in Excel, Word or PowerPoint.
- **No dates, prices or launch commitments** unless the owner supplied them. Put open conflicts, such as hours versus weeks, in the confirm list instead of resolving them silently.
- **Close with a confirm list** of numbered, decision-shaped questions, then one next step.
- Use house vocabulary: learners, sessions, outputs, panel. Banned: lesson, quiz, student, flagship.
- **Write headings as claims, never as labels or questions.** The house's accepted documents do this ("Clients buy outcomes now", "Four tracks build, two lead"), and a page built from label headings ("Seven rules", "Session length, platform, live, exam, recordings") reads to this user as bland and junior even when every fact is right. No second person, no meta-commentary about the document, and name the roles that hold a requirement rather than a category noun. The full rules, the calibration method and the audience-noun policy are in `client-deliverable-revision`, under Register.
- **Programme-design defaults (owner rulings) for role-based learning programmes:**
  - Duration differs by role, never one number for all tracks. Hands-on build roles get the longest track, roughly 30–35h. The next role gets roughly 25–30h. Leaders get roughly 15–16h. Two practitioner tracks must not share a duration. Keep the shared foundation and adjust pathway hours: lengthen lab-heavy modules for the longest track, and run leader modules as short working sessions.
  - The capstone is 3h of mentoring plus 3h in which each group presents its deliverable and defends it before a panel. It is the same on every track, and each track has its own capstone deliverable.
  - No post-programme follow-up or reinforcement hours unless the client asked for them. Measurement can still be described, but without allocated hours.
  - Show hours per role in the hero, the at-a-glance table, the flow diagram and a weekly-load chart. When the split is an upGrad proposal, state that the durations are a recommendation PwC has not yet agreed.
- **Build the document; do not hand back the decision list.** When the ask is to create the TOC, the answer is a finished file, not the three questions you were holding from last time. Take the design calls yourself (cloud coverage, hour splits, which sessions are refreshed, tool naming), state each one in a “positions taken” table with its reason, and leave only what is genuinely the owner's: a delivery date, a price, a commercial or client-facing commitment. Questions buried in prose stall the work; a stated position moves it and can be overturned in one word. A drafted client mail is not the deliverable either: when a thread is mid-flight and he says continue, the next visible artefact is the file, and the covering mail is written once the file exists — answering a build request with "say send and I will post it" reads as another round of talking.

## Pitfalls

- **When the ask is to align a TOC to client mail, the attachment is the curriculum.** The mail paragraph is the constraint (scope, what is not final, which personas are still coming). A module-title match is not alignment: also check the sheet header (intent, principle, focus, target outcome) and whether the headline number is one row of a wider table. A second persona in the same workbook is a second document; do not merge it into the file the user pointed at. Alignment rules and the build-versus-analysis split live in `client-deliverable-revision`.
- **A table or card that needs a class the CSS lacks renders unstyled.** Fix the body to use an existing class instead of adding CSS. The house look exists because every PwC file shares one stylesheet.
- **Two logo data URIs are not interchangeable.** The nav logo is drawn for a light background and the footer logo for black. Copy each one from its own `class=` attribute, then hash the decoded bytes against `upgrad_logo_canonical.png` before trusting a sibling file's URI. A letter-square (`brand-mark`) plus a text `brand-name` is not a logo: replace the whole lockup with a white plate and the canonical image on dark bands, and do not leave the words beside the image. Do not restyle the page from the HTML designer showcase in that same folder: it is a motion benchmark with a blue and slate palette, and the house colours are red, black, grey and cream. Prove the fake mark is gone with the tag (`>uG<`), not a bare substring search, because the PNG base64 contains those letters.
- **Session references must match the client's numbering.** When placing an addition ("Route 1 S11"), check the number against their deck text (`pdftotext -layout`) first. A wrong session number tells the client you did not read their deck.
- **Write a client sentence only if you can trace it to the client's own words or mark it as a proposal.** For example, a panel composition that was never discussed must read "we propose".

- **Tabbed, level-wise layout (asked for as "a detailed page for each level").** Copy the SC&O Final pattern: `nav-links` holds `button.navtab[data-tab]`, each page is `div.pane` (overview `pane active`), and the tab `<script>` from the source goes after the footer. The assemble script reports `navtab` as missing from the CSS. That is expected: it is a JS hook, styled through `.nav-links button`. Each level page carries an eyebrow, `answer` (stated outcome), `trio` rows (Owns, Audience, Cadence, Tools, Proof), a capability `obj-grid` with depth labels, a session-by-session table, a week-by-week table, the capstone, and a rubric with a gate column plus the ladder. To screenshot a hidden pane, render a scratch copy with that pane set active. The print PDF already shows every pane.
- **"Remove dates" covers body text, footer and source labels.** Write "Our discussion" and "Your design deck", with no month in the footer, then grep the body for month names and years before shipping. The filename keeps its YYMMDD prefix under the artifacts rule.
- **Generate long session tables from data.** A small Python generator (sessions as tuples, then helpers for the tables, rubric and ladder) keeps hours and session numbers consistent across the overview grid, route pages and week tables.

- **Table dumps delimited by `===== TABLE n (R rows, C cols) =====` truncate if you split on the delimiter.** The header line itself contains a second `=====`, so `block.split('=====')[0]` returns the header and nothing else. Strip the header with a regex and split rows on newlines instead. The symptom is silent: zero parsed sessions, a document that builds with empty tables.
- **Your own verifier will double-count if it sums every `<td class="c">N h</td>`.** The Total row uses the same class. Subtract the Total cell (or exclude `.tot` rows) before comparing the session sum against the stated total and the KPI.
- **A source deck carries another client's numbers and its own defects.** Headcounts, cohort counts, delivery-instance figures and internal file notes (“three sessions in the EB file”, “eleven IDs were skipped”) must not survive into the rewrite. State the outcome of a fix, not the defect it repaired.
- **Round derived counts.** “~10.2 six-hour Saturdays” reads as machine output and invites arithmetic questions; “~10” reads as a plan. Compute the precise value, present the rounded one.
- **Any table wider than five columns needs its own scoped type class.** At six pathway columns the house table (15 px, roomy padding) wraps every cell into three lines. Add a page-local `.ts.mx` rule — 12.5 px cells, 10 px headers, 8–9 px padding, `vertical-align:top` — and leave the shared classes alone; editing the global table style repaginates every other table in the document.

- **Do not judge mobile layout from `chrome --headless --window-size=390,...`.** On Windows the headless window will not go narrower than about 500 px, so the screenshot looks clipped on the right when nothing is wrong. Check responsiveness through CDP instead: `Emulation.setDeviceMetricsOverride` at 390, 768 and 1280, click every `.navtab`, and compare `scrollWidth` with `clientWidth`. Ignore elements inside `.ts` and `.nav-links`, which scroll by design.
- **Surgical-revision requests ("only these N changes").** Copy the previous body first, edit the generator with exact-count string replacements (assert count == 1, or N for repeated session modes), regenerate under a new version number, then diff the old body against the new one and confirm every changed line belongs to an approved area. Re-run the hour arithmetic per route: session count × 3 = cluster total = week-table sum.

- **"Format it like the EB TOC" means EB's own shell, not the house nav/sec style.** The EB CM8 file has a different stylesheet: `hero` + `tabbar` of `.tab[data-tab]` + `section.panel#tab-<id>` + `block` with `sec-eyebrow`/`h2`/`lead`, `subhead`, `pd-grid`>`pd-card`, `grid-3/4`>`card`(.az/.gr) with `c-lbl` lists, `obj-grid`, `flow`>`fnode` journeys, `xform`>`xrow`, session tables `td.code/sname/dur/cov/lab` with `phase-row`(.midp), badges `b b-new|b-enh|b-mid|b-ext`, `spec-grid`>`spec-col` for per-stack specialisations, and `complete`>`bands`. Port content into that shell with a generator (parse the source to JSON, emit EB markup, copy EB's `<style>` and `<script>` verbatim); every pathway tab carries all EB blocks (program details, prerequisites, audience profile, outcomes by ownership, objectives, modalities, sessions, assessing completion). New panel ids need EB's `#tab-fullstack .card` rules duplicated for them, and a 7-tab bar needs `.tabbar{overflow-y:hidden}`. The OneCloud generator lives at `Downloads\Mitra Artifacts\PWC\_build\2026-10-26-onecloud-eb-format\`.

- **Never name another client programme in a client file.** For OneCloud, "EB" or "Emerging Business" must not appear anywhere: not in body text, feedback tables, labels or titles. Anirudh ruled this on 2026-10-26. Refer to it as "the established curriculum" instead. Before shipping, grep the whole file for `\bEB\b`.
- **SVG diagrams in these pages:** build them in the generator as functions, using the page palette (ink #0A0A0A, accent #D91F00/#FF2500 on no more than two focal elements, tint #FFF1EC). Give each diagram `role="img"` with prefixed `<title>`/`<desc>` IDs, draw arrows before boxes, and use elbow connectors only. Badge fills must contrast with both the card and the page; a white-filled badge disappears on a white legend. Wrap SVG text by measured width rather than letting long stage names run past the edge of narrow boxes, then render with headless Chrome and inspect crops. The OneCloud V4 weekly-rhythm generator is in `Downloads\Mitra Artifacts\PWC\_build\2026-10-26-onecloud-v4-weekly\`.

- **Anirudh's review rules for PwC programme pages (OneCloud V5, 2026-10-26):**
  - Open with a detailed context section before any design: what PwC told us mapped to what the design does, who joins each pathway, and the constraints the design has to hold to.
  - Colours are upGrad red, black, grey and cream only. Remap the EB stylesheet's azure, green and amber tokens and hex values in the CSS itself; overriding `:root` alone is not enough.
  - Every masterclass carries 20 to 25 words of coverage; assert it in the build.
  - Every deep dive, hackathon and capstone row shows the activity, then an "Artefact" line beneath it.
  - The only session types are Masterclass, Reflection, Deep Dive, Hackathon and Capstone. No "studio", "case", "lab" or VILT labels.
  - Use the canonical logo `Dropbox\Downloads\07_Design_Studio_Heuristics\upgrad_logo_canonical.png` (opaque white background) on a white plate inside dark bands, never a text wordmark.
  - No closing "learner experience and business value" section.
  - Headings in his voice are short claims ("Four pathways build, two lead", "Friday reflection makes Saturday work"); a sentence that lists counts ("Six pathways run on one weekly rhythm and five session types") reads as machine-written.
- **Check SVG overflow in the browser, not by eye.** Show every panel, then for each `<text>` compare `getBBox()` with its smallest containing `<rect>`, with the viewBox, and with small badge rects. Prove the check fires by injecting a deliberately long text. Badge rows also need a width budget: step = (card width - padding - badge) / (badges - 1).

- **PwC release gates (OneCloud V6, 2026-10-26):**
  - No em or en dashes.
  - British spelling, unless an earlier owner ruling for that programme says otherwise. The iBT Decarbonisation file uses US spelling and keeps the practice name British. Read the programme's last change log before choosing, and if the brief's own wording points the other way, name the conflict to the owner rather than sweeping silently.
  - No version chatter: no "revision N" and no "the version dated…".
  - Expand every acronym at first use in body text. `expand_acronyms()` in the `_build/2026-10-26-onecloud-v6/build_v6.py` script does this and skips SVGs.
  - Each pathway tab carries a business gap, an L1-L5 target level per tier and a Transfer Card.
  - Each hackathon and capstone carries a brief with a 3-hour time split, with prerequisites listed separately.
  - One "For PwC to confirm" box covering load, start and end dates (checked against the DoPT holiday list) and the lab environment.
  - Treat only pasted client evidence as client evidence. When a gate asks for scope the evidence dropped (e.g. sector FDE), HOLD rather than invent it.

- **OneCloud FINAL rulings (2026-10-26), these override the earlier rules where they conflict:**
  - Name the baseline curriculum honestly when Anirudh asks: "Emerging Business (EB) curriculum provides the foundation for...". The earlier "never name EB" rule held only until that instruction.
  - No proposed start dates or cut-offs in the client file. Dates, holidays and in-person days go in the covering mail and the cohort calendar.
  - Any upGrad design choice above the client's stated load gets labelled as a proposal ("We propose... for PwC to confirm").
  - Add a Status column (Confirmed / Proposed / To confirm) to the "What PwC told us" table.
  - Sectors are illustrative, not assigned.
  - Tier names are Practitioner, Manager and Leader (never Partner for leadership).
  - Panel staffing and post-programme reviews by PwC people are to-confirm dependencies, with the arithmetic shown (e.g. 20 × 15 min = 300 panel-minutes).
  - Check that SVG labels and `<desc>` text use the same step words as the prose.

- **Data dashboards in this house style (nomination or survey analysis):** same shell, with a `band` for the four headline numbers, `xform` rows for track moves, `ladder` for confidence, `obj-grid` for method steps and a `confirm` box that closes. Filter and bar CSS is page-local and the data cells escape literal `None`. Keep it to about 500 words: verdict hero, band, one bar chart, one reconciled matrix, the filter table, the confirm box. A page built on inferred placement carries a "Draft for review" marker in the hero and nav tag. Details in the `data-explainer-html` skill.

## Support files

- `scripts/assemble_upgrad_html.py`: combines the style source and the body, then runs the class and banned-term checks.
- `scripts/verify_html_toc.py`: tag balance, per-pane hour reconciliation against the stated totals, mark-tag counts and a banned-token scan. Run it before rendering; it exits non-zero on any failure.
- `references/curriculum-rebuild-from-source.md`: rebuilding an approved curriculum or TOC into the next version — source dump, type table, marks convention, the overview sections a rebuild needs, and the client-hygiene checklist.
