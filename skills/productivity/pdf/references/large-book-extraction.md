# Reading a whole book (hundreds to 1,000+ pages) for knowledge extraction

Use when the user asks to "read and learn from" one or more long PDFs (textbooks, manuals) and the result must cover
the full text, not a sample.

## Procedure

1. **Extract with poppler, into a native scratch path.** `pdftotext -layout in.pdf "$TMPDIR/<job>/name.txt"`.
   pdftotext is a native Windows binary: give it a `C:/...` path; MSYS `/tmp` paths fail with "Couldn't open text
   file". Page count = number of form feeds: `grep -c $'\f' name.txt`.
2. **Identify the book from its first lines, not its filename.** `sed -n '1,60p'` — filenames lie (a file called
   "Advanced Math.pdf" can be an entire deep-learning textbook). Report the real title to the user.
3. **Get the chapter map.** Grep the TOC (`^\s{3,8}[0-9]{1,2}(\.[0-9]+)? [A-Z]`) and then the body headings with
   line numbers; appendices often hold the densest math and are easy to miss because they are listed without page
   numbers.
4. **Shrink before splitting.** Collapse whitespace and drop blank lines
   (`sed -e 's/[[:space:]]\+/ /g' -e 's/^ //' | grep -v '^\s*$'`); `-layout` output is ~25-30% padding.
5. **Split on chapter boundaries into ~200-350 KB chunks** (`sed -n 'A,Bp'`), at most 10 chunks so one parallel
   delegation covers everything. Skip only parts with no content for the goal (cloud setup appendices, references)
   and say so in the coverage report.
6. **Fan out one subagent per chunk** (`delegate_task`, background). Each context must carry: the absolute chunk
   path, the book and chapter list, "read the WHOLE file with read_file paging ~1500 lines per call; do not
   sample", what to skip (code listings, framework APIs, printed outputs), a fixed per-entry schema, the output path
   `<job>/out/<ID>.md`, the domain context the mapping needs (children know nothing of the conversation), "never
   invent; flag garbled equations", and a closing Coverage section (line range read, entry count, skips).
7. **End the turn** with a one-line status; merge only when all children report.
8. **Merge and verify yourself.** Check every out file exists and its Coverage line range matches the chunk; count
   entries in code; dedupe concepts that appear in several chunks into one entry citing both sources; then write the
   consolidated result where the user's task needs it (a skill reference, a registry, a document).

## Pitfalls

- pdftotext flattens equations (subscripts, fractions, Greek letters lost or reordered). Reconstruct from the prose
  and label reconstructed equations; never present a guessed formula as the book's.
- A child's "done" is a self-report: confirm the file and its coverage before telling the user the book was read.
