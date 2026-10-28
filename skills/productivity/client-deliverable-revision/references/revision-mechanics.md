# Revision Mechanics

How to read, mutate and verify a large single-file document without damaging it.

## 1. Reading a single-file HTML that has no useful line breaks

`wc -c` and `wc -l` first. A ~150KB file with ~165 lines means the CSS is one declaration per line and each section is a single enormous line. Line-oriented readers truncate long lines (roughly 2,000 characters), so you will read a section's opening and silently miss its second half.

Split into per-section temp files with the embedded assets stripped:

```python
import re, os
s = open(SRC, encoding="utf-8").read()
body = s[s.index("<body>"):]
body = re.sub(r'(src=")(data:image/[^;]+;base64,[^"]+)(")', r'\1[IMG]\3', body)
os.makedirs(tmp, exist_ok=True)
for i, sec in enumerate(re.split(r'(?=<section )', body), 1):
    open(os.path.join(tmp, "part%02d.html" % i), "w", encoding="utf-8").write(sec)
```

Read a section with its tags on separate lines instead of one blob:

```bash
sed 's/></>\n</g' part07.html
```

That one substitution is enough to read — and to copy exact anchors from — otherwise unreadable markup. Never copy anchors from a rendered or pretty-printed view; copy them from the source string.

## 1b. Which copy is the version of record

The same document usually sits in three or four places under an identical filename — the delivery folder, Downloads, a cloud export, a copy the user mailed. Sizes and contents diverge, and the newest mtime in a working folder means only that someone edited it there, not that the client holds it.

Settle identity before analysing anything:

```bash
sha256sum "$A" "$B"; ls -la "$A" "$B"
```

Two hashes means two documents. Extract the visible text from each and read the diff:

```python
import re, html, difflib
def vis(p):
    s = open(p, encoding="utf-8", errors="replace").read()
    s = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', s)
    t = re.sub(r'(?is)<br\s*/?>', '\n', s)
    t = re.sub(r'(?is)</(p|div|tr|h[1-6]|li|section|table)>', '\n', t)
    t = re.sub(r'(?is)</t[dh]>', ' | ', t)
    t = re.sub(r'(?s)<[^>]+>', ' ', t)
    t = html.unescape(t)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'[ \t]*\n[ \t]*', '\n', t)
    return re.sub(r'\n{2,}', '\n', t).strip().split('\n')

print("\n".join(difflib.unified_diff(vis(WORKING), vis(USER_COPY), lineterm="", n=1)))
```

Read the diff for four things before reasoning, because each one silently invalidates a different piece of analysis while the prose around it reads identical:

- **Rule count and rule numbering** — a rule set that went from eight to seven renumbers every citation you were about to make.
- **Whether a named platform or component still exists** — a practice tool removed from the platforms table kills any proposal that routes repetition through it.
- **The block structure of every session you intend to re-cut** — a folded opening, a merged exercise; sum the actual blocks, never a remembered shape.
- **Whether version, date or prepared-for tokens exist at all** — their removal is a decision, and the revision should not reverse it.

State the settled identity in the deliverable header — path, `sha256`, bytes — and name the superseded copy explicitly so a later pass does not pick it up again.

## 2. The assertion-based edit runner

One script, one edit set, applied only if every anchor matches exactly the count you declared:

```python
EDITS = []
def E(old, new, tag, n=1): EDITS.append((old, new, n, tag))

E('<th>This version (8 Oct)</th>', '<th>This version (19 Oct)</th>', 's1-thead')
E('Week 1 &middot; 16&ndash;20 Nov &middot; ', 'Week 1 &middot; ', 'session-tables', n=4)  # one per track table
# whole-block removal: slice the exact source span, then assert it like any other edit
i = s.index('<div class="pane" id="pane-run">'); j = s.index('<footer class="footer">')
E(s[i:j], '', 'remove-panes')

fails = [(tag, s.count(old), n) for old, _, n, tag in EDITS if s.count(old) != n]
if fails:
    for f in fails: print("match problem (tag, found, expected):", f)
    raise SystemExit(1)
for old, new, n, tag in EDITS:
    s = s.replace(old, new)
```

