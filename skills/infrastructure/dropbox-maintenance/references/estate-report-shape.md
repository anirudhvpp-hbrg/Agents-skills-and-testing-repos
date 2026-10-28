# Estate report shape — turning measurements into a document

Use when the ask is *"review all of this / do a detailed data analysis / publish it as a Markdown file"* rather
than "why is it slow". A diagnosis answers a question; this produces an artefact the owner keeps, forwards and
re-reads, so the standard is different: every claim carries a number, every number has a source on disk, and the
limits are stated by you before the reader finds them.

## Skeleton, in this order

**0. Answers on one page.** One short block per question the user actually asked — their order, their wording,
including the one they phrased ambiguously (answer both readings and say which is which). Each block carries the
one number that settles it. Many readers stop here, and the rest of the document is the proof.

**1. Method, and what I did not measure.** A table of sources: what each gave, what its limit is (rolling buffer,
stale timestamp, permission errors, placeholder hydration). Then an explicit *not verified* list, each item with
the reason. A number produced at 16:45 and quoted at 22:15 gets its timestamp.

**2. One section per question.** Tables first, prose second, in the same order as section 0. Derived figures
(percentages, ratios, sums) are computed from the table, never asserted beside it — a reader who adds a column up
and gets a different total stops trusting the document.

**3. History, when the question implies it.** Date, event, evidence, resolution. Ordered oldest first. The pattern
across rows is the finding; write it as one sentence under the table.

**4. What is broken right now.** Separated from the history and from the recommendations, marked *reported, not
fixed*, each with the one-line fix and the question the owner has to answer. Do not repair the owner's tooling
inside a reporting task — a report that also mutates the estate cannot be re-run to confirm itself.

**5. What to do, ranked.** Entries removed / risk removed per unit of effort, with an effort column the owner can
argue with. Say what the count becomes after the first few steps, not "this should help".

**6. Appendices.** The data files you wrote, where they live, the commands to regenerate them, and the definitions
of every term a table depends on (entry, cache tree, machine class, placeholder, inference).

## Evidence discipline

- **Three labels, used consistently: measured, read, (inference).** A name+size duplicate figure is a *floor*, not a
total. A gap between account usage and local bytes is inference. A number you carried from an earlier run says
when it was taken.
- **Every number traceable to a file the reader can open.** Save the walk JSON, the copied client database and the
typed distributions next to the report; list them in an appendix with byte sizes.
- **Never let the report restate the conversation.** The reader may not have the chat, and the chat will not be
  there when the file is re-opened next month.
- **Quote both forms when a metric has two defensible definitions** (strict vs union placeholder mask, logical vs
  hydrated bytes, files vs entries) and name which one each table uses.
- **Say what you did not check in the same voice as what you did.** "The account usage was not re-queried tonight"
  costs one line and protects every other line.

## Delivery

- **Resolve the Desktop; do not assume `~/Desktop`.** On OneDrive-redirected Windows accounts the shell folder is
  `OneDrive\Desktop` and `ls ~/Desktop` fails. `powershell -NoProfile -Command "[Environment]::GetFolderPath('Desktop')"`
  answers it in one call.
- **Publish two identical copies**: the Desktop one the user asked for, and a durable one in the folder that already
  holds this class of document (for this estate: `Dropbox\1. All Important Docs\2. Notes and Knowledge\Infrastructure
  Diagnostics\`, with a `data-<date>\` subfolder for the evidence files). Verify with `cmp` and say both paths.
- **Patch the copy after any late edit**, or the two diverge and the durable copy becomes the stale one.
- **The chat reply is five bullets and the absolute path**, not a summary of the document. The document is the
  deliverable; the reply is its cover note.

## Failures this shape prevents

- A verdict section written last, so the reader has to reach the end to learn the answer.
- Percentages that do not add to 100 because they were computed from different denominators in different sections.
- A "complete" analysis built on one traversal of a tree whose placeholders made a second traversal return different
  totals.
- Recommendations that quietly require the owner to approve a deletion.
