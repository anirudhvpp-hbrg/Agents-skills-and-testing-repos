# Maintaining the Skill Library

Maintenance moves that are not authoring: folding duplicate skills into one umbrella, editing a skill's own files without corrupting them, and retiring what gets absorbed.

---

## 1. Consolidating duplicate skills into one umbrella

Use when two or more skills restate the same class of task — "merge X into Y", "there should be one approach for Z", or the same name stem appears twice in `skills_list()`.

1. **Inventory before judging.** `skills_list()` for names, then size every file in each candidate (`find <skill-dir> -type f -exec stat -c '%8s %n' {} +` through `terminal`). A much smaller sibling is usually a thinner restatement — but confirm it: a 3 KB skill can still own the only runnable checker in the family.
2. **Read every file of the absorbed skill in full** (`skill_view(name)`, then each `file_path`) and map each part against the umbrella's existing references. Content the umbrella already covers is dropped, never appended. A second copy of a rule is the sediment that makes a library unreliable, and the two copies then drift.
3. **Port only the unique artefacts**, into the umbrella's own directories: checker, auditor or generator → `scripts/`; decision table or domain depth → `references/`. Then add one pointer line per new file to the umbrella's reference list, or the file is invisible to every future session.
4. **Fold the absorbed skill's trigger phrases verbatim into the umbrella's `When to Use`**, plus one line naming what was absorbed. Routing lives in the words the owner actually types ("write self-sustaining notes", "mathize this", "audit these artifacts"); those words vanish with the deleted directory, so the umbrella must now carry them.
5. **Calibrate a ported checker against real artefacts before calling it a gate.** Run it over the existing corpus: if it fails most real files, decide which is true — checker miscalibrated, or the doctrine being violated — and label the output accordingly (hard gate vs advisory). Report the pass ratio and the specific invariants the failures lack, never just an exit code.
6. **Retire the originals through the shelf, never `rm -r`:**
   ```
   python C:/MITRA/tools/to_delete.py <skill-dir> [<skill-dir> ...] \
     --reason "absorbed into <umbrella> as the single <class> approach" \
     --batch "<absorbed>-into-<umbrella>"
   ```
   It zips, sha256-verifies every entry, then removes the sources and writes a `DELETION-LOG.csv` row. Retiring more than one skill is a bulk action: get the owner's approval first, and explicitly report any skill you retired that was not named in the request, with the zip path that restores it.
7. **Verify:** `skills_list(category=...)` shows the umbrella alone, `skill_view(umbrella)` returns the new files under `linked_files`, and the ported script runs once against a real input.

---

## 2. Editing a skill's files without corrupting them

- **Never build a backslash-containing replacement through bash into `python -c` or a heredoc.** Bash halves the escapes and Python then interprets them: `\frac` arrives as a form feed (`\x0c`), `\right` as a line break plus a stray fragment. Build backslashes from `chr(92)`, or write a small `.py` with `write_file` and run it.
- **Verify byte surgery with `read_bytes()`, not stdout.** On a Windows console `print()` turns `\n` into `\r\n`, so doubled CRs in the output are usually the console, not the file. Assert instead: lone `\n` count is 0, `b"\x0c"` count is 0, and everything outside the intended span is unchanged.
- **Do not trust the fuzzy match on CRLF lines.** The patch tool may insert at a near-miss boundary instead of replacing the line, duplicating its tail. For math, tables or anything with escapes, read the bytes and splice by `bytes.index()` on stable anchors.
- **Respect the write guards:** `skill_manage` refuses to patch a skill that has not been `skill_view`ed in the same session, and refuses to overwrite an existing skill file that has not been read. Load first, write second — one refusal, then reload, not a retry loop.
- **Act on the lint advisories instead of accepting them:** description over ~60 chars loses routing signal past the index truncation, and an oversized body means depth that belongs in `references/`.
