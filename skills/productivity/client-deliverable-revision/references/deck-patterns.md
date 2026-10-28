# Deck patterns that transfer between house capability decks

A catalogue of layout mechanics that carry from one client capability deck or TOC to another, because they express something every one of those documents has to say. Each entry states what the pattern expresses, the condition under which it transfers, and the CSS plus markup to add. Rename variables to the target deck's own (`--accent`, `--ink`, `--surface`, `--border`, `--soft`, radius and shadow tokens), and scope any new class so it cannot collide with an existing component.

Use this file when a brief says "take the good things from that other deck". Take from it in this order: from-to rows first (biggest gain), then numbered objectives, then the phase treatments, then week-by-week progression, then the programme timeline grid. A brand asset is never on that list.

---

## 1. From-to transformation rows

**Expresses:** the distance a learner covers — what they arrive able to be trusted with, and what they leave able to be trusted with. A deck full of objectives and session lists still never says this, which is why it is the highest-value borrow.

**Transfers when:** the target has an audience/entry description and a per-track proof statement. Build every "arrives" line from the entry or audience copy already in the document and every "leaves" line from that track's proof or outcome copy. Nothing new is asserted; the two halves are already in the file, just never adjacent.

```css
.xform{display:flex;flex-direction:column;gap:10px;margin:14px 0}
.xrow{display:grid;grid-template-columns:1fr 40px 1fr;background:var(--surface);border:1px solid var(--border);border-radius:8px;overflow:hidden}
.xrow .xcol{padding:13px 15px}
.xrow .xcol.from{background:#F4F1EC}
.xrow .xcol.to{border-left:4px solid var(--accent)}
.xrow .xa{display:flex;align-items:center;justify-content:center;background:var(--ink);color:var(--accent);font-size:17px;font-weight:800}
.xcol .xk{font-size:9.5px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:5px}
.xcol.from .xk{color:var(--soft)}
.xcol.to .xk{color:var(--accent-deep)}
.xcol .xt{font-size:13.5px;font-weight:800;margin-bottom:3px}
.xcol .xs{font-size:12px;color:var(--soft);line-height:1.45}
.xrole{font-size:10px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;background:var(--accent-tint);border:1px solid var(--accent);color:var(--accent-deep);padding:2px 8px;border-radius:4px;display:inline-block;margin-bottom:7px}
@media(max-width:700px){.xrow{grid-template-columns:1fr}.xrow .xa{padding:6px;transform:rotate(90deg)}}
@media print{.xrow{break-inside:avoid}}
```

```html
<div class="xrow">
  <div class="xcol from"><span class="xrole">02 &middot; AI Engineering</span><div class="xk">Arrives</div><div class="xt">Has made a model API call</div><div class="xs">Entry copy taken from the audience line.</div></div>
  <div class="xa">&rarr;</div>
  <div class="xcol to"><div class="xk">Leaves</div><div class="xt">Engineers a governed retrieval and agentic system</div><div class="xs">Outcome copy taken from the proof line.</div></div>
</div>
```

Place it directly after the table that lists the tracks, before any topic-ownership grid: facts first, then the shift, then the detail.

---

## 2. Numbered objective cards

**Expresses:** the objectives as a countable set a reader can scan, instead of a bulleted wall.

**Transfers when:** the track has a flat objective list of four to eight items. Same words, one card per item, number badge carried by the card.

```css
.obj-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:10px 0 4px}
.obj{display:flex;gap:11px;align-items:flex-start;background:var(--surface);border:1px solid var(--border);border-left:4px solid var(--accent);border-radius:8px;padding:11px 14px}
.obj .obj-n{flex:0 0 auto;width:26px;height:26px;border-radius:6px;background:var(--accent);color:#fff;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center}
.obj p{font-size:12.5px;line-height:1.45;font-weight:600;margin:0}
@media(max-width:700px){.obj-grid{grid-template-columns:1fr}}
@media print{.obj{break-inside:avoid}}
```

Convert mechanically rather than retyping: regex the `<ul>` to `<li>` list, enumerate, and emit one card per item, so the objective text cannot drift during the conversion.

---

## 3. Phase rows, mid-point flag, mid-check badge

**Expresses:** where a phase boundary is, and which one is the assessed mid-programme checkpoint.

**Transfers when:** the session table already has phase separator rows. It is a styling and one-class change, not new content.

```css
tr.sub td::before{content:"\25B8  "}
tr.sub.midp td{background:var(--accent-deep)!important;color:#fff}
tr.sub.midp td::before{content:"\25C6  "}
.tag.mid{background:var(--accent-deep);color:#fff;margin-left:6px}
```