Counts are taken on the untouched source, so a repeated string that also appears inside a block you are deleting is counted too (a pass-standard paragraph in three track rubrics plus one in a removed proof section is n=4).

Rules that make this safe:

- Anchor on text, not on position. Never use line numbers or offsets; the file is one line per section.
- Include a unique prefix when a phrase repeats across sections (`Week 6</td><td>...` rather than `Week of 7 Dec`).
- Order edits so a *new* string cannot be mistaken for a later *old* string; prefix-anchoring makes this a non-issue.
- Keep the runner in the scratch directory and re-run it from the untouched source when the edit set changes — never patch the output file twice for the same area, or the audit trail is lost.
- The dry-run is the review step. If a tag fails, the anchor is wrong or the document changed under you; fix the anchor or declare the true count after checking where each hit sits, never soften the assertion to `count() >= 1`.
- After applying, re-strip the visible text and regex-sweep for what must be gone (removed section names, month and weekday tokens), then check tag balance and that every remaining nav tab activates a pane with text in it.

Two counters lie if you take them naively, and both failures look like a real defect:

- **`<th` also matches `<thead`.** A clean file reports 91 header opens against 69 closes purely from the 22 table heads. Match `<th[\s>]` (or count `<th>` and `<th ` separately) and recount before you believe the mismatch; the same applies to `<td` against nothing else, `<tr` against `<tr class>` (fine, `<tr` is a prefix of `<tr` only), and any tag whose longer form starts with the shorter one.
- **`len(s)` counts characters, not bytes.** A UTF-8 document carrying em dashes and typographic quotes makes a 2,468-byte insertion report as 2,440 characters, and the arithmetic no longer reconciles with `ls -la`. Print `len(s.encode())` on both sides and quote the byte figure. That figure is still wrong when you wrote the file through Python text mode on Windows: every `\n` becomes `\r\n` on write, so a document with 1,600 newlines lands about 1,600 bytes larger than the string you measured, and the change log ships a number that disagrees with the file. Take the delivered byte count from the file itself (`os.path.getsize(path)`), not from the string in memory.

**Rewriting your own note or change log is a separate write path from the document.** A write over an existing file is refused when the last read of it was paginated — that refusal is a guard, not a permissions or path problem, and retrying the same call loops. Read the file once in a single unpaginated call before rewriting it, or write the next version under a new name and say in one line which one supersedes. Mechanical fix-ups to an existing file (a character sweep, a section swap) go through a targeted replace, not a full rewrite.

## 2b. Rewriting session rows as data (coverage, mode, evidence)

When many session rows change at once, do not hand-edit cells. Parse the rows per pane, keep the new content as a dict keyed by pane and session code, and rebuild each row:

```python
# C[pane][code] = (mode_label, [(minutes or None, text), ...], new_evidence or None)
pat = re.compile(r'<tr><td class="c">' + re.escape(code) + r'</td><td class="c">([^<]*)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>')
hrs, title, oldcov, oldev = pat.findall(seg)[0]          # assert exactly one row
tot = sum(m for m, _ in cov if m) or sum(int(n) for _, t in cov for n in re.findall(r'(\d+) min\b', t))
assert tot == {'1 h':60,'1.5 h':90,'3 h':180,'6 h':360}[hrs]   # skip self-directed rows
newcov = '<br>'.join(('<b>%d min</b> · %s' % (m, t)) if m else t for m, t in cov)
```

- Scope the parse by pane (slice between `id="pane-..."` markers), because session codes repeat across tracks.
- Use `min\b` when summing minutes from prose lines, or "10 minutes each" is counted as a segment.
- Keep the trailing library/evidence `<div>` and swap only the evidence text before it; then replace the old evidence text across the same pane, because the week-by-week table repeats it verbatim and goes stale otherwise.
- Afterwards grep the old phrases ("one work product per station", "unblocked", the old mode labels) to prove zero remain, and screenshot one rewritten table to confirm the stacked lines do not overflow.

