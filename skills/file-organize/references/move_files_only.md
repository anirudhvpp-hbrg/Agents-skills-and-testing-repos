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

## Verification

After moving, verify the operation:
```bash
find "<dest_dir>" -type f | wc -l   # count files moved
find "<source_dir>" -type f | wc -l   # should be zero
```