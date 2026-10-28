# Rebuilding an approved curriculum or TOC into the next version

Use when a client has reviewed a curriculum, TOC or programme design and sent a business response
that changes hours, pathways, baseline or delivery model. The deliverable is the next version of
the same document, not a new one and not an analysis of their mail.

## 1. Anchor on the file they hold

Their feedback is a delta against a specific file. Read that file's session tables before planning.
Typical locations: `Downloads\Mitra Artifacts\<Client>\`, or the sent-designs tree
(`...\PWC Design\Sent Designs\<v> Coverage\<Practice>\`). A recursive search across the Dropbox
root will hit the timeout; search the named folders.

Record, before writing anything:

- session-level totals per pathway (sessions, hours, type mix), recomputed rather than trusted
- which pathways their response keeps, replaces or rejects
- the baseline document they told you to build on
- the delivery model they asked for (slot lengths, which formats fit which slot)

## 2. Dump the source tables to text

```python
import re, html

def tables(path):
    t = open(path, encoding='utf-8', errors='replace').read()
    out = []
    for m in re.finditer(r'<table[^>]*>(.*?)</table>', t, re.S):
        rows = []
        for tr in re.finditer(r'<tr[^>]*>(.*?)</tr>', m.group(1), re.S):
            cells = []
            for td in re.finditer(r'<t([hd])[^>]*>(.*?)</t\1>', tr.group(1), re.S):
                c = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', td.group(2)))).strip()
                cells.append(c)
            if cells:
                rows.append(cells)
        if rows:
            out.append(rows)
    return out
```

Write each table to a text file with a `===== TABLE n (R rows, C cols) =====` header, then read
it selectively. Coverage and evidence cells are carried across **verbatim**; new prose only where
the content genuinely changed. Retyping 150 cells is how hour totals drift.

Pitfall that costs an hour: that header contains a second `=====`, so splitting the block on the
delimiter keeps only the header line. Strip it with `re.sub(r'^\s*\d+ rows, \d+ cols\)\s*=====\s*', '', block)`
and split rows on newlines.

## 3. Type every session from its code prefix

| Code pattern | Type | Length |
|---|---|---|
| `S0`, zero hours | kickoff (not counted in session totals) | — |
| `CS<n>` | case | 4 h |
| `C<n>` | capstone | 4 h |
| `R<n>` | reflection | 1 h |
| `H<n>` | hackathon | 6 h |
| anything else | masterclass at 1.5 h, deep dive at 3 h | by length |

Duration alone is wrong: it turns every capstone into a case and turns a code such as `RA1`
(an architecture playbook) into a reflection. Renumber per type in order of appearance so the
client-facing table has no gaps, and exclude the zero-hour kickoff from counts, hour sums and the
session-type mix.

## 4. Marks

Three marks, applied to every session:

- **Retained** — carried from the source, no content change.
- **Refreshed** — kept, with the change named in six words or fewer ("step-level agent evaluation",
  "EU AI Act and DPDP as they stand").
- **New** — authored for this pathway.

A refresh claim with no named delta is exactly what the next client review attacks. State the
legend in the overview so the client reads the table correctly.

## 5. Sections a rebuild needs in the overview

1. Verdict line: what this document is and what it is not ("this is not the previous version edited").
2. **Their feedback, point by point** — a three-column table: what they asked for / what this document does / where to check it. This is the section the reviewer reads first.
3. Programme snapshot: pathway, who it is for, sessions, hours, long-format hours, primary proof.
4. From-to rows: arrives able to / leaves able to, one per pathway.
5. Role boundaries: which role family routes to which pathway.
6. Delivery model: session type, length, slot, and why the split falls there; plus the Saturday cost per pathway, as designed and if a third of deep dives split into weekday halves.
7. What completion shows and does not show.
8. **Positions taken** — each design call you made, with its reason, and the ones deliberately left to the client.
9. Change log against the version they hold.
10. Totals, with the arithmetic visible.

## 6. Depth parity with a named reference

When the ask is “like `<file>`, same depth and context”, the reference's section skeleton is the
specification. Dump it before planning anything:

```
grep -o '<h[123][^>]*>[^<]*' <reference.html> | sed 's/<h[123][^>]*>//'
```

A rebuild that carries the session tables but drops the reference's argumentation reads thinner
than the file it replaces, even when every number is correct. The EB four-track file is the bar for
PwC curriculum documents, and its skeleton is:

1. Hero: what the programme is, in the client's terms.
2. Per-track one-line journey (“Full-Stack — build AI-augmented applications to agreed readiness
   criteria”), attached to the track heading as a muted span inside the `h2`, not a summary card.
3. How each competency moves: arrives able to / leaves able to, one row per pathway.
4. Role boundaries: what each role owns in one sentence, plus the argument that the tracks share
   topics and differ in the verb — implement, engineer, operate, build the layer beneath, decide,
   fund and answer for.
5. Shared-topic matrix: topic × pathway, each cell naming that pathway's ownership.
6. The numbers table: sessions, hours, long-format hours, primary proof.
7. Capability we assess: pathway / capability demonstrated / how it is evidenced / rubric bar.
8. Per track: session table (# / session / hours / coverage / lab-activity evidence / mark), total
   row, then the assessment-component table and the rubric ladder.

Rules that make it work:

- The matrix is the document's test, so say so under it: if a session drifts into another column's
  verb, it is in the wrong pathway. Reviewers use exactly that test.
- Extending the reference from four pathways to six doubles the matrix's column count. Give the
  matrix a scoped `.ts.mx` class (12.5 px cells, 10 px headers, tight padding, top alignment);
  never solve it by editing the shared table style.
- Keep the reference's ordering. A reviewer who knows the earlier file navigates by position, and
  reordering sections reads as a different document rather than a deeper one.
- Depth is artefacts plus prose, not page count: the same section list at the same altitude, with
  the numbers recomputed for the new structure.

## 7. Arithmetic and verification

Compute in the generator: per-pathway hours, session counts, type mix, long-format hours, and
Saturday counts (`long-format hours / 6`, and again after moving a third of deep-dive hours into
weekday halves). Present derived counts rounded; print the precise value only if asked.

Then run `scripts/verify_html_toc.py`, which checks tag balance, per-pane hour sums against the
stated total and the KPI, mark counts and banned tokens. Two known traps it handles:

- the Total row cell also matches `<td class="c">N h</td>`, so a naive sum doubles the track
- a pane split on `id="pane-` runs to the next pane, so every pathway must be checked separately

## 8. Client hygiene before it leaves

- No headcount, cohort count or delivery-instance figure unless a primary source exists.
- No start date, calendar or week-by-week plan when the client said the timeline comes after content lock; a version date is fine.
- Tool names only where the client has confirmed them; otherwise name the tool type (agentic IDE, command-line coding agent, model gateway).
- No internal source-file notes ("three sessions in the EB file", "eleven IDs were skipped"). State the outcome of the fix, never the defect it repaired.
- Ship the HTML only, date-prefixed, in the client folder under `Downloads\Mitra Artifacts\<Client>\`. A PDF only when Anirudh asks for one in that turn.