## 2c. Removing a numbered section from a linear document

A tabbed deck hides a section inside a pane; a linear document exposes it as a numeral in a sequence, so the cut is four operations and only the first is the deletion:

```python
a = out.find('<section class="sec sec-alt" id="s12">')
b = out.find('<section ', a + 10)
block = out[a:b]
assert block.count("<section") == 1 and block.count("</section>") == 1   # one clean block, not two
out = out[:a] + out[b:]
```

Then renumber the survivors inside their own span, keeping every `id` as it was:

```python
def fix(sec_id, old, new):
    i = out.rfind('<section class="', 0, out.find('id="%s">' % sec_id))
    j = out.find("</section>", i)
    chunk = out[i:j]
    assert chunk.count(old) == 1
    out = out[:i] + chunk.replace(old, new) + out[j:]

fix("s13", '<section class="sec" id="s13">', '<section class="sec sec-alt" id="s13">')
fix("s13", "<b>13</b>", "<b>12</b>")
```

- **Renumber the displayed numeral, never the id.** `id="s13"` showing a visible `12` is the correct end state: every `href="#s13"` keeps resolving and the reader sees no gap. Rewriting the ids to match is a second, larger edit for zero visible gain, and it breaks any link into the document from outside.
- **Scope the numeral swap to the section's own span** with `rfind` on `<section class="`. A bare `<b>13</b>` also matches a numbered card, step or rule elsewhere in the file.
- **Check the band parity, do not assume the cut broke it.** These documents paint `sec` and `sec-alt` alternately by position, so deleting a section flips the parity of everything after it — which either breaks the stripe or restores it, depending on which class the deleted section carried. Read the classes of the two sections that now meet and swap only when they match. A deletion at the head of the document usually leaves the alternation already correct; swapping class names there introduces a diff nobody asked for, and the next reviewer spends the round hunting a change that is not in the change log.
- **Grep the survivors for the removed section's vocabulary** (its heading, its table column names, any named product or profile). Zero hits, or you have orphaned a cross-reference the reader cannot resolve.
- **Cut an arbitrary block by matching its tag, not by slicing to the next landmark.** Cards, tables, notes and card-rows have no landmark to slice to, and an off-by-one closes the wrong level while the page still renders. Walk the element to its own close tag:

```python
def match_close(s, start, tag):
    depth = 0
    for m in re.finditer(rf"<{tag}\b|</{tag}>", s[start:]):
        depth += 1 if m.group(0).startswith(f"<{tag}") else -1
        if depth == 0:
            return start + m.end()
    return -1

# anchor at the element's OWN start tag: rfind() from a marker inside it
# returns the enclosing container, and you delete the whole row instead of one card
j = i if s.startswith(f"<{tag}", i) else s.rfind(f"<{tag}", 0, i)
e = match_close(s, j, tag); assert e != -1
assert (e - j) < CEILING, "cut larger than the block you meant"
```

  The size ceiling is the assertion that catches the enclosing-container mistake: a four-card row removed by its parent is still balanced HTML, it just takes three siblings with it. Re-check tag balance after every cut, not once at the end, so a wrong span is attributable to the cut that made it.
- **An identifier the block defined outlives the block, and may already mean something else.** A variant table that named its options `A2` and `A3` sat in a document whose session codes were also `A2` and `A3`; deleting the table left two sentences reading "1.5 hours in variants A2 and A3", which now read as a claim about sessions. After any deletion, regex every code, variant name, label and numbered set the block introduced, rewrite each survivor to state the fact directly rather than by reference, and check the name is not already carrying a second meaning elsewhere in the document.
- **The removal appears in no change marker**, because the element that would carry it is gone. Give it its own change-log row with the owner's instruction as the reason, and decide in one line whether the covering mail discloses it — silence is fine, a claim that contradicts it is not.
- Re-check what the deleted section was uniquely holding. A platform table, a faculty roster or a confidentiality note often lives only there; if a survivor still answers the same question, quote its qualifier to prove the claim was not left stranded, and if nothing does, say so rather than restoring copy nobody asked for.

