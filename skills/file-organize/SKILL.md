---
name: file-organize
description: Use when organizing one named folder. Scan, then apply. Split by what distinguishes the files, ledger every file, never delete.
version: 0.7.0
author: Anirudh, Mitra Hermes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [files, organize, allowlist]
---

# File Organize

A skill, not a server. Organize one named folder: files and the contents of its subfolders, folders renamed to the category they hold. Never delete a file or a folder. The deliverable is the folder on disk plus a ledger, not a chat summary.

## When to Use

- The user invokes /file-organize, or asks to sort, classify, or organize one named folder, including "plan and execute" or "with an index".
- A later "next" names another folder. Treat it as a new job on that folder, not as a request to restate the last plan.

Do not use on a home directory, a user profile, a drive root, or a system root. A named folder on a drive is allowed; the drive letter alone is not. Do not use to delete, empty trash, or change permissions.

When the named folder turns out to be an empty skeleton, or the real question is whether its files are the only copy anywhere on the machine, that is not this skill: `archive-curation` owns the shell-tree census, the estate dedupe index and the to-delete batch.

## Procedure

1. Take the folder the user named. If none was named, ask once and stop. Do not guess, and do not scan a parent. Completion: one folder path, or a stop.
2. Refuse the path if it is the home directory, the user profile, a drive root, or a system root. Completion: refused, or accepted.
3. Count files yourself, then run `scripts/scan_plan.py` with that folder as the only argument. Use it for the file list, SHA-256 groups, and empty folders. The script writes its plan and index INTO the folder, so the number it prints is one or two lower than the folder will hold afterwards — take the before count from your own walk and recount from disk at the end. Ignore its classify and review destinations: those are a stub, not the plan. Do not call a server. Do not paste the walker into a shell heredoc. Completion: counts and two paths, or a refusal you report verbatim.
4. Classify every loose file and every file sitting in a dump folder. A dump is a folder named by date, format, "Main", "Docs", "Other", "Notes", or "telegram" that holds a flat pile. A date-prefixed folder carrying its own structured subfolders (`audit/`, `superseded/`, `provenance/`, `tests/`, `__pycache__/`) is a project run archive, not a dump: leave its internals and its name alone, and say in the reply which folders you left intact and why. A folder whose name already states one category is not a dump either; do not flatten it. Do not move files inside an `unpacked/` tree, and do not move invoice PDFs out of a dated project archive. Pull only clearly named articles out of that archive.
   - Before inventing a category scheme, look for an **external register**: an index, a `LEDGER.csv`, a manifest that already lists these files and where each belongs. If one exists, mirror its folders instead of building a parallel scheme, and group by the stable identity each file declares (note id, checksum, row key) — never by filename. A register keyed on `DIAG-devsecops-two-day-labs.md` and a disk copy called `2026-10-25-DevSecOps-Two-Day-Labs.md` are the same note, and a filename match calls the filed one unfiled. A file the register already covers is *copied* into the mirror and left where the register says; the copy is not the original. Report how many files were already registered versus genuinely new before proposing any moves.
   - Split by the dimension that distinguishes the files. Appointments, offers, increments, resignations, and relieving letters go to `Appointments/<organization>/`. Education goes to `Education/<level>/` (10th, 12th, CET, Engineering, School by class). Client articles go to `Client/<client>/`. Do not leave those in one pile.
   - Other files go to the topic the filename states (Identity, Finance, Learning Design, AI Agents, MITRA, Spiritual, People, Systems, Whitepapers, Notes). Match stems, not a word-boundary that misses the plural (`agent` must match `agents`).
   - Ledger, plan and index files left by earlier organize runs are their own category (e.g. `Organize Ledgers`). Among deliverables they read as work product and crowd out the real one.
   - `_review/` is only for a file whose name gives no category. If most files would land there, the rules are too narrow. Widen them and replan. Do not apply a plan that is mostly `_review/`.
   - Rename a folder to the category it holds when the current name is a format, a date, or a duplicate of a sibling (`Appointment` beside `Appointments`, `Bank` beside `Financial`). Merge into the clearer name. Do not leave two folders for one category.
   - Quarantine a copy only when the SHA-256 is identical. Similar names never qualify. Keep the copy whose name does not contain "copy"; extras go to `_cartographer_quarantine/<hash>/`. Quarantine only a loose copy that duplicates a project original — two identical files that both sit inside one project's deliberate `superseded/` history are that project's revision record and stay.
   - Empty folders, including folders the moves would empty, go to `_cartographer_delete/<relative-path>/` only once empty. Children before parents. If that holding name already exists, add a numeric suffix. Never overwrite. This is a holding path, not deletion. An empty directory that is part of a project's own scaffold (`references/`, `scripts/`, `tests/fixtures/` in a skill or repo tree) is structure, not a leftover: leave it and report zero relocated with that reason.
   Completion: a classification you can apply, with counts.
