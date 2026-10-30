---
name: benchmark-report-audit
description: "Use when saved score reports must be audited before their numbers are trusted."
version: 0.1.0
author: Mitra Hermes
license: MIT
metadata:
  hermes:
    tags: [Benchmark Audit, Evaluation, Evidence, Data Integrity, Notes]
---

# Auditing a Folder of Saved Score Reports

A folder of evaluation output is evidence about a harness more often than it is evidence about a model, and the summary fields in those files are usually wrong. This skill recomputes every figure from the rows before a claim is made, shapes the result into one or two notes, seals the source identity, and disposes of the folder only after the note is filed. It does not run evaluations, it does not fix the harness, and it invents no metric it did not measure; the probe script is stdlib only.

## When to Use

- "Write notes on this lab-reports folder" / "these eval results" / "this benchmark output".
- "Which model is better" backed by a saved JSON rather than a fresh run.
- "Audit these reports", "the numbers look wrong", "these WERs can't be right".
- A sorting queue hands you a folder of result files and asks for a note, then a move.
- Any folder holding `*.json` with a `rows` list or a `{reference: hypothesis}` map.

## Prerequisites

- `skill_view(name="eichan")` loaded. It owns note format, gates and the knowledge base layout; this skill only owns the audit path into it.
- Python 3.11+ on PATH. The probe uses the standard library only.
- The eichan scripts, invoked through the `terminal` tool:
  `EC=C:/Users/aniru/Documents/MitraData/MitraHermesAgent/skills/note-taking/eichan/scripts`
- The knowledge base root, also defined once per session:
  `KB="C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/0.  AP Knowledge Base"` (two spaces after `0.`)
- `highway` on PATH for the move, and `C:/MITRA/vault/keys/sources.key` for the sealed registers.
- Read access to the folder. Never hydrate cloud placeholders to audit a JSON; these files are small.

## How to Run

Inventory first, then one probe per question, then write, then move. Everything runs through the `terminal` tool; read results with `read_file` rather than paging output in the shell.

```bash
python "$SK/scripts/audit_reports.py" census <folder>
```

`$SK` is this skill's directory, resolved by `skill_view(name="benchmark-report-audit")`.

## Quick Reference

| Command | Answers |
|---|---|
| `audit_reports.py census DIR` | What is in the folder: bytes, hash, JSON shape, entry count |
| `audit_reports.py rows FILE [--path a.b]` | Per-row words-per-minute, flags impossible references, mean over the scoreable subset |
| `audit_reports.py pairs A [B]` | Word error rate, exact count, length ratio; with B, the paired delta |
| `audit_reports.py overlap A B --id FIELD` | Whether two reports score the same population at all |
| `source_register.py init/add/tokens ID` | Sealed references for the note |
| `audit_note_invariants.py F --share` | The note gates, including the identity gate |
| `update_ledger.py --check` then `kb_index.py` | Filing is complete |
| `highway --move --verify hash FROM TO` | Disposal, hash-verified |

## Procedure

1. **Census the folder before reading content.** Invoke through `terminal`:
   `python "$SK/scripts/audit_reports.py" census "<folder>"`. Note total bytes, file count, and which payloads are flat maps versus row lists. A folder with no audio, no runner and no config is a record of a run you cannot reproduce; say that in the note.
2. **Probe the schema, never the prose.** One short script that prints key count, value types and a few samples is worth more than reading 200 KB. A `{str: str}` object of 496 entries is a segment exam; a `{model, calls, mean, rows}` object is a whole-recording score.
3. **Run the four disqualifiers on every report.** Any hit means that report cannot support a comparison:
   - a row whose reference implies more than 350 words per minute of audio (`rows`);
   - two reports whose row ids overlap on less than half their rows (`overlap`);
   - the same file decoded twice into different hypothesis lengths, which is non-reproducibility;
   - a summary mean that cannot be recomputed from the stored rows.
