# Assembly skeleton

Keep every part as a file in the scratch folder, assemble in code, write both versions.

```text
parts/
  glossary.md      rows tagged {INT} are internal-only; strip the tag for internal, drop the row for external
  program.md       program reference with @@P@@ as the section prefix
  enrich_data.py   dicts: section intros, per-part 'what this answers' lines, milestone plain-terms, ask-to-program mapping
  build.py         enrich -> strip tags/sources -> first-use expansion -> internal + external strings
  build_folder.py  run build.py (runpy), fence-aware heading split, renumber, cross-ref rules, write folder + FINAL files
```

Helpers worth reusing:

- `split_at(text, level)`: split on headings of one level while tracking code fences (log blocks contain lines starting with `## `).
- `renum(text, old, new, delta)`: rewrite `### old.N ` headings to `new.N ` and push the level down by `delta`.
- `strip_tags`: remove evidence tags in parentheses and a Label column from tables (find the header cell, drop that index in every row of the table).
- `first_use(text, marker)`: first non-fenced, non-heading, non-table line containing the pattern gets the long form, unless the long form already appears earlier.
- Per-version header block and README that state where the glossary is.

Checks to print after the build: lines, words, mermaid count, fence parity, leftover `[[`, `@@`, evidence-tag words, external leak regex, the set of `section N` references.
