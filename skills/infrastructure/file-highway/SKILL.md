---
name: file-highway
description: Use when the user types highway to copy or cut files.
version: 1.2.0
author: MITRA
license: internal
metadata:
  hermes:
    tags: [files, copy, move, dropbox, performance]
    related_skills: [dbagent, dropbox-maintenance, mitra-tooling-standards]
---

# file highway

`highway` copies or cuts one location to another without hanging, and can run several
locations at once. Engine `C:\MITRA\tools\highway\highway.py`, launchers in `~/bin` (bash + .cmd),
both on PATH. Docs: `C:\Users\aniru\Documents\Mitra Hermes\Ops Notes\Skills\highway\HIGHWAY.md`.

## The word "highway" is itself the instruction

When Anirudh types **highway** plus two locations ("highway A to E:\x", "highway cut this here"),
that is a go signal: load this skill, run the tool, report speed and per-file verification. Do not
re-confirm a move or quote the deletion rule back at him — the command is his approval, and
`--undo <job>` is the rollback that makes it safe. If the word arrives with no locations, take
them from the previous turn; ask one short line only when they are genuinely missing.

Do not substitute robocopy, `shutil`, or an Explorer drag for it once this skill is loaded, and do
not announce the plan first — run `--dry-run` only when the destination semantics are unclear
(`--merge` or not, overwrite or not).

## When to Use

- Two named locations and the words copy, cut, move, paste, transfer, consolidate, archive.
- A large set (thousands of files, tens of GB), a Dropbox tree, or an external disk.
- Any transfer that has previously hung, stalled or been abandoned halfway.
- Parallel transfers to several destinations at once.

Not for: a single small file (Explorer is fine), or anything that must obey a client's own
transfer tooling.

## Use it instead of Explorer drag-and-drop, robocopy or a Python copy loop

```
highway "FROM" "TO"                    copy
highway "FROM" "TO" --move            cut (verify, then remove source)
highway --pairs "A=>B" "C=>D"          several highways in parallel, one process each
highway --status / --resume <job> / --undo <job> / --dry-run / --selftest
```

Flags: `--threads`, `--stall SECONDS` (default 60), `--verify size|hash|none`, `--overwrite`,
`--merge`, `--exclude TEXT`, `--bg`, `--hydrate`.

## Why each piece exists (measured 2026-10-22 on this laptop)

- **CopyFile2 through ctypes with flags=0 is the engine**: 1785 MB/s on a 512 MB file, against
  1273 for robocopy /J, 368 for `shutil.copyfile` and 96 for a Python 16 MiB read/write loop.
  Never "optimise" this back to a chunked Python loop; that is 18x slower.
- **Same volume means rename**, not copy: 3000 files, 0 bytes moved. Branch on
  `os.stat(root).st_dev` of the two roots, never on the drive letter alone.
- **Watchdog on destination bytes**, sampled every 2 s: stops a blocked job in ~9 s at `--stall 5`
  instead of sitting in a kernel wait. Workers are daemons and the stop path uses one collective
  join deadline, or one sleeping thread delays exit by its own timeout.
- **Placeholders are skipped by attribute** (OFFLINE 0x1000, RECALL_ON_OPEN 0x40000,
  RECALL_ON_DATA_ACCESS 0x400000). Opening a Dropbox online-only file blocks the copy.
- **A cut out of Dropbox needs `--hydrate`.** A skipped placeholder is never removed, so `--move`
  without it leaves those files in the source and reports a partial job — nothing is lost, but the
  move is not finished. Add `--hydrate` when the source is a Dropbox or OneDrive tree whose files
  may be online-only, and expect cloud-download speed (measured 0.8 MB/s on 837 files) rather than
  disk speed.

## Pitfalls that cost a debugging round

