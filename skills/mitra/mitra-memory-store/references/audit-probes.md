# Audit probes — store quality, cron liveness, change evidence

Read-only. Every number you quote about the brain, a backup, or "what changed" comes from one of these.

## 1. Shard inventory — per shard, never per folder

```python
import sqlite3, glob, os
root = r"C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Memory SQLite+Vec DB"
for p in sorted(glob.glob(root + "/**/*.db", recursive=True)):
    c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    tables = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
    counts = {t: c.execute(f'select count(*) from "{t}"').fetchone()[0]
              for t in tables if not t.endswith("_fts")}
    print(p.replace(root, ""), round(os.path.getsize(p) / 1024), "KB", counts)
```

A missing shard file means "that class has no rows yet", not "memory is broken". Nothing under `_archive/` is live.

## 2. Content quality — the numbers that decide whether it is knowledge

Run against `core/memories.db` (same columns in every content table):

```sql
select memory_class, count(*) from memories group by 1 order by 2 desc;
select source_tier, count(*) from memories group by 1 order by 2 desc;
select count(*) from memories where vector is not null;              -- semantic reach
select count(*) from memories where length(text) < 40;               -- fragments
select count(*) from memories where text like '|%';                  -- markdown table rows
select count(distinct subject) from memories where subject is not null;
select count(*) from memories where length(text) > 120;              -- actual prose
```

Read them together. Tens of thousands of rows with zero subjects, a single tier and confidence value, thousands of table rows and single-digit vectors is an ingested keyword index — recall returns word matches with no provenance. Report the ratios, not the total.

## 3. Write time vs activity time

```sql
select date(cast(ts as real),'unixepoch','localtime') d, count(*) from memories group by 1 order by 1 desc;
```

`ts` is epoch REAL/string; there is no `created_at` column. If every row lands on one day, that day is the import, not the activity window. Recover real dates from `source_id` (Hermes session ids embed `YYYYMMDD-HHMMSS`), `ref` file paths, or source file mtimes.

## 4. Snapshot / cron job liveness

```bash
cat "$HERMES_HOME/cron/jobs.json"          # id, script, schedule, last_status, failure_streak
ls -t  "$HERMES_HOME/cron/output/<job_id>/" | head
cat    "$HERMES_HOME/cron/output/<job_id>/<newest>.md"
```

Require **both**: a snapshot path under the current root, and `rows_total` > 0. `{"tables": {}, "rows_total": 0, "failed": []}` with `status: ok` is a silent no-op — the script writes to a retired store. `failure_streak: 0` proves nothing.

## 5. Change window for "what changed / how have you improved"

```bash
git log --since="<window start>" --date=format:'%m-%d %H:%M' \
        --pretty=format:'%h %ad %s' --shortstat
```

- Count commits and read each shortstat: one commit with millions of insertions is a squashed import, not work in the window.
- `git diff --stat <first>^..HEAD -- '*memory*'` shows which area actually moved.
- `git status --short` for uncommitted work, including `*.pre-symbiote` backups that mean a change was applied outside git.
- A repo whose whole history falls inside the window cannot date anything older; say that instead of implying a quiet period.

## 6. Live behavioural probe

Run the path the change claims to improve, twice: one concrete-entity query and one conceptual query. Working recall returns hits from **different** corpora; broken recall returns the same fragment family with no `ref`. Quote what came back — a probe result outweighs the commit that supposedly caused it.
