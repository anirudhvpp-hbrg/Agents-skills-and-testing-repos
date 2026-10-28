# Editing marked-up deliverables (HTML decks, client documents)

Depth for the "Marked-up deliverables" section of SKILL.md. The task shape: the user points at a finished
HTML deck, proposal page or exported document and asks for it to read like a person wrote it. The prose is
scattered across dozens of elements; the data tables must come out intact.

## 1. Inventory before rewriting

Read the whole file once, then list the prose blocks by class rather than reading again and guessing. One pass
over the line list beats re-reading a 700-line file:

```python
import re
lines = open(path, encoding="utf-8").read().split("\n")
prose = re.compile(r'class="(lede|note|planrule|hero-promise|summary)"|<div class="rd">|class="tv">|class="objs"')
for i, l in enumerate(lines, 1):
    if prose.search(l):
        print(i, l[:600])
```

Adjust the class names to the document; the point is to get a numbered list you can rewrite against and edit
line by line. Also list every instance of the punctuation you plan to sweep, with surrounding context, so you
classify them before touching one.

## 2. What is prose and what is furniture

| Fair game | Leave alone |
|---|---|
| Ledes, intro paragraphs | Table cells holding dates, counts, hours, prices |
| Callout notes and caveats | Column headers and their abbreviations |
| Card body copy | Session codes, IDs, SKUs |
| Rubric rung descriptions | One-word verdicts used as labels |
| Objective bullets | Nav labels, chip labels, section eyebrows |
| "Stated outcome" / exec-summary boxes | Page titles using an em dash as a separator |
| Proof and evidence descriptions | Empty-cell markers (`&mdash;`, `n/a`, `-`) |

Objective bullet lists are the highest-yield block: they usually all share one shape ("Verb: noun, noun,
noun"), and varying four of six into real clauses does more for the read than any single paragraph rewrite.
Stated-outcome boxes are the second: they are where "capable of independently discovering, framing,
designing, validating and presenting…" lives, and it says nothing a reader can act on.

## 3. Apply, do not hand-edit 50 times

Build a list of `(old, new)` pairs with the old string copied exactly from the file, including HTML entities.
Run `scripts/apply_rewrites.py`; it asserts each pair's match count, backs up the original, and refuses the
whole batch if one target has drifted. Then handle repeating labels (session titles, table sub-headers) with a
scoped regex rule in the same spec, e.g.

```json
"regex": [["<b>([^<>]{2,60}?) &mdash; ([^<>]{2,60}?)</b>", "<b>\\1: \\2</b>"]]
```

That converts "Clinic — diagnosis" to "Clinic: diagnosis" across 29 cells without touching the em dashes that
mean something else.

## 4. Verify, in this order

1. **Structure.** Feed the file to `html.parser.HTMLParser` and confirm the tag stack closes and no mismatched
   end tags appear. A rewrite that ate a quote character will show up here.
2. **Counts.** Recount the swept punctuation and confirm every survivor is a case you decided to keep. Report
   the before and after numbers.
3. **Render.** Open the file in the browser, screenshot, and click each tab or nav item. Layout regressions and
   leftover fragments (`">` where an image was removed) are invisible to a text diff and obvious on screen.
4. **Content spot-check.** Read one rewritten pane's key box back out of the live DOM
   (`document.querySelector('#pane-x .answer').innerText`) to prove the browser shows the new text.
5. **Arithmetic.** Recompute any totals the document states from their components and state that they hold, or
   where they do not.

## 5. How to report it

The user wants the edits and the judgement, not a change log of 46 items:

1. Path rewritten, path of the backup, one line on verification actually performed.
2. The tells that were present, grouped, with counts ("56 em dashes, 29 of them in session titles").
3. The handful of before/after rewrites that show the standard, chosen where the original was worst.
4. What you deliberately left alone, and why each survivor is correct.
5. Every contradiction or defect you found and did not fix, with both values.

A defect found in passing (a summary card that disagrees with the body, a duplicated table with conflicting
dates) is worth more to the user than the prose pass itself. Flag it, do not quietly repair it, and do not
guess which table is authoritative.