4. **Recompute the surviving numbers yourself** (`pairs`). Quote only what you recomputed. When the payload keys are the reference segments, the paired delta is legitimate and the base's own mean is not.
5. **Decompose the error before reporting it.** Classify each segment as exact, spelling-only (changed tokens are proper nouns within two character edits, nothing added or dropped), substantive, or degeneration loop (hypothesis longer than reference, repeated n-gram). A raw WER mixes all four.
6. **Measure identity separately from words.** For each capitalised token of four or more characters in the reference, ask whether it appears in the hypothesis. Report survival as a rate, then check whether any reference name is *replaced* by a different real name present in the same conversation. Substitution is the finding that matters and WER cannot see it.
7. **Decide the note count before writing.** Default is one note per folder. Split only when a second subject is reusable apart from the measurement — a mechanism, a design, a decision rule. A concept note must stand on its own without the folder.
8. **Write the measurement note first, then the concept note**, through `eichan`. Mask every person, client and vendor name to tokens (`N1`, `E1`, `A1`, `F1`, `G1`) and keep the counts exact; the mechanism reads the same with tokens and the note stays shareable.
9. **Pass the gates, then fix the note, not the gate.** Run `audit_note_invariants.py`, `depth_check.py`, `style_check.py`, `quality_score.py`. The four failure shapes seen in practice: verbosity under 0.90 (add a measured table and more words, never adjectives), explainability under 0.80 (add real "for example" instances and definition rows), source-of-truth under 1.00 (give every level-2 section a 40-word prose paragraph), and source-as-subject sentences (rewrite "the report says" into the claim).
10. **Seal the sources after the text is final.** `source_register.py init <NOTE_ID>`, then one `add` per file at standing P and per published source at S, then `tokens <NOTE_ID>` and substitute each minted token for its placeholder. A note left holding `{{P:AAAAAAAA}}` resolves to nothing.
11. **Re-run both share gates**: `source_register.py scan <NOTE_ID> <note>` and `audit_note_invariants.py <note> --share`. File names, paths, vendor names and person names all fail the scan; the fix is a token, not a softer gate.
12. **File it.** Write to `$KB/Final Notes/<shelf>/<ISO date>-<Subject>.md`, add purpose and tags to `Support Folders/index/ledger_meta.json`, then `update_ledger.py --check` and `kb_index.py`. Copy the note to `C:/Users/aniru/Downloads/Mitra Artifacts/`.
13. **Dispose of the source only after the note is filed.** `highway --move --verify hash "<from>" "<to>"`, then confirm every file's sha256 at the destination and that the source holds no files. Remove empty directories with `rmdir`; that is the only removal permitted here.
14. **Patch the disposition into the note's appendix** — that the material moved to its retention shelf, that the move was hash-verified, and that nothing was destroyed. A note pointing at a folder that no longer exists is wrong about itself on the day it is filed.
15. **Log one observation** with `observe.py add`, and if the run corrected the estate's tooling, promote the durable lesson into the `heuristics.md` reference inside the `eichan` skill rather than into this one.

## Pitfalls

- **A timing claim is a number plus a scope, and the scope is where the lie lives.** Re-run any
  duration in a fresh process before repeating it: the same pipeline here reported 8.9 s once and
  19.9-69.5 s across nine clean-shell runs, because the figure had been taken in a process that had
  already paid a fixed 11.5-60.8 s start-up cost. Ask what the timer started before and what it
  excluded, then report the distribution (best, median, worst) rather than a point. A single
  flattering run is a sample, not a measurement.
- **The file's own `mean_wer` is the least trustworthy number in it.** Recompute it; in one folder the headline mean came from six rows of which three scored against a whole-call transcript pasted on a 69-second clip.
- **A near-1.0 WER can mean a silent model.** Compare hypothesis words to reference words before calling it wrong: a ratio of 0.05 describes a summariser, not a mishearing.
- **WER above 1.00 is legal** and means the output is longer than the reference, which is a repetition loop, not a threshold bug.
- **Same audio, two reports, two hypothesis lengths** means the decode is not reproducible. That is a finding about the harness, not about the model.
- **A spelling variant and a substitution score identically** on edit distance. Only the identity check separates them, and only the substitution damages an archive.
- **Ground truth may have no canonical spelling either.** Check the reference side before blaming the model: four to ten forms for one person is common.
- **`md_only.py` takes no positional arguments and used to ignore `--dry-run`**, moving `Final Notes/LEDGER.csv` and writing a second `sources/` tree at the knowledge base root. It is patched; after any ledger rebuild run it once and confirm `moved 0 of 0`.
- **`highway --move` leaves empty directories behind.** The cut is not finished until the source tree lists nothing.
- **Do not write the disposal path into the note.** It is identity; write "the owner's retention shelf" instead.
- **Do not move a folder the owner did not name in this turn**, however obvious the destination.

## Verification

One command per claim, on the folder that was audited:

```bash
python "$SK/scripts/audit_reports.py" pairs <roundA.json> <roundB.json>
```

On a real 496-segment pair this prints `mean word WER 0.1410` and `0.1273`, `exact 56` and `95`, `paired set: 496 keys in common (identical set)`, and `better 101 worse 22 unchanged 373`. If your note states different numbers, the note is wrong. The filing side is verified when `update_ledger.py --check` exits 0 and both notes appear in `LEDGER.csv` with `share-ready` and no `UNWRITTEN` purpose.
