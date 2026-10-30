# Moving Files Only

When a task requires moving items from one folder to another, ensure that only regular files are selected. Sub‑folders must remain untouched to preserve directory structure.

## Recommended command patterns

- **POSIX `find`**
  ```bash
  find "<source_dir>" -type f -exec mv -t "<dest_dir>" {} +
  ```
  - `-type f` guarantees only files are matched.
  - `-exec mv -t "<dest_dir>" {} +` moves all found files in batches for efficiency.

- **Highway utility** (preferred for large sets on Windows)
  ```bash
  highway --move --pairs "<source_dir>/**/*.?*=><dest_dir>"
  ```
  - Use a glob that expands to files only (`**/*` matches files, not directories).
  - The `--move` flag moves, `--pairs` maps each source to the destination.
  - Add `--hydrate --verify hash` to ensure content integrity when moving from Dropbox placeholders.

## Pitfalls to avoid

- **Accidentally moving a folder**: Omitting `-type f` or using a glob that includes directories will cause entire sub‑trees to be relocated, breaking the expected hierarchy.
- **Self‑move**: Ensure the destination directory is not a sub‑directory of the source; otherwise the command may attempt to move the folder into itself and fail.
- **Empty‑folder handling**: After moving files, handle any newly‑empty directories separately (see the `file-organize` skill’s empty‑folder pitfall).

## When the unit is a directory, not a file

File-only selection is for sweeping a pile into buckets. The opposite case is just as common: a
build tree, a git working copy, a generated site or an assembled submission pack is one object, and
splitting its files scatters it. Decide per subject which it is:

- **Move the directory whole** when it holds its own structure (`.git`, `_build/`, `scripts/`,
  `docs/adr/`), or when the owner receives it as a set. One `os.replace(dir, dst)` on the same volume
  is instant and keeps every internal path valid; git repos keep working afterwards.
- **Never sort inside a repo or a build output.** Re-homing its files breaks the tree and gains
  nothing the owner asked for. Say in the index which level you sorted and which you left to the
  project.
- An applier shared between both cases must accept directory sources: `os.path.exists(src)`, not
  `os.path.isfile(src)`, and skip the size check when the destination is a directory.
- Verify a directory move by the files it contains: count files and total bytes across the whole
  moved tree before and after. A directory has no size of its own, and a count that closes is the
  only proof a subfolder was not left behind.

## Verification

After moving, verify the operation:
```bash
find "<dest_dir>" -type f | wc -l   # count files moved
find "<source_dir>" -type f | wc -l   # should be zero
```