Add the `midp` class to the phase row whose label names the mid-point, and the badge to the sessions that carry the checkpoint:

```html
<tr class="sub midp"><td colspan="5">Phase 3 &middot; Mid-point sprint</td></tr>
<td><b>Sprint: ticket to pull request</b><span class="tag mid">Mid-check</span></td>
```

Reuse the target's existing tag/badge classes for the flag. Do not introduce a single-letter badge class: see the collision pitfall in the parent skill.

---

## 4. Brand assets: never a borrow

**Not a pattern.** A logo, wordmark or brand mark belongs to the client. It is part of the frozen design, not a layout mechanic, so it does not transfer between decks and it is not yours to improve.

**The trap.** An embedded logo rendering tight, small or cramped at your zoom level looks like a defect. Swapping it for a stacked text mark fixes the look and drops tens of kilobytes of base64. Every test passes, the page renders cleanly, and the document is now off-brand because the mark you replaced was the approved lockup doing what it was drawn to do. Rendering that surprises you is a question, not an instruction: describe what you see and ask, or leave it.

**If the user rules that the original was correct,** restore it byte-identical from the pre-edit copy, prove it with a string comparison against the source, and do not revisit it on a later pass.

**Only for a deck with no supplied mark at all** (a from-scratch build, never a revision) is a stacked text mark acceptable:

```css
.wordmark{display:inline-flex;flex-direction:column;line-height:1}
.wordmark .mk{font-weight:800;font-size:16px;letter-spacing:-.02em;color:var(--ink)}
.wordmark .sub{font-size:7.5px;letter-spacing:.22em;font-weight:700;color:var(--accent);margin-top:3px;text-transform:uppercase}
.footer .wordmark .mk{color:#fff;font-size:18px}
```

```html
<div class="wordmark" role="img" aria-label="upGrad Enterprise"><span class="mk">upGrad</span><span class="sub">Enterprise</span></div>
```

Invert the `.mk` colour per surface: dark on a light nav, light on a black footer.

---

## 5. Week-by-week progression table

**Expresses:** how a track unfolds week to week, and what evidence exists by the end of each week. A session table ordered by content (phase, topic) cannot show this, and it is what a sponsor actually signs off.

**Transfers when:** the track has a session table with an hours column and an evidence or artefact column, and the weekly cadence is stated somewhere in the deck (so the sessions-per-week split is known, e.g. 3-3-4-3-3-4). Columns: Week | Session numbers | Hours | What the week covers | Evidence by the end of the week. "Covers" joins the session names of that week; "evidence" joins their artefact cells. Nothing new is asserted — both columns are already in the file, just not grouped by time.

**Generate it from the parsed session rows; never retype the numbers.** The only computed values are the week splits and the hour sums, so parse the rows, group, and print per-week and total hours before inserting. Hand-typing a sessions column is how a merged cadence table ends up summing to 18 above a footer reading 20.

```html
<tr><td><b>3</b></td><td class="c">7&ndash;10</td><td class="c">12</td><td>Build a grounded AI feature &middot; Specification-driven development &middot; Sprint: ticket to pull request &middot; Sprint: review and demonstration</td><td>Working grounded feature: capstone input &middot; Specification and test-driven codebase &middot; Working branch and decision log &middot; Merge-ready pull request</td></tr>
<tr class="tot"><td>Total</td><td class="c">20</td><td class="c">60</td><td colspan="2">Six weeks, twenty sessions of three hours. Weeks three and six carry the two Saturday blocks.</td></tr>
```

Reuse the deck's existing table wrapper and total row; no new CSS is needed. Place it after the session table and before the rubric or assessment block.

The total row carries the one structural fact a reader needs and cannot infer: which weeks run long, or that a leadership pathway extends past the practitioner close.

---

## 6. Titled notes for qualifications

**Expresses:** a short qualification that belongs beside a claim rather than in a caveat block.

**Transfers when:** the target already has a note class. Add a label span inside it (`Assumed at entry`, `What we recommend`, `Reading the numbers`) instead of inventing a new callout. One sentence of label, then the qualification in the document's normal note voice.

---

## 7. Programme timeline grid

**Expresses:** the shape of the whole programme in one look — which track runs in which week, how heavy each week is, where the mid-point sits and where each track finishes. The per-track tables answer this for one pathway; nothing else answers it for the programme, which is what a sponsor, a cohort sponsor or a room of learners needs first.

**Transfers when:** two or more tracks share a week clock (or one runs past it) and each track's sessions-per-week split is known. **Build it only after the per-track week tables exist.** The grid is a summary of those, and building it first is how the numbers become hand-typed.