## 2d. Recounting sessions and hours from the module tables

Stated counts ("18 sessions", "across 21 sessions", "ten sessions") drift from the rows; derive them instead. For tables whose Duration cell reads `3h`, `1.5h` or `2 × 3h`, under a group label:

```python
for g, tb in re.findall(r'<div class="grouplabel[^"]*">(.*?)</div>\s*<div class="tw"><div class="ts"><table>(.*?)</table>', sec, re.S):
    rows = re.findall(r'<tr><td><b>(\w+)</b></td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td>', tb)
    tot = n = 0
    for code, _, shape, d in rows:
        m = re.match(r'(\d+) × ([\d.]+)h', html.unescape(d))
        tot += float(m[1]) * float(m[2]) if m else float(html.unescape(d).rstrip('h'))
        n += int(m[1]) if m else 1
    print(html.unescape(g), 'sessions', n, 'hours', tot)
```

Compare each figure with the group label, the totals note, the level cards and the diagram labels, and treat every mismatch as an edit site. A session that belongs to some tracks only (a masterclass inside a shared-core table) is counted into those tracks by hand and stated in the totals note.

## 3. Browser and print verification

The audit script covers statics. These cover what the client will actually see.

```python
# open the file, then measure
new_tab("file:///C:/path/to/Revised.html"); wait_for_load()
# no horizontal overflow at desktop width
js("JSON.stringify({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth})")
# and at phone width
cdp('Emulation.setDeviceMetricsOverride', width=390, height=800, deviceScaleFactor=1, mobile=True)
cdp('Emulation.clearDeviceMetricsOverride')
# and under print media, where tables re-flow to a different width
cdp('Emulation.setEmulatedMedia', media='print')
js("Array.from(document.querySelectorAll('.ts')).filter(e=>e.scrollWidth>e.clientWidth+2).length")
cdp('Emulation.setEmulatedMedia', media='')
```

When 390 overflows, find the culprit with a scoped query over likely candidates — `document.querySelectorAll('.grouplabel,.planrule,.note,.chip,.nav-tag,h2,h3,table,svg')` filtered on `getBoundingClientRect().right > 391` — and compare the source file's `scrollWidth` at the same width to tell your regression from an inherited one. A `body *` sweep with layout reads on a page carrying large base64 images can stall the evaluate long enough to wedge the tab; if that happens, open the file again with `new_tab()` rather than navigating the wedged tab.

Print page count, as evidence the document is still a sane length:

```python
import base64
cdp('Page.enable')
r = cdp('Page.printToPDF', printBackground=True, preferCSSPageSize=True,
        marginTop=0, marginBottom=0, marginLeft=0, marginRight=0)
open(pdf, 'wb').write(base64.b64decode(r['data']))
```

Then `pdf.count(b'/Type /Page') - pdf.count(b'/Type /Pages')` gives the page count.

**A page count says nothing about content.** The PDF can be a sane length and still have whole sections blank. The usual cause is scroll-reveal CSS: `.reveal{opacity:0}` lifted only by `IntersectionObserver` never fires in print layout, so every block below the fold prints empty. Compare words instead of guessing:

```bash
pdftotext -layout out.pdf out.txt && wc -w out.txt
```

```python
js("document.body.innerText.split(/\\s+/).filter(Boolean).length")   # the DOM's own count
```

In a tabbed deck the screen DOM count covers only the active pane; compare the PDF against the count taken under `Emulation.setEmulatedMedia(media='print')`, where print CSS shows every pane.

A gap of more than a few percent is content loss — name the missing sections before delivering, never ship the PDF. Fix in the source by adding `.reveal{opacity:1!important;transform:none!important}` inside `@media print` (the `prefers-reduced-motion` block usually already carries that rule; print does not inherit it), then re-run both counts to prove the gap closed.

**Render once with scripts disabled.** Content injected by script into an empty container (`$('#objGrid').innerHTML = ...`) is absent for anything that renders the file without JS — mail previews, some PDF converters, locked-down browsers. Reload with `cdp('Emulation.setScriptExecutionDisabled', value=True)` and count the elements that must exist; if the numbers drop to zero, the substance needs to be static markup with JS kept for interaction only.

