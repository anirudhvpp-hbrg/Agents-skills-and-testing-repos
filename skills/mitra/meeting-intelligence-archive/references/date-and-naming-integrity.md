# Date and naming integrity

Everything here is about the two fields a reader checks first and an editor re-verifies last: when the record
happened, and what it is called.

## The owner's naming convention

```
folder   raw|normalized/<YYYY>/<Month name>/         raw/2026/October/
file     <yymmdd>-<3 to 8 words>.md                  261024-pwc-agent-automation-requirements.md
title    "<yymmdd> - <Title>"                        "261024 - PwC Agent Automation Requirements"
no date  <layer>/undated/<slug>.md
```

The slug is lowercase, hyphenated, and may carry client, programme and topic. Strip the intake hash and any
existing date token from the old name before it becomes the slug. Truncate on a word boundary, not mid-word, and
treat 8 words as the ceiling rather than the target.

Pre-convention records remain at `<layer>/YYYY/MMDD/<hash8>-<slug>.md` until the back catalogue is migrated. Both
shapes are legal; the manifest path column says which one a given record uses.

## Where a date comes from, in order of authority

1. the body's `**Date:** D Month YYYY` (or an ISO date) — the record's own claim
2. the manifest `date` column
3. the `YYYY/MMDD` (or `YYYY/Month`) folder
4. the leading `yymmdd` of the filename or title — weakest, and the one that lies

`mtg.py`'s `parse_date` does not follow that order. It reads an ISO header, then a 6-digit run in the path, then the
first 6 digits of the filename, so a legacy name like `290429-<slug>` becomes `2029-04-29` while the body says
29 April 2026. The same fallback produced `2020-26-08` from a `2020/2608` folder and `2025-11-00` from a month-only
name.

## The audit

`scripts/audit_dates.py` is read-only and takes about a second. It reports, per record, the manifest date, the
folder, the title's leading token and the body date, then buckets the disagreements and prints examples. Run it
whenever a date is about to be quoted, or before any change to the tree.

Reading the output:

| finding | meaning | action |
|---|---|---|
| body = column, title differs | export filename date leaked into the title | fix the title |
| body = title, column differs | the column was parsed from a wrong source | fix the column and refile |
| body agrees with neither | misfiled or mis-titled, needs a human read | open the file |
| future / impossible date | a digit parse, not a meeting | check for a correctly filed duplicate |
| undated | no date anywhere in the body | park under `<layer>/undated/` |

## Correcting a mis-dated record

1. Read the body date. If there is none, cross-check against sibling records before inventing one.
2. Search for the same meeting under its correct date — by title tokens and by content, not by filename.
3. If it duplicates a record that already stands: `status: superseded`, `superseded_by: <hash of the survivor>`,
   `notes:` saying why, move it to the true folder. Never delete, never file a second copy beside the good one.
4. Update `raw_path`, `normalized_path` and `note_path` in the manifest, and the `source_file:` line inside the
   normalised file, which quotes the raw path.
5. One CHANGELOG entry via `mtg.log_change`, then `mtg.py index && mtg.py check`. Quote the ERROR and WARN counts
   separately afterwards.

## Bulk rename recipe

- Build the plan as data first: a list of `{hash, layer, from, to, old_title, new_title}`. Print the counts, the
  collision count and a sample; write nothing. A dry run costs one command and prevents a 5,000-file mistake.
- Seed the taken-set with the paths you are *not* moving, then resolve collisions deterministically by appending
  `-2`, `-3`. Same day plus the same first eight words is common.
- Strip leading tokens iteratively, in a loop, not in one pass: a filename can carry both a hash and a date, and a
  single-pass strip leaves `261024-261024-…`.
- Apply behind an explicit flag. Append every operation to a JSONL journal, and snapshot `manifest.csv` into
  `meta/_corrections/` before and after.
- Provide `--undo` that replays the journal backwards and restores the pre-snapshot. A bulk action the owner has not
  approved is not a bulk action you may run; the plan with counts is the thing you bring him.

## `mtg.py` touch points when the convention changes

| function | what it decides |
|---|---|
| `parse_date` | date resolution order, above |
| `add_one` | destination directory and filename for new intake |
| `normalize_one` | normalised directory, filename, and the `source_file:` front-matter line |
| `cmd_check` | the gate; add a rule that a filename's `yymmdd`, its folder year and month, and its `date` column must agree, so this class of error cannot return silently |

`daily.py` shells out to `mtg.py` and inherits all of it, so a convention change made in `add_one` alone leaves the
nightly run writing the old shape.
