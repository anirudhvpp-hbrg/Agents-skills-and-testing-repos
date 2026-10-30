# Proving a pack is readable, not just complete

Counting files proves nothing was lost. It does not prove a stranger can use the tree. The owner's
question before sending is "is everything in the right place and can someone else follow it" — answer
that with a reader who never watched the build.

## The panel

Three parties. Two of them never talk to each other.

1. **Blind question writer.** Point it at the folder tree and the index only, and ask for 14-18
   questions a colleague about to receive the pack might ask, with no answers. Instruct it to include
   deliberately awkward ones: which of two same-named files is current, where does something with no
   obvious home sit, how many subjects have no history folder, name two files that break the stated
   naming rule. Say "answerable from folder names, filenames and the index, not from your own domain
   knowledge" — otherwise the questions test the model, not the tree.
2. **Two independent reviewers.** Give both the same question set plus a different audit focus:
   one on organisation (does the scheme hold everywhere, is the index accurate, what is misfiled or
   mislabelled), one on coverage (does each subject hold what the engagement actually produced, what
   is thin or missing, what is duplicated). Neither may see the other's work.
3. **You grade.** You hold the answer key and the disk.

Ask for a fixed shape from each reviewer: answer every question with the evidence path, mark any
question whose premise is wrong, then findings with severity and a concrete fix, then a
`changes_required` verdict. Schema-enforce it so the answers stay comparable.

## What the panel actually buys you

- **Agreement is the legibility score.** Two reviewers reaching the same answer for 17 of 18
  questions, from names alone, is evidence the scheme works. A question both got wrong is a defect in
  the tree, not in the reviewers.
- **Divergence finds the real ambiguity.** Where they split, the tree is genuinely undecidable — one
  spotted three competing lab workbooks where the other accepted the question's premise of two.
- **Both flagging the same file is a defect confirmation.** Two independent reads naming the same
  "current file may be the wrong one" is enough to put it on the index cover as a question for the
owner rather than to guess.
- **They find your own labels.** The panel surfaced eleven files marked `(duplicate ...)` that were
  all different, two unique files inside a folder the index called duplicate-only, and two documents
  whose filenames described the wrong side of an exchange (a file called `Question-responses` holding
  the client's questions). None of that shows up in any hash or count check.

## Verify every claim before acting

The findings are self-reports. Reviewers quote paths that read right and do not exist, and sizes that
are approximate. Before any fix: `os.path.exists`, hash the pair, count the rows. Of a dozen findings,
expect the substance to hold and the specimen to be approximate — fix what the disk confirms and say
in the reply which claim you could not reproduce.

## What you cannot resolve, state

Some findings are real and undecidable from the tree: a file named `FINAL_v2` sitting beside `v3` in
its own history folder, a filename that says v6 while the document masthead says V5.1. Do not pick
one silently. Put them on the front page of the index as open questions for the owner, and say the
same in the reply. A stated ambiguity survives review; a guessed promotion gets caught by the client.

## Close the loop in the index

The index should say it was audited and what changed because of it — which sections were corrected,
which findings were applied, which two questions remain open. That is how the next reader knows the
document was tested rather than written.