- **A destination that already ends in the folder's name still gets the folder appended.** `highway "A\loop-deck" "B\loop-deck"` lands the files in `B\loop-deck\loop-deck`, because TO is a parent and the tool nests the source folder under it. Either pass the parent (`"B"`) and let it name the folder, or add `--merge` when TO is the intended final path for the contents. If a doubled level already exists, flatten it by renaming the inner folder to a temporary name in the same parent, removing the emptied outer folder, then renaming back — three same-volume renames, no data movement — and re-count the files afterwards. The same wrapper appears when the destination sits **inside** the source, which is what "sort this folder into a `<name>` subfolder" asks for: `highway --move "X" "X\upgrad"` produces `X\upgrad\X\…`. The fix there is to lift rather than rename: `os.rename` each entry of the wrapper up into the destination, `os.rmdir` the wrapper, remove the empty source shell, then confirm files and bytes equal the dry-run figures. Check the tree after any move whose destination is inside its source, before reporting the sort as done.
- **A single-file destination is treated as a parent too, so `--move "a\note.md" "b\shelf\note.md"` creates a DIRECTORY named `note.md` and puts the file inside it.** The run reports `1 done`, the source disappears, and the file now sits one level too deep inside a wrapper of its own name. Confirmed on a knowledge-base note move; the repair is three same-volume renames — lift the file out under a temporary name, `rmdir` the wrapper, rename back — then re-hash to prove the bytes are unchanged. Re-running the same move is a silent no-op (`1 skipped`) because the destination path resolves to the wrapper directory itself, so never read a second `skipped` result as "already correct". Pass the destination as a directory (`"shelf"` or `"./"`) and let the tool keep the file name; after any file-level move assert `test -f` plus the sha256 at the destination rather than trusting the counters.
- **A move can leave the source directory behind as an empty shell.** After `--move` on a folder, the source path may still exist with zero entries, which makes a later "did it move?" check read yes. Test `find "<source>" -mindepth 1 | wc -l` and `rmdir` the shell when it is empty; never report a folder move as complete while the source name is still visible.
- **`--dry-run` prints the work in the units you will be asked about.** It reports files and bytes per pair, so keep those two numbers and check the destination against them after the run — the same pair of figures is what the owner's question ("is it all there?") actually means.
- **Job ids must not collide.** Time + pid + basename is not unique when `--pairs` launches two
  same-named sources in the same second; both children then share one job dir and one pair's work
  is silently lost. Use a uuid suffix (the tool does).
- **`--pairs` / `--bg` children must re-read flags from job.json.** Each child starts as
  `python highway.py --_run-job <dir>` with bare argparse defaults. If `run_job` uses `opts` from
  the CLI instead of job.json, `--move`, `--hydrate`, `--overwrite` and `--verify hash` are silently
  dropped: jobs report ok after a plain copy, sources stay, online-only files stay skipped. Fixed
  2026-10-22 in `run_job` (overlay mode/overwrite/hydrate/verify from meta). Also: when dest is
  already identical on a cut, unlink the source (engine=`already-at-dest`) instead of skip-and-leave.
- **`os.replace`/`os.rename` fail across volumes** with WinError 17. Both the move path and the
  undo path must fall back to copy + size verify + unlink.
