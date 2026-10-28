# Rewriting a Legacy Note Into the Standard

A rewrite takes a note that predates the standard and turns it into a self-sustaining knowledge note **without
losing or inventing a single fact**. Writing a new note uses the scaffolder (`scripts/new_note.py`); rewriting
existing ones uses this procedure and its fidelity gate.

## The target shape

```
1. Verdict                  what the note establishes, one paragraph
2. Context and definitions  the situation, then Term | Plain definition | Concrete example | Why it matters here
3. How it works             mechanism step by step; one declared relation to another section
4. Worked example           one instance end to end; constructed figures labelled and round
5. Claims and evidence      Claim | What supports it | Label | What would test it
6. What is uncertain        Item | Why it matters | Probe that would settle it
7. How to apply it          IF <condition> THEN <action> BECAUSE <mechanism>, at least three
Appendix: Sources           class and count, standing, access limits, what was withheld and why
```

The original's substance stays. What gets added is structure, definitions, labels, examples and honest gaps — never
new facts.

## Procedure

1. **Back up the originals first.** Copy every target into `<kb>/Support Folders/_pre-rewrite/` keeping its relative
   path, before touching one. The backup is what makes a rewrite reversible; the index must skip that folder, or it
   will count every note twice.
2. **Write one exemplar to completion** and pass both gates on it before any bulk work. The exemplar fixes shape,
   tone and granularity for everything after it, including work done by subagents.
3. **Rewrite in place, one note at a time.** Substance first, filename second: a file can be renamed safely because a
   note's identity is its `**Note id:**` line and the register and every sealed token bind to that id, not to the
   filename. What orphans a register is changing the id line, or leaving a note without one — so any note that
   carries sealed references holds its id line, and any tool matching registers to notes matches on that line.
4. **Verify with `scripts/rewrite_check.py <original> <rewrite>`** before looking at anything else. It fails on a
   lost number, an introduced number, a leftover block quote, an identity leak, or thinning below 60% of original
   size, and it runs the audit alongside.
5. **Then run the audit** and fix every failing gate in the note.
6. **Regenerate the index** (`kb_index.py`) and **log an observation** about what the batch taught you.

## What the fidelity classifier counts as loss, and what it deliberately ignores

The checker normalises before comparing numbers, because a rewrite under the share-ready standard is *supposed* to
remove locators:

| Removed by normalisation | Why it is not a loss |
|---|---|
| ISO dates and month-day phrases | The standard forbids locators in the body; the date belongs in the register |
| Numbered headings (`1.1`, `2.3`) | Section numbers are structure, not substance |
| Digit runs of 13+ characters | Post ids, hashes, session ids — identity |
| Integers ≤ 12 and years | Structural counts and dates, not claims |
| Anything inside a section headed worked example / constructed / illustrative, or inside a ```example fence | Constructed numbers are allowed by rule, so they are exempt from both the loss and the invention check |

Everything else counts. A number that disappears is a fact you dropped; a number that appears is a fact you
invented. Both fail.

## Identity during a rewrite

Absolute paths, URLs, file names with extensions and client or vendor names come out of the prose. Replace them with
a description by role ("the browser profile directory", "the commissioning enterprise") and register the exact
string, then cite the sealed token:

```bash
python scripts/source_register.py init "<file stem>" --title "<short title>"
python scripts/source_register.py add "<stem>" --ref "<path or url>" --standing P|S|U \
        --name "<what it is>" --what "<what it supported>" --sensitive "<why it must not travel>"
python scripts/source_register.py tokens "<stem>"     # paste the {{P:XXXXXXXX}} it prints
```

A register already exists for a note id: `init` refuses to overwrite it, which is the correct behaviour — use the
existing token rather than starting a second register.

## The write guard, and how to get past it

`write_file` refuses to overwrite a file that was only partially read, or that changed on disk since it was read. On
a rewrite that is the normal case, not an error. Write the finished text to `cache/scratch/<name>.md` and copy it
over with `cp`. Do not fight the guard, and do not re-read a 70 KB note just to satisfy it.

## Delegating a rewrite batch

A rewrite of twenty notes is a delegation job, and delegation has one failure mode: a child's summary is a
self-report.

- Give each child the exemplar path, its exact file list, the target spine, the hard rules, the depth floors with
  their numbers (§8.2 of the skill), and the three verification commands with an explicit acceptance line ("no loss,
  no invention, no quotation, no identity leak, no thinning; audit passes; depth check ok"). A brief that names only
  the format produces a structurally correct, thin note — the child optimises for the gate list it was given.
- Split by family, not by count: notes that share a domain share the definitions and the pitfalls.
- When results come back, **re-run `rewrite_check.py` and the auditor yourself on every file.** Accepting "done"
  without the two outputs is how an invented figure reaches the knowledge base.
- Treat any discrepancy between the child's report and your run as a failure of the rewrite, never of the checker.

## Failure table

| Failure | Symptom | Fix |
|---|---|---|
| Thinning | The rewrite is shorter and smoother than the original | Restore the dropped mechanism; the depth floor is a floor, not a target |
| Quotation leftovers | Block quotes survive because they read well | Paraphrase; the standard forbids quoted source text in the body |
| Invented numbers | A clean-looking example introduces figures nobody measured | Mark the section constructed and use round numbers, or delete the figure |
| Identity in item names | An inventory appendix legitimately lists item labels that carry file extensions | Keep the rows, state in the appendix that these are item labels, and report the exception rather than hiding it |
| Two registers for one note | A second `init` under a slightly different stem | One note id, one register; reuse the existing token |
| Retrofit by brute force | All legacy notes rewritten to raise a pass rate | Triage instead: freeze pre-doctrine notes as archive, rewrite the ones in use, and say which is which |
| Structure without depth | The rewrite passes all six gates at 1.2–1.5× the original, with headings and tables over the same thin argument | Run `depth_check.py`, not the auditor alone; add the missing floor rows (definition, failure table, prose paragraph, worked example) rather than more sections |
