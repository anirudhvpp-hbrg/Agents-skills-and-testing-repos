# Retiring a shell tree into two folders

Use when a mixed tree — a few real files inside thousands of empty directories — has to leave its
current home: "move the files to a single folder and the empty folders tree to another".

## Choose the two destinations by risk, not by tidiness

- **Files the dedupe check says are the only copy go into the synced shelf**, not onto the Desktop:
  `Dropbox\1. All Important Docs\<ISO date> <what> recover\`. A Desktop folder is a working copy; a file
  that exists nowhere else on the box belongs where it syncs, and saying that out loud is part of the answer.
- **The empty skeleton goes to a local folder on the same volume** — `Desktop\<Name>_EmptyTree`. Never
  inside Dropbox: a few thousand empty directories cost the syncer a full index pass and buy nothing. The
  skeleton is a record, not content, so it stays local until the owner decides to collapse it.
- **Junk travels with the files and stays visible in the flat folder.** Installers, git plumbing and
  `*.env.example` are files too; removing them is a separate approved `to_delete.py` batch. Report their
  count and byte share so the owner can decide in one line.

## Order that cannot lose a file

1. Enumerate with `os.walk`, count files and bytes, and list basename collisions before anything moves.
2. Move each file with `shutil.move` into the flat destination, hashing sha256 before and after. Any
   mismatch is a failure for that file — never report the batch as verified because the moves returned.
3. Write `_FILE-MAP.csv` into the destination: `flat_name, original_relative_path, bytes, sha256, verified`.
   Flattening destroys provenance; this one file is what restores it, and it is the deliverable as much as
   the files are.
4. Only once the source holds zero files, `os.rename(src, tree_dest)` — same volume, instant, no walk and no
   copy of 4,000 directories.
5. Verify all five: destination file count equals moved count; map rows equal moved count; every `verified`
   is `yes`; `find <tree_dest> -type f | wc -l` is 0; the source path no longer exists; the directory count
   is unchanged.

## Pitfalls

- **Flattening collides.** Two files named `HEAD` (`.git\HEAD` and `.git\logs\HEAD`) need the parent
  directory as a prefix (`logs__HEAD`); hold a case-insensitive set of used names, because these volumes
  are `ignorecase` and `HEAD`/`head` will clobber each other.
- **`ls | wc -l` stops being a file count the moment the map CSV lands beside the files.** Count with
  `find <dir> -maxdepth 1 -type f ! -name '_FILE-MAP.csv' | wc -l` and reconcile against the map rows.
- **Report bytes from the summed map column, not `du`.** 132,019,889 bytes prints as `127M`, and quoting
  both without explanation reads as an error in the report.
- **The bash session's cwd may be the folder you just moved away.** Every later command then fails with
  `cd: <path>: No such file or directory` and exit 126, which looks like a broken shell rather than a
  missing directory — pass `workdir` on the next call, or `cd "$HOME"` first.
- **Keep both members of a byte-identical duplicate pair** under their own flat names. Dropping one is a
  delete, and the pair is often the only evidence that a file was revised.