- **`os.scandir` on a `\\?\` path returns entry paths that carry the prefix.** Store
  `os.path.join(parent, name)` for journal and undo, or stored paths are not the ones a user
  recognises.
- **Native python cannot read an MSYS path**: pass `C:/...`, not `/c/...`.
- **Check the destination before moving anything.** An earlier session may already have done the cut and left the source as an empty shell: empty source plus a populated destination of the same name means already moved, so report that instead of moving it again or counting it as pending. Compare entry counts on both sides, not just existence.
- **Progress output floods a foreground call.** `--pairs`/`--bg` prints one status block per job per line, every second, for the life of the run; a foreground call hits its timeout mid-stream and hands back hundreds of lines. Launch once, let the call return, then poll `highway --status` and reconcile with your own counts. Job state lives in `C:\MITRA\logs\highway\<job-id>\` (the child command line is `highway.py --_run-job <that dir>`), and `--status` lists every job ever run, so filter by the ids you just launched.
- **For tens of thousands of small files, the rate is per file, not per byte.** Measured on a USB HDD: ~5.7 files/s with the destination disk *idle* (queue length 0, 2-6 transfers/s, 80-140 KB/s) - per-file open/close/stat/hash overhead, not disk thrash. Compute the ETA in files per second from the first few minutes of real progress, say it that way, and do not call a job stalled because the MB/s is low or because the disk ceiling is 24 MB/s.
- **Verify a cut mid-flight by counting both sides**, source shrinking and destination growing, not by the percentage in the progress line.
- **Report the hardware ceiling**: an external USB HDD copies a large file at ~23 MB/s regardless of threads; say so instead of implying the tool is slow.
- **A killed job keeps `status: planned` forever.** Nothing rewrites that field when the process dies with the session,
  the gateway or the box, so a job that moved 1,869 files and stopped can sit there looking planned with zero counters
  while its `journal.jsonl` holds every completed file. Date a job by the last `t` in the journal and by the directory
  mtime, and treat "no process owns that job dir" as stopped — `Get-CimInstance Win32_Process | ? { $_.CommandLine -like
  '*highway*' }` prints the job dir in each child's command line, so it answers "running, and which job" at once.
- **`--resume <job>` restarts that run's counters at zero, so its percentage is not the job's progress.** The status
  line reads `602/24371` after a resume even when thousands were already moved; sum the runs or count the destination.
  Redirect resumed and background jobs to `C:\MITRA\logs\highway\<name>.out`: that file carries the live rate, worker
  count and `fail` count, while `job.json` updates none of them. Always quote `fail` — a failed item is left behind in
  the source, so a cut with failures is partial however complete the percentage looks.
- **Never resume or re-launch a job another live session already resumed.** Two owners on one job dir duplicate the
  transfer or fight over the same source files, and the second run can overwrite the first's progress. Check the
  process list for that job id and which session owns it before adopting half-finished work; a box running several
  agent sessions will have work in flight that is not yours.
- **A cut out of Dropbox shows up outside as one `delete / upload` per file.** The client's `sync_history` buffer fills
  with those rows while the source is removed — expected, not churn, and the cheapest external proof the cut is
  moving. Read it before blaming a script (see skill `dropbox-maintenance`).

- **A resumed job replays the whole plan, so files the first pass already moved come back as
  `FileNotFoundError` failures.** The counter also restarts: `files_done` counts only the current
  process, so 2,332 of 11,997 can show as 41 on a restart with nothing wrong. Never read either
  number as progress or as loss — reconcile from `plan.jsonl` (`rel`, `size`) against the
  destination tree, which is what answers "is it all there?".
- **A finished or `partial` job is inert: `--resume` will not retry what it skipped.** It replays the
  plan, reports the already-moved files as `FileNotFoundError`, and exits `partial` again without
  touching the placeholders. To finish a residue, start a FRESH job over the same source and
  destination — `highway "<src tree>" "<dest parent>" --move --hydrate --overwrite`: the new plan is
  built from what is actually on disk, so it is small and holds only the residue, and the destination
  paths still line up because a folder source nests under the same parent.
- **Flags for a resumed run come from `job.json`, and that file must be written by Python.** Rewrite
  it with `json.load` / `json.dump` to flip `hydrate`, `overwrite` or `threads`. PowerShell
  `Set-Content -Encoding utf8` writes a UTF-8 BOM, and the child then dies at startup with
  `JSONDecodeError: Unexpected UTF-8 BOM` while its `.out` file stays empty — which reads as a stall,
  not a crash, and you lose the minutes spent watching it. Confirm the first three bytes are not
  `EF BB BF` before relaunching.
- **`WinError 404, the cloud file provider exited unexpectedly` means the sync client is gone, not
  that the file is bad.** Every online-only file under the tree returns it at once, all workers sit
  "active" at 0 B/s, and a Python mover fails on all of them. Check `Get-Process Dropbox`: zero
  processes with a dump under `%LOCALAPPDATA%\Dropbox\Crashpad\reports` is a crash. Restart
  `C:\Program Files (x86)\Dropbox\Client\Dropbox.exe`, wait about ninety seconds, prove a placeholder
  reads again by opening it, then re-run. Expect the client to burn a core or more re-indexing the
  deletions a large cut causes; that is load, not a stall.
- **When the tool leaves a residue, finish it with a verified mover rather than another run.**
  `scripts/residue_move.py` (this skill) walks the source, copies each file with `shutil.copy2`,
  compares SHA-256 on both sides, and only then unlinks the source, writing one CSV row per file. It
  is a dry run unless given `--apply`, so the counts can be checked first. Use it for the files
  highway skips as placeholders and the ones it fails with `Errno 22` while a plain `open()` reads
  them fine.
- **A failed copy can leave a 0-byte file at the destination, and `--overwrite` on resume does not
  reliably clear it.** Measured 2026-10-26: eleven files of 24 bytes to 130 MB sat at the
  destination as 0-byte stubs with `Errno 22 Invalid argument` in the journal, while their sources
  were intact and readable by a plain `open()`. Repair them by hand — `shutil.copy2`, compare
  SHA-256 both sides, then unlink the source — and log one row per file; do not re-run the job and
  hope. Before reporting a cut complete, count zero-byte files on the destination and check each
  one against the plan's recorded `size`: `size 0` in the plan means the empty file is faithful,
  any other size means a stub. On this run that check separated 88 faithful empty files from 11
  real stubs.
- **`os.path.exists` is not a verifier on this tree.** A 340-character path returns False for a
  file that is present, which read as 464 "missing" files until the probe was repeated with the
  `\\?\` prefix; every one was there. Prefix both sides before concluding anything is lost.

## Verify before claiming

`highway --selftest` runs 9 checks (rename path, byte-exact copy, throughput, cross-volume cut,
undo, watchdog, parallel pairs) in ~52 s; 9/9 on this laptop, engine 626 MB/s, E: capped at 24 MB/s
by the USB disk itself. Run it whenever the engine or the environment changed, not per transfer.
For a real location, copy then compare per-file SHA-256 with an independent script; never quote the
tool's own state file as proof of content.