**Screenshot pitfall:** pages that declare `html{scroll-behavior:smooth}` ignore `scrollIntoView` for an immediate capture — you get the old viewport and think the section is unchanged. Scroll instantly and wait:

```python
y = js("(()=>{const e=document.getElementById('s9');const r=e.getBoundingClientRect();return Math.round(r.top+window.scrollY);})()")
js("window.scrollTo({top:%d,behavior:'instant'})" % y); time.sleep(0.8)
```

Screenshots overwrite the same temp path on some harnesses, so capture one section per call and inspect it before moving on.

**`innerText` is post-CSS, so a visible-text lookup misses on styled-caps labels.** The house docs uppercase eyebrows and table heads through `text-transform`, and `innerText` returns the transformed string: a search for `'Client questions'` against `.eyeb-num` finds nothing while the page plainly shows it, and the scroll then lands at the top of the document looking like a layout bug. Match case-insensitively (`x.innerText.toLowerCase().includes('client questions')`) or read `textContent`, and treat a `null`/`undefined` hit as a selector problem before concluding the section is missing.

**Text hygiene belongs on `innerText`, never on your tag-stripped dump.** Substituting a space for every tag to extract visible text inserts that space at every element boundary, so the dump reports hundreds of "space before punctuation" and double-space hits on a document that renders clean — 136 of them on a file whose rendered text had none. Run the punctuation, double-space and repeated-word sweep against `document.body.innerText`; keep the stripped dump for reading, locating anchors and comparing against another copy, and never for typographic judgement. The same asymmetry runs the other way for repeated words: CSS values (`1fr 1fr`, `0 0`) sit in the stylesheet and match the pattern in the raw file only.

**A PDF cannot be screenshotted, so verify print appearance through the document.** Chrome's built-in viewer paints on a layer the capture call does not see: you get a blank frame, not a broken file, and it is easy to misread that as a broken export. Emulate print media and read the computed style of the thing you added instead — that is the same CSS the `printToPDF` call resolved:

```python
cdp('Emulation.setEmulatedMedia', media='print')
js("(()=>{const c=getComputedStyle(document.querySelector('.tag.nw'));return [c.borderRadius,c.backgroundColor,c.color,c.fontSize,c.fontWeight].join(' | ');})()")
cdp('Emulation.setEmulatedMedia', media='screen')   # reset, or the tab stays in print mode
```

A filled pill reads back as its resolved colour (`rgb(255, 37, 0)`), which answers "will the marker print filled" without rendering the PDF at all. Do not pair print-media emulation with a screenshot: the compositor can stall on it and the capture times out while the document is still fine. Text-level PDF checks are equally unreliable here — an embedded subset font encodes glyphs, so searching decompressed streams for a literal word returns zero on a perfectly good file. Use `pdftotext` when you need text out of the PDF, and the page count plus the DOM/print word-count comparison when you need coverage.

**Marker completeness is a count, not an impression.** Declare the expected number of change markers before the build, assert `s.count('class="tag nw"')` after it, and report that number next to the byte and row deltas. A revision that promises "every change is marked" is falsified by one unmarked ripple fix, and the count is the only cheap proof that it is not there.

## 4. Pre-delivery checklist

- [ ] Audit script: all hard checks pass (CSS, assets, tags, anchors, stale terms).
- [ ] Structural deltas explained — every added row or note is one the brief asked for.
- [ ] Full visible text read once end to end after the last edit.
- [ ] No stale version string, no expired date presented as pending, no orphaned mechanism name.
- [ ] Desktop, mobile and print widths: no horizontal overflow.
- [ ] Print page count sane relative to the source.
- [ ] Printed-PDF word count within a few percent of the DOM word count — no section printing blank.
- [ ] Content still present with scripts disabled, if the document injects any section by script.
- [ ] Output written under the specified filename; source untouched.
- [ ] Change log rows match the areas actually changed.
