# Retiring a legacy memory store (absorb, zip, never delete)

Use when the owner asks to "absorb and retire" an old memory folder: LanceDB roots, `.bak-*` copies, older brain trees.

Owner rules that govern every step:
- Retiring means **zip into `C:\Users\aniru\Pruning\<run-id>-retire_<name>\` with a manifest**. Nothing is deleted.
- Removing the originals afterwards is a separate bulk action. Ask for it separately, and accept "let the folders be" as a valid answer.
- Absorbing rows into the brain is also his decision. Present the candidates and do not write them on your own judgement.

## Procedure

1. **Read-only inventory.**
   - `os.walk` each root and record the relative path, bytes, mtime, and placeholder status for every file. A file is a placeholder if its `st_file_attributes` has `0x1000` (offline) or `0x400000` (recall on access) set.
   - Write the inventory to the scratch dir. Summarise by top-level subfolder and by extension.
   - Reading a placeholder hydrates it from the cloud. That is fine for a few GB; say so before running on larger trees.
2. **Diff the curated notes.**
   - Split the old and live `MEMORY.md` / `USER.md` on the section sign `§`.
   - Fuzzy-match each old entry against the live ones with `difflib`. A best ratio under 0.6 means the entry exists only in the old copy; 0.6–0.95 means it was edited since.
   - Old copies of the notes are where entries removed by mistake survive. Check them before claiming anything is lost.
3. **Compare every table against the live brain by normalised-text hash.**
   - Normalise with `" ".join(text.split())`, then sha256.
   - Hash the `text` column of `C:\MITRA\brain` core and sessions shards, and of the archived shards. Open the archived ones with `file:...?mode=ro&immutable=1`.
   - Read LanceDB without touching the harness venv: `uv run --no-project --python 3.13 --with pylance --with pyarrow script.py`, `lance.dataset(path)`, columns minus `vector`.
   - Wrap each dataset *and* each `to_table()` in try/except. `*.lance.corrupt*` directories fail at open or partway through the read, and one failure must not abort the run.
   - Report each table as: in live brain / in archived shards only / in neither.
4. **Classify the "in neither" rows before calling anything lost.**
   - Strip generated fixtures by pattern first ("note N about the board slides and deck number N", editor/tabs preferences, staging ports).
   - What remains goes to the owner as a short list of candidates. Never absorb it silently.
5. **Zip and verify:** `scripts/zip_retire.py <root> [<root>...] --name <name>`.
   - One `.zip` per root, `ZIP_DEFLATED`, `allowZip64`, empty directories kept.
   - Writes `<root>.MANIFEST.csv` (path, bytes, sha256) and `SUMMARY.json`, plus an `absorption-evidence/` folder for step 3's reports.
   - Verification re-reads every member from the zip and compares its sha256 with the source. Report files, source bytes, zip bytes, and `verify_failures` (must be 0).
   - It takes minutes per GB: run it with `background=true`, redirect the output to a file, and read that file.
6. **Prove nothing still uses the old root before proposing removal.**
   - Read the link targets of `$HERMES_HOME/memories`, `sessions` and `session-exports` with `readlink -f`.
   - Grep `config.yaml`, `cron/jobs.json` and `C:\MITRA\tools` for the folder name.
   - Correct any memory note that names the old root as live.
7. **Report, then ask.** Give a table of files / bytes / zip bytes / verify failures per root, plus the zip path, the reference check, and the decisions left (remove originals? absorb candidates? restore notes?).