5. Consent. If the user said execute, plan and execute, or named the folder as the next one to organize, apply in this turn. Do not ask them to retype a plan id. If they asked only for a plan, stop after the counts and the paths. "Looks fine" without an execute verb is not consent.
6. Dry-run the mapping as text first (`scripts/apply_mapping.py <root> <mapping.json> --dry`) and read two lists off it: assigned and unassigned. Apply nothing while any root file is unassigned: one wrong prefix silently strands a whole group (rules keyed on `upGrad-recognition-` while every file is named `2026-10-23-upGrad-recognition-...`), and a totals check still passes because nothing moved and nothing failed. Then apply only that classification. Re-check hashes first. If a file changed, replan that file. Collision-safe suffixes. Never overwrite. Never delete. Count files before and after; they must match. Report done and failed.
7. After the moves, write the ledger from disk, not from the pre-move plan. One row per file: current path, folder, and a few lines on what the file is. Redact identity numbers, phone numbers, and email. Strip characters Excel rejects. Do not open a credential-named file (`*api*.json`, `*token*`, `*secret*`, `.env`). Write both files under `C:\Users\aniru\Downloads\Mitra Artifacts\` with a date prefix: an xlsx and a markdown copy. Probe `import openpyxl` in the interpreter you are about to use; when it is missing, hand the rows to one that has it (the managed Hermes runtime venv carries it) rather than shipping only the markdown. Those two files then sit as the only loose entries in the organized folder's root — state that in the reply so it does not read as an unfinished job. A chat summary is not the ledger.
8. Show the three counts (classification moves, exact duplicate quarantines, empty folders relocated), the category split, the file count before and after, and both ledger paths. If the folder is under Dropbox or another sync client, say the moves will sync and are not a backup.

## Resuming a stopped sort

The owner often comes back with `resume <words>` — the *title* of the earlier session, not a path. Recover state before touching the disk.

1. Find the predecessor session read-only in `Documents\MitraData\MitraHermesAgent\state.db`: `select id,title,last_activity_at,message_count from sessions where lower(title) like '%<word>%' order by last_activity_at desc`, then `select role,timestamp,content from messages where session_id=? order by timestamp` and read the tail. Its last substantive message names the folder and says what was already done. A resume is not an instruction to re-plan from zero.
2. The outstanding work is almost always the review folder the last pass created (`_review/`, `99 Unsorted - Review`). Count it. A few hundred files there means the job is to clear that queue, not to re-sort the tree.
3. Snapshot the tree yourself (file count, total bytes, per-category counts) before and after. Other sessions and sync clients keep moving the same volume, so an earlier ledger will not reconcile and is not the baseline — say which snapshot your numbers came from.
4. Read the leftovers' names and first pages afresh. The leftovers are exactly the cases the earlier rule set missed, so its scores are not evidence.
5. Reconcile the finish as: in-queue at start = filed + left-with-reason. Report the three numbers together.

## Pitfalls

- **Every destination for a file must be a full file path, never a category or client name.** A rule that returns the folder without `+ os.path.basename(src)` writes `Folder (2)`, `Folder (3)`… as *files beside* the folder, and a count check still passes because every byte exists somewhere. Refuse such a row at apply time (`os.path.splitext(dest)[1] == ""` while the source is a file), and at verify time assert no file sits beside a same-named directory. One run needed three repair passes for 176 files filed this way.
- **Normalise the name before keyword matching.** `\bpwc\b` does not match `pwc_ai_academy.pdf` because `_` is a word character, so a whole client-detection list can silently match nothing and every file falls through to the weaker rules. Match against `re.sub(r"[^a-z0-9]+", " ", name.lower())` and keep the patterns boundary-form.
- **Vendor prefix is the author, not the client.** `uGE_` / `upGrad_` marks who wrote the deck, so test every non-author client first and let the author be the fallback: `uGE_Wipro_BFS…` belongs under Wipro.
- **Prove the rule set on known files before applying.** Keep a dozen `<path, expected category>` assertions including the underscore, plural and unreadable cases, print `n/12`, and stop on a failure. A set that fails its own tests will misfile hundreds and every total will still reconcile.
- **Do not widen rules to clear the tail — override it.** When a few dozen files resist, write an exact `path -> category` override file, apply it, and read the filed set back for obvious misfiles (an industry report in Finance, a phone voucher in Essays). Leave what is still empty, zero-byte, encrypted, a text-less scan or a failed page capture, with its reason in the ledger and in the reply: a residual pile of about ten named items is a finish; a pile of fifty is an unfinished rule set.
- Do the mechanics with `scripts/apply_mapping.py <root> <mapping.json> [--dry]`: it refuses to move while any root file is unassigned, moves collision-safe, verifies each file by sha256 and size, and reports `files_before`, `files_after_root`, `still_loose_at_root` and per-file rows for the ledger. `--dry` gives the assigned/unassigned preview step 6 asks for. After any run that wrote a journal, `scripts/verify_moves.py <root> <journal.jsonl>` re-checks every row against disk, lists rows whose destination is missing or the wrong size, flags files sitting beside a same-named folder (the folder-path bug), and prints the tree totals before and after.
- **When the owner asks for a reset/undo path, build it before the first move.** Every move writes a journal line (old path, new path, reason) first; a `reset` command replays the journal in reverse and restores each original path, refusing to overwrite. Also snapshot the original directory list before moving (a reset must recreate emptied folders) and keep the journal, snapshot and a copy of the reset script inside the organized root (e.g. `_RESET/`) so the undo survives the session. Write the reset script before the apply script and state the one-word trigger to the user. Duplicate, blank, corrupt and redundant holding folders keep the file's original relative path beneath them so each file's origin stays readable. Duplicates, blank files and corrupt/redundant files each get their own holding folder (`_Duplicates`, `_Blank`, `_Corrupt-Redundant`), never deletion; keep one copy of a duplicate set in place. Show per-bucket counts, then move.
- **A large external or network drive makes foreground `find`/`du` and walkers crawl** (tens of minutes, no progress signal). Run the inventory as a detached background script that writes JSONL, using `\\?\` long-path prefixes, and hash only files that share an exact size. Do not run a second walker on the same drive at the same time; they starve each other. Every long background script must print a progress line (count and elapsed) every few hundred files to its log: hashing ~12k same-size files, or reading the first KB of ~13k text files, took 20+ minutes on a large external drive, and a script silent until the end cannot be told from a hung one. Split hashing and content classification into separate scripts that each persist their result to JSON, so a timeout or restart does not repeat the other phase.
- Do not look for a server or a tool named scan_folder. This skill is the whole tool; a missing server is expected, not a blocker.
- Do not stop after a plan when the user already said execute. A plan id is a label, not a second approval.
- Do not classify only the root and leave subfolder dumps mixed. The job includes files inside folders and renaming the folders.
- Do not lump files a split would separate, and do not use `_review/` to hide a rule that missed plurals or hyphens.
- Do not re-sort a tree by extension when folder names already separate the documents.
- Do not flatten a dated project archive. Invoices and unpacked Office XML stay. Clearly named articles may move.
- Count a folder as projected-empty only after arrivals as well as departures. A destination that receives a move is not empty.
- Do not open a credential-named file to keyword-match it. The match is not worth the contents landing in the plan or the ledger.
- On Windows, skip reparse points explicitly. `os.walk(followlinks=False)` still descends into junctions.
- When the owner scopes the job ("the loose root files plus these two dump trees"), turn the scope into an explicit INCLUDE list and walk only those paths. Walking the root and excluding the dirs you have a plan for sweeps every folder the owner said to leave alone: 515 files were pulled out of 18 named client, person and project folders in one run here, and had to be moved back by exact source path from the apply log. Keep that log, it is the only way to reverse precisely.
- Expect name collisions to be the thing your verify pass flags, not corruption: `uniq()` renames the incoming file to `name (2).ext`, so the planned destination path then holds a *different* file and the size check fails. Read those as collisions, name the `(2)` file in the report, and never treat them as data loss.
- Do the ledger's sha256 only for files under about 5 MB and skip content extraction for PDFs over about 15 MB; hashing and parsing 47 GB of attachments turns a ten-minute job into an hour and adds nothing for a same-volume rename.
- Check for a concurrent sorter on the target volume before applying, and again right after. Where another session, a scheduled consolidation run or a sync client is also sorting that drive, whole category folders are lifted out seconds after they are created (269 files went 269 -> 170 -> 84 in four minutes; a fresh `Spiritual - Puja...` folder was moved wholesale into `E:\Spiritual\`). Your apply then reports a state that no longer exists, and the ledger paths are wrong the moment they are written. Detect it by listing the volume's top-level directory mtimes before and after, and by re-running the count twice a minute apart. Then verify final locations by walking the volume once and matching each original name plus sha256, not by trusting the paths the apply routine returned, and build the ledger from that map.
- Do not paste the walker into a shell heredoc. Nested quotes abort the command before any scan. Run the script file.
- Do not treat `_cartographer_delete` as permission to delete. Do not quarantine near-duplicates. Do not scan a wider tree than the folder named.
- Regenerate the ledger after the moves. A ledger written before the moves has paths that are no longer true.
- When moving empty sub‑folders, always skip the target folder itself; otherwise the script may try to move the folder into itself and fail.
- Describe each file from its own first heading or first line, not from its name: a ledger of restated filenames tells the user nothing Explorer would not. A failed parse is a description too — label JSON lines or captured stdout as `JSON data (<n> lines)`, do not surface the exception name. Extracting that first page per format (PDF, docx, pptx without python-pptx, xlsx, zip, image) is `references/classify-by-content.md`.
- Recount from disk after the moves (`find <root> -type f | wc -l`), not from the apply routine's own tally. The routine reports what it tried; the filesystem reports what is true.
- When moving files, select only regular files (e.g., `find <src> -type f -exec mv -t <dest> {} +` or `highway --move --pairs` with a file list) so sub‑folders are never considered.
- **A filename is not an identity.** Case, separators and abbreviations drift between the copy on disk and the register that holds it, so "not in the register by name" over-reports work to do and sends the user to re-file notes that have been filed for days. Match the id the file itself declares, or hash the bytes, and say which key you matched on.
- **After appending to a register, re-read it and prove every row has its file.** A row written for a file that was never copied is worse than a missing row: the register now asserts something untrue and the next session trusts it. Check `row.file exists` across the whole register, not just the rows you added, and report the phantom count as its own number.
- **A mixed folder needs two destinations, not one scheme.** Registered notes belong under the register's structure; unregistered working material (ledgers, logs, run records, reviews) belongs in topic folders of its own. Forcing both through one classification either strands the records in `_review/` or files a log as a note.

## The reconciliation a resumed pass has to show

Three numbers, taken from disk at the start and at the end, and they must close:

| | count |
|---|---|
| in the review folder at the start (own walk) | A |
| filed into a category (journal rows that resolve on disk) | B |
| left in review, each with a reason in the ledger and the reply | C |
| A - B - C | 0 |

Quote the tree's file count and total bytes before and after beside it — equal on both sides is the proof nothing was lost, and it is the only number that catches a file written to the wrong path.

## Verification

Done means the folder on disk matches the category split, the file count is unchanged, nothing was deleted, and the reply gives the three counts plus both ledger paths. The ledger must hold one row per file and its per-category counts must sum to the total shown — a split whose rows you did not enumerate is a summary, not a ledger. A move when the user asked only for a plan is a failure. A plan that leaves most files in `_review/`, or that leaves appointments, education, or client work in one pile, is not done.
