# Historical failures and the rule each produced

These happened while building the PwC iBT Decarbonization article (October 29 and 30, 2026). Each row is a rule the skill now enforces or recommends.

| # | What went wrong | Why it mattered | Rule or check |
|---|---|---|---|
| 1 | The first pages named the October 27 file as the latest design. Mail showed a larger file sent October 29. | A stale current-state claim in a client-facing subject | Search mail and the working folder before calling anything "latest"; record date, size, hash (pipeline step 2) |
| 2 | An earlier page listed mail as "not opened" and left it that way. | The gap was disclosed but the decisive source class stayed unread | A decisive source class that is unopened is the first thing to open |
| 3 | The Decarbonization and Climate split was credited to the design. The September 7 email shows the client stated it. | Wrong attribution of a decision | Stated claims need a role, a date and a source of that date (builder check) |
| 4 | A "defect" was reported: the Lead card said 36 hours after the core, and the rows seemed to add to 30. The rows add to 36 once the capstone is counted (1.5 + 28.5 + 6). | A false finding is worse than none | Recompute with every term; enter sums as `checks`; withdraw errors openly |
| 5 | `grep -i erp` matched "interpret", so ERP seemed to appear 14 times. | Wrong coverage count | Use word boundaries; read the matching lines |
| 6 | "About 100 associates" was compared with "35 to 43 people". They had different denominators and sources. | Misleading comparison | Check that two numbers measure the same thing before comparing them |
| 7 | A session count was written "4 + 1 + 9 + 2 = 17" for the Lead track. The sum is 16; module sessions are 10 (the builder's arithmetic check caught it in v1.1). | A wrong figure had been repeated in earlier drafts | Every sum in the article is a `check`; the build fails when it does not hold |
| 8 | A reviewer prescribed a large new wiki structure, a claim ledger for every statement and a maturity ladder. | Over-building against the owner's rule of one simple design | Verify each finding against source; fix the defects; name deferred machinery and the trigger that would justify it |
| 9 | A review's 66/100 score was quoted as if measured. The reviewer could not read the transcripts and had not diffed the attachment. | Judgment presented as measurement | State what the reviewer could and could not check |
| 10 | A file marked "approved" in its own text was treated as an approval. | Filename or text is not an instrument | An approval needs a source that records the approval event |
| 11 | v1.0 produced two editions by filtering one body of prose with a flag, so internal remarks and citations had to be found and deleted. v1.1 reduced this to one article. v1.3 returned to two editions on the owner's instruction, with a different mechanism. | Filtering after writing leaks internal text; a single edition hid the owner's wish for a clean second copy | Two editions are compiled from one data file: audit sections and `[[full: ]]` passages are omitted structurally, the normal edition is composed without the evidence section, and leak checks fail the build |
| 12 | An hours bar chart omitted the capstone segment and a timeline's labels overlapped. | Right text, wrong picture | Segment-sum checks, overlap checks, and viewing the render |
| 13 | A script written to `$TMPDIR` was not found by Windows Python; a long heredoc broke the shell. | Lost time and half-written files | Use explicit scratch paths; write scripts with the file tool |
| 14 | A client-secret file arrived although a valid Gmail token already existed. | Needless handling of a secret | Check authentication before using any credential file; never echo it |
| 15 | A short instruction ("that") was treated as ambiguous. | A stalled turn | State the reading taken and proceed; ask only when the choice is costly |