Rows are tracks, columns are weeks, one cell per track per week.

**The rules that make it readable:**

- **One axis does one job.** Colour encodes hours per week and nothing else. Every other meaning — mid-point check, capstone, workshop, closing week — is a word in the cell. The grid then survives black-and-white print and a colourblind reader.
- **Reserve the strongest colour for the heaviest weeks.** If the nine-hour cells are already pink, red stops meaning anything and the reader has to read every number to find the hard weeks. Step the ramp down in warm neutrals and let the peak alone carry the accent.
- **Empty weeks say "not running", not nothing.** A blank cell reads as missing data; two words stop the reader guessing.
- **A column that exists for one track only is legitimate.** Say why in the lede ("Director runs one week longer and closes on its board defence"), not only in a total row nobody reads.
- **Two lines per cell.** What the week is about, then the count and the hours ("3 sessions · 9 h"). The theme words come from that week's session names in the per-track table, so nothing is asserted that the document does not already say.
- **No totals column.** The track table directly below the grid already carries hours per pathway; a second set of totals invites a third number that disagrees.

```css
.tl td{padding:4px;vertical-align:top;border-bottom:1px solid var(--border)}
.tlb{display:block;border-radius:5px;padding:6px 7px;min-height:44px;font-size:10.5px;font-weight:800;line-height:1.22}
.tlb em{display:block;font-style:normal;font-size:8.6px;font-weight:700;color:var(--soft);margin-top:3px}
.tlb.h3{background:#FBF8F4;border:1px solid var(--border)}
.tlb.h6{background:#FDF2EC;border:1px solid #F5E0D4}
.tlb.h9{background:#F2E1D5;border:1px solid #E6CFBF}
.tlb.h12{background:var(--accent);color:#fff;border:1px solid var(--accent-deep)}
.tlb.h12 em{color:rgba(255,255,255,.92)}
.tlb.off{background:#F1EEEA;border:1px dashed #DDD5CB}
.tlb .fl{display:inline-block;font-size:7.8px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding:1px 4px;border-radius:3px;background:rgba(0,0,0,.09);margin-top:3px}
.tlb.h12 .fl{background:rgba(255,255,255,.28);color:#fff}
@media print{.tlb{break-inside:avoid}}
```

```html
<tr><td><div class="tl-name">01 &middot; Full-Stack<em>build in-app</em></div></td>
  <td class="w"><span class="tlb h9">Method &amp; architecture<em>3 sessions &middot; 9 h</em></span></td>
  <td class="w"><span class="tlb h12">Build + sprint<em>4 sessions &middot; 12 h</em><span class="fl">mid-point</span></span></td>
  <td class="w"><span class="tlb off"><em>not running</em></span></td></tr>
```

**Put the colour on the inner span, never on the `<td>`.** A zebra rule (`tr:nth-child(even) td`) outranks any single-class background rule, so a ramp set on the cell is silently stripped from every second row while the page still looks plausible. Set it inside and the ramp cannot be overridden.

**Verify by summing the grid.** Add every cell's hours and compare against the per-learner total the document already states elsewhere (hours across one cohort of each pathway). It is an independent path to the same number, and a mis-grouped week shows up as a clean mismatch instead of a slow surprise in front of a client.

**Write the legend under the grid.** One note line: what a cell is, what the accent colour means, what the flags mean. The grid is the one block a reader will scan before anything else, so it has to explain itself without the rest of the section.

---

## What does not transfer

- **Version-delta badges** (new / enhanced / optional). They only mean something when the audience has seen a previous version. A first-issue deck has no predecessor, so every badge reads as decoration.
- **Per-track journey strips** when the deck already carries a delivery chain diagram plus phase rows. That is the same information three times.
- **Completion or attendance tables** whose thresholds belong to the other client. Copying them invents the target's policy; if the target has no confirmed thresholds, the rubric ladder plus the per-session evidence column is the honest answer.
- **Raised-chip detail cards** replacing a compact label/value list. Same content, more vertical space, more layout risk. Convert only when the brief asks for it.
- **Anything that restyles sections the brief did not name.** A pattern borrow is additive: new blocks get new classes, existing blocks stay byte-identical.

## Verification after a borrow

1. Parse the file; check every table's row cell counts against its header count (colspans included).
2. One computed-style read per new component (font-size, text-transform, break-inside) to catch an inherited rule from a colliding class.
3. Screenshot each new block in place, plus one print-media emulation pass, then reset the emulated media to screen.
4. Re-state the deck's own totals after the change (session counts, hours, learners) to prove the borrow touched no numbers.
