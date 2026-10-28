# Storage inventory: measuring a sync root without wasting an hour

One walk answers a whole diagnostic. Two `find` passes cost two full traversals and blow the tool limit.
The script in this skill (`scripts/dropbox_inventory.py`) is that walk; this file is how to read what it returns.

## The single pass

```
os.walk(root)  →  prune cache dirs (.venv, node_modules, venv, dist, build, target, .next, __pycache__, .git)
              →  os.stat(follow_symlinks=False) per file
              →  accumulate
```

Accumulators worth having in one pass, because each answers a different question:

| Accumulator | Question it answers |
|---|---|
| files + bytes per top-level folder | where the entries are (count) and where the weight is (bytes) — usually different folders |
| size histogram in bands (<1 KB, 1–4 KB, 4–16 KB, 16–256 KB, 0.25–1 MB, >1 MB) | whether the indexer is the bottleneck: >90% under 256 KB means it is |
| counts + bytes of pruned cache dirs | the size of the cheapest fix, as an exact entry count |
| day of mtime → files, bytes | which days were write storms |
| (day × top-level folder) → files, bytes | **who** caused each storm |
| hour of mtime → bytes, top 30 | whether a storm was one bulk copy or hours of churn |
| conflicts, `.db-wal`/`.db-shm`, `.jsonl` over 100 MB, `omp-session*.html` | the live-writer classes, each named |
| attribute-mask pass (hydrated vs dehydrated) | what a cold device must download vs index only |

Cost on a 482k-entry root: **254–311 s** for the walk and up to ~5 minutes with the attribute pass, i.e. well past the
180 s foreground limit — start it with `background=true, notify=true` and a redirected log, then read the JSON. Budget
the same for any second pass: an attribute/hydration pass is a second full traversal, not a cheap add-on.

## Reading it

- **Entries and bytes diverge.** One estate had `MITRA` at 0.8% of files and 24% of bytes (38 GB of training corpora),
  while `MITRA Memory` was 23.6% of files and 17% of bytes. Report both columns or the recommendation will be aimed at
  the wrong folder.
- **39% of entries inside cache trees is normal for an agent estate.** `.venv` alone can be 100k files in eleven
  directories. That single number is usually the whole recommendation.
- **A storm day needs attribution before it needs a size.** Cross-tab mtime day against top-level folder: the answer is
  of the form "36 GB into one training-corpus tree between 08:00 and 10:00", not "a big day".
- **Hydration is a separate axis.** 96 GB hydrated / 78 GB online-only is a different machine from 174 GB hydrated;
  it decides whether a new device takes an afternoon or two days.

## Conflicts as a device inventory

`<name> (<device>'s conflicted copy YYYY-MM-DD).ext` gives device and date in one string. Bucket by device, then by
file class: if every conflict is a database or an append-only transcript, the finding is "two writers on a file that
cannot be merged", not "Dropbox is duplicating files". The mtime of a conflicted copy is the copy time, not the
conflict date — sort on the filename date.

## Duplicates, honestly

`(basename, size)` grouping is a floor. State it as "name+size, hash-unverified" and give the count of groups beside
the bytes, so the owner can see it is an estimate. A single twin tree (same relative path and size for 11,991 of
11,997 files, 6.72 GB) is worth naming explicitly: it is the one duplicate case where the finding is beyond dispute.

## Report shape that survives review

The owner reads reports adversarially. Write it in this order and it holds up:

1. **Verdict in one screen** — the number that decides it first (entries), then the four loops, then what is cheap.
2. **Scope and method** — the sources actually read, and a short "not verified" list. Naming the device list, the
   LAN-sync state and the hash-unverified duplicates as unverified is what makes the rest credible.
3. **The mechanism**, one loop per section, each with its measured evidence and its amplifier.
4. **Timeline** — dated spikes with attribution.
5. **Per-device** — what each machine adds, and what a cold device pays.
6. **The arithmetic** — "step 1 removes 183,740 entries → 293,000", never "this should help".
7. **Defects found in the tooling**, so the next report's numbers are trustworthy.

## Pitfalls

- Do not compute event *rates* from `sync_history`: it is a ~50-row rolling buffer, so events/minute over a two-day
  span is a meaningless number. Use it to confirm a recent event, and use mtimes for history.
- Dropbox's own log directory keeps only recent per-minute segments and is wiped by a client reinstall; it cannot
  reconstruct a week. Say so instead of implying the history does not exist.
- Cache trees must be counted as "the directory and move on" (`-prune` equivalent). Descending into `node_modules`
  multiplies the runtime for no extra finding.
- One `os.scandir` per directory with a stack, not a recursive generator per question — the walk is the expensive part.
- **Say which attribute mask the placeholder count used.** `RECALL_ON_DATA_ACCESS` is `0x400000`, `RECALL_ON_OPEN` is
  `0x40000` and `OFFLINE` is `0x1000`; testing only two of the three reports **zero** placeholders while hundreds of
  thousands exist. The strict mask (`0x400000|0x1000`) answers "dehydrated on access" and the union answers "not on
  this disk" — on one 482k root those were 65,518 files / 77.63 GB against 173,665 / 80.90 GB, a 2.6× difference.
  Quote the mask beside the number, and reconcile any tool's own counter against a direct pass before repeating it.
