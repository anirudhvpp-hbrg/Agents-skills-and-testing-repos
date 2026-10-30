# state.db and review lessons (from the 261029 R-2/R-3 ports)

- Text injected into user turns (e.g. the ponytail block) is stored in `messages.api_content`, not `content`. Search both columns before claiming something is not stored.
- Compacted originals are rows with active=0 (compacted flag may still be 0); compaction also creates active replay duplicates of earlier user/tool rows. Cite originals; count distinct tool calls, not rows.
- Clarify forms live in the assistant tool_calls row; answers in the following tool row. They are stored, cite them.
- Before tagging a fact [SUMMARY], grep stored assistant and tool rows for it; most summary facts are recoverable.
- A table dump scoring itself is embed completeness, not recall. Lead with the independent reviewer's recall on a hand-built claim union; label the script number as a completeness check.
- Scorer must bind value to entity (value after its label, before the next same-class label) AND use a numeric boundary ('15-16h' must not match '16h'); build decoys so equal-value tuples still get one.
- Gate labels must say only what the code checks (M5 fixed-string list, M7 date regex); otherwise the gate is a false self-description.
