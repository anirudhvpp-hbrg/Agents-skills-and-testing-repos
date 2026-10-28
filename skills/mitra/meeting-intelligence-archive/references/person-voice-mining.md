# Mining one person's voice, methods and thinking from the archive

Use this for asks like "how does X speak, think or write", "extract X's methodologies", or "make it sound like X". The person is usually Anirudh. The output is one of two things: a reading shown in the chat before the user decides the next step, or a set of per-batch files that later feed a profile.

## What Anirudh wants extracted

These preferences are standing. Apply them from the first pass.

- **Leave out spoken tics and language statistics.** Fillers, tag questions ("right?", "see", "theek hai"), repetition, counts of code-switching and profanity are not the profile.
- **Write the profile in English.** When you quote a line that was spoken in Hindi, give an English rendering marked `[tr]` and keep the `HH:MM` so it can be checked.
- **Look for how he thinks:**
  - framing moves: how he recasts a problem before solving it;
  - mental models: models he names and models he only uses;
  - equations and quantitative rules: each written with defined variables and units, and labelled STATED (he says the formula or the numbers) or DERIVED (reconstructed from the numbers he uses), with his actual numbers;
  - frameworks and architectures: components in order, plus the logic linking them;
  - approach procedures: trigger, then steps, then output, then his stated reason;
  - introspection: his self-model, principles, lessons, how he judges himself and his team;
  - what he rejects, and why.
- **No shortcuts.** Readers read every line of every file. They do not sample or skim. He asks for long, detailed transcripts and checks whether the analysis covered them.
- **Leave out personal disclosures** (health, family, money), even when they are attributable.

## Step 1 - build the attributable pool from the normalised files

Only `resolved` and `partial` transcripts that have a normalised file qualify. In those files the body already carries names (`HH:MM Anirudh: ...`), so count the person's words by matching the name at the start of each line:

```python
import csv, re, os
rows = list(csv.DictReader(open("meta/manifest.csv", encoding="utf-8", errors="replace")))
cands = []
for r in rows:
    p = r["normalized_path"]
    if r["kind"] != "transcript" or r["attribution"] not in ("resolved", "partial") or not p or not os.path.exists(p):
        continue
    a = t = 0
    for line in open(p, encoding="utf-8", errors="replace"):
        m = re.match(r"\d{1,2}:\d{2}\s+([^:]{1,40}):\s*(.*)", line)
        if not m: continue
        w = len(m.group(2).split()); t += w
        if m.group(1).strip().lower().startswith("anirudh"): a += w
    if a: cands.append(dict(aw=a, tw=t, date=r["date"], client=r["client"], att=r["attribution"], title=r["title"], p=p))
```

Run it from the archive root, because `normalized_path` is relative. Save `cands` as JSON in scratch, so each later pass selects from the same pool. The saved `p` stays relative: prefix the archive root before comparing it with the absolute paths in earlier sample lists, or the "already read" subtraction silently removes nothing (or everything).

Two checks before selecting:

- **Deduplicate.** The same meeting is often captured twice under different titles. Hash a slice of the body words with speaker labels stripped (for example words 200-500) and keep one file per hash.
- **Exclude files already read** in an earlier pass. Hold the list of paths and subtract it from the pool.

## Step 2 - choose the sample

The labels are weaker than the word `resolved` suggests:

- every attribution row was mapped by pattern, at low or no confidence;
- in a first pass, about one in five "resolved" dialogue files had his label mostly on someone else (a sourcing head, a CAM, a client), and about a third more mixed client lines under his name;
- in files where his share of words is 95-100%, every voice was collapsed onto his name. Count these before reading (aw/tw from the sample list), because a sample dominated by them makes all later spoken evidence depend on reader judgement. In one wave they were 57 of 100 files, against 16 of 100 in a wave chosen with the 0.25-0.85 share filter;
- the non-Anirudh label is often the wrong person too ("Raghav" carried Sharanya or Digvijay, "Arjun" carried the trainer Dr. Arpit). Identify it from greetings and replies ("Hi, Dr. Arpit." / "Correct, Saranya."), because a mislabelled other speaker hides who his lines answer;
- long single lines sometimes merge several speakers' turns. Split them by content and flag any quote taken from them;
- about one file in ten is UNUSABLE because his label sits on a colleague or client while his real voice is on an unlabelled speaker. Report those files to him as candidates for an `attribution.csv` fix, which needs his OK; never mine the unlabelled lines.

Pick the sample to fit the ask:

- **First reading (about 20 files):** keep files where his share is roughly 0.25 to 0.85 and he speaks at least 2,500 words. Choose for range, not size: client discovery, design review, commercials, coaching, team accountability, escalation, and public-sector pitches, spread across the months available.
- **Large sample ("100 more, long and detailed"):** take the longest remaining files by his word count, including the 100%-labelled ones. Those files are only usable when readers filter line by line and give every file a verdict (see Step 3). State up front how many of the selected files carry 100% labels.
- Write the chosen list (index, date, attribution, his words / total words, absolute path) to a file in the output folder. Readers and the later check both work from that one list.

## Step 3 - read in parallel, with a brief file

Put the instructions in a brief file (`BRIEF.md`) inside the output folder, and give each reader only three things: the brief path, its file list, and its output path. This keeps the dispatch short, and every wave reads the same rules.

The brief must require:

- **Attribution, line by line.** A line counts as his only if the label is his AND the content fits him: he speaks as the solution designer or solutioning lead, or defends his own design or costing. Exclude lines that address "Anirudh" by name, speak as the client, CAM, trainer or vendor, or use feminine Hindi verb forms for the speaker. Never infer that an other-labelled line is his.
- **A verdict for every file:** RELIABLE, MIXED or UNUSABLE, with the evidence lines and the count of lines used.
- **Quotes word for word** with file number and `HH:MM`; Hindi lines rendered in English and marked `[tr]`.
- **The extraction headings** from "What Anirudh wants extracted" above, plus the earlier picture to confirm, extend or contradict. Readers should not simply repeat that picture.
- **Incremental writes.** The reader writes its full findings to its output file after each transcript, so progress survives a timeout. Its final answer is a 400-700-word summary.

Sizing and dispatch:

- About five files per reader, and around 40k words of transcript per reader.
- Assign files round-robin from the size-sorted list (reader g gets items g, g+N, g+2N, and so on), so each reader gets a similar load. Taking consecutive slices gives the first reader all the largest files.
- Ten readers at a time is the concurrency cap. Send 100 files as two waves of ten readers; launch the second wave when the first returns.

## Step 4 - the output folder

Write every artefact straight into `C:\Users\aniru\Downloads\Mitra Artifacts\<YYYY-MM-DD>_<Subject>\`: the brief, the sample list, and each batch file. Do not stage in a scratch folder. He expects his work products in Mitra Artifacts, and moving the folder while readers are still running means redirecting each one in flight and then reconciling the files they wrote late.

If the path does change mid-run:

1. Copy the existing files to the new folder.
2. Steer each running reader to the new path, telling it to carry over anything it already wrote.
3. When the wave finishes, compare old and new before removing the old folder.

## Step 5 - check before presenting

A reader's report of its own work is not evidence. Before anything reaches the user:

1. Check the returned quotes against the normalised folder. Quick pass: grep about 15 by their first 40 characters. Audit pass: take a seeded sample of about 30 per reader group. Split each quote on "..." and "…", fuzzy-match every fragment against windows of 3 consecutive lines, and skip `[tr]` translations. Readers splice across turns, so single-line exact matching reports about 4x too many quotes as "not found". Confirm that the matching line is labelled with his name, and report verbatim, partial, not-found and wrong-speaker rates with Wilson intervals.
2. Drop any quote that does not match.
3. Merge the readings. A pattern seen in three or more files becomes a candidate rule. A one-off stays an observation.
4. Count the UNUSABLE and MIXED verdicts and report them.

## Step 6 - present the reading

If he asks to see the understanding in the chat first, the reply is the deliverable. Do not write a file, and do not edit the Anirudh Model.

1. Open with the coverage: files read, words read, how many files were usable, attribution confidence, the date span.
2. Then give, in this order: how he thinks (framing and mental models), how he works (procedures and equations), what he wants written documents to look like, and what he rejects.
3. Close with the decision he has to make, offered as choices with a recommendation.

## Step 7 - from reading to a voice engine ("make it sound and write like me")

When he asks for the voice as "equations" or a "deterministic engine", he means formulas of articulation (how he frames, orders, counts, contrasts, closes), not costing formulas. Costing equations are secondary material. Sequence:

1. **Inventory the earlier specs first.** He has built voice specs before, mostly on the E: drive (search for `anigenome*`, `*voice-dna*`, `anistyle*`, `First-Shot*`, `igris_*`). Read them and extend them; do not start from zero. Reconcile in a table (kept / changed / rejected, with the reason), and remove any spoken tic those specs allowed ("See —", "Right?"): his standing rule outranks the older spec.
2. **Present a first-cut approach before writing anything** when he asks for one, and settle conflicts with the older specs in that message.
3. **Get the written voice from his Sent mail** (google-workspace, "Bulk export of a mailbox folder"). Speech alone over-represents tics and questions.
4. **Build it as plan -> fill -> check, all deterministic except the fill:**
   - a feature extractor that is a pure function of text (sentence length, first-sentence length, contrast / reason / count-announce / reframe rates, numbers with units, hedges, lists, greeting, sign-off, LLM-isms, spelling);
   - bands per register (client vs internal: external recipient domains) fitted as p10-p90 on a deterministic 80/20 split by md5(id);
   - a grammar of slot orders per intent (proposal cover, commercial, escalation, delegation, review, follow-up, scheduling, position note), plus his measured opener and closer banks;
   - a prompt builder that any LLM can fill using facts only, with `[CONFIRM: x]` for anything missing;
   - a checker with hard rules (no tics or Hindi, no "guarantee", no "!", no pleasantry opener, no LLM-isms, point in sentence one) and shape checks scored against the bands.
5. **Measure the speech-to-writing transfer.** Compute every operator rate in his attributed speech and in his mail. The engine cuts what writing drops (tics, Hindi) and turns questions into numbered asks. It may restore reasons, which are denser in speech than in mail, but only as a good-writing rule (see the control below).
   - **Compute spoken rates from raw lines, never from reader-picked quotes.** Take every line labelled as him in files the readers judged RELIABLE (English lines only). Quotes picked by readers over-sample notable moves: they inflated contrast about 2x and numbers about 3x against the raw baseline.
   - **Run the within-meeting control before calling any spoken trait his.** Compare his labelled lines with the other speakers' lines in the same meetings, using a paired Wilcoxon test per meeting. Only traits that beat the room are his signature. Measured: reframing and count-announcing are his. Contrast pairs and reason-giving are not, because the room uses them at the same rate. A raw rate with no room comparison describes the meeting genre, not him.
   - **Check stability with many random split-halves (about 200), not one odd/even split.** A single split can agree by luck. Fit a band only for metrics whose median half-to-half gap is about 10% or less. In practice that means I-share, sentence length, question rate and "you"; most operator rates swing 12-35%.
6. **Validate before claiming the voice is reproduced:**
   - his holdout mail vs mail written to him (the quoted tails), reporting pass rates with Wilson intervals, Fisher p, and AUC with a bootstrap CI;
   - a lexical fingerprint (log-odds with an informative Dirichlet prior, document-frequency counts, names and header tokens stripped). Strip `From:/Sent:/To:/Subject:` lines and signatures from the comparison set first, or header tokens inflate AUC to a meaningless ~0.99;
   - **Fit every threshold on training data only.** That includes the fingerprint's pass threshold. Setting it at a percentile of his holdout leaks the test set. Score the contrast set on its own held-out split too, because others' training mail is in-sample for the fingerprint.
   - **Clean the contrast set.** Remove every "others" mail that contains a sentence identical to one of his (8+ words). Forwards and reused text put his own words in about 1 in 10 contrast mails.
   - **Fix one deterministic contrast split (md5 of the id, the same rule as his mail) before any feature search,** and use it for discovery, fitting and validation alike. Discovering features on a different random split lets part of the later holdout into the discovery set, and the gain then has to be reported as possibly optimistic.
   - **Ablate and score per check.** Report AUC with and without the fingerprint, and each check's his-vs-others pass difference with a p-value. Checks that everyone passes (no tics, no "guarantee", no LLM-isms) are good-writing safety rails with no voice signal, so label them that way. The hand rules alone scored about 0.59 AUC; the fingerprint carried the separation.
   - **Train an independent stylometric discriminator** on training mail only (character 2-4-grams with names and client names masked, plus a function-word model), with cross-validation, and test it on both holdouts. Use it to score engine and generic drafts, so the engine is not graded only by its own checker. Inspect its top features: when they are domain words (design, mentor), the signal is topic, and a topic-controlled test is needed before calling it style.
   - **Search for what the extractor misses.** Test candidate features it does not measure (colons, ampersands, slashes, percent signs, question marks, modal verbs, stock phrases such as "as discussed") with Mann-Whitney and BH correction, then confirm the direction on the holdout. His plain-sentence style showed up as using far less punctuation shorthand than others.
   - one engine-planned draft vs one generic-LLM draft on the same facts is an anecdote. A real competence test uses about 20 holdout-derived briefs, drafts from two different LLMs, and a paired permutation test;
   - state plainly that the deciding test is a blind A/B where he picks his own mail, and that it is not done until he has done it.
7. **Grow it with a test wave, not another free reading.** For more transcripts, give readers the engine's operator IDs (O1...) and framing IDs (F1...) in a brief addendum, and ask per file for confirmed operators, NEW moves (only repeated habits), COUNTER-evidence to engine rules, and register shifts, plus a JSONL line per instance (`file, hhmm, op, register, quote`). The JSONL lets you measure whether operator rates stabilise, which is the honest answer to "does the engine mature". Then merge in this order:
   1. **Verify outputs from disk.** Count lines and files in every `ops-*.jsonl` and `batch-*.md` before merging; a delegation summary can be lost or overstated.
   2. **Measure the reader effect before trusting counts.** Run Kruskal-Wallis on per-file operator rates (per 1k of his words) across reader groups. Different readers coded the same operators at 2-3x different rates, so operator counts measure the reader as well as him. Prefer regex rates on raw lines for anything quantitative, and use reader codes only for discovering moves.
   3. **Cluster NEW moves deterministically.** Ten readers coin hundreds of names for a few dozen habits, so map names to families with keyword lists in code and report how many instances stay unclustered.
   4. **Fix the promotion rule before you look:** PROMOTE at >= 6 transcripts across >= 4 reader groups, WATCH at >= 3 transcripts, otherwise DROP.
   5. **Transfer test before a spoken move enters the writing engine.** Write a surface-marker regex per move. Compare the share of his mails containing it with the share of mail written to him (Fisher exact), and correct across all moves tested (Benjamini-Hochberg). Admit a move only at q < 0.05. A raw ratio of 1.5x on 4-35 mails out of about 400 does not survive correction, so keep such moves as hypotheses in the prompt, labelled untested, until more mail exists. Moves he never writes (self-posed "the answer is", "to be honest", "yes or no?") become hard bans in writing instead.
   6. **Validate any new hard check on his own mail first.** It must pass on 100% of his holdout, or it is a band, not a rule. Example: no per-hour rate, margin or buffer in client mail holds across all his client mail while he writes these freely internally.
   7. **Counter-evidence is a condition, not a reversal.** Tabulate confirming vs breaking instances per rule by register. Point-first breaks in roughly half his spoken openings but holds in his mail, so it stays a writing rule labelled as such.
   8. **Snapshot the previous version into `engine\v<N>_snapshot\`** (code, bands, fingerprint, validation, guide), rerun `validate`, and report the before/after (pass rate and AUC with CIs, AUC without the fingerprint) plus a CHANGES file: corrected, added, spoken-only, conditioned, saturation verdict. Claim saturation only from a learning curve: refit the bands on 25/50/75/100% of training mail and show that the bands and the holdout pass rate stop moving. Bands that did not move after one wave are not evidence on their own.
8. **Test the older specs' rules descriptively, not just reconcile them.** Run each written-voice claim from the guide and from the E: specs on his mail as client vs internal vs others (Fisher). Some are ideals he does not practise. For example, "ask in line one" appears in 25% of his mail, less than others', and "close on an ask or date" appears in 43%. Move such rules out of the scored checks into a reported-only IDEAL tier, so his own mail stops failing for the aspiration.
9. **Write the guide as one complete version, never as stacked addenda.** When he says "write the full" after an audit, he means a rewritten guide plus engine with every finding applied.
   - Tag every claim [VALIDATED] / [MEASURED] / [REGISTER] / [CANDIDATE] / [REFUTED], with its numbers.
   - Keep the old guide in the snapshot.
   - Put a v-old vs v-new table with CIs in section 0.
   - Add a section on where he breaks his own rules, so the model does not flatter him.
   - Name the caveats in the body: the features found during the audit, and the lack of an independent checker.
   - If `write_file` refuses to overwrite a long file read in pages, write the new version to a temp file, `mv` it over the original (the snapshot is the backup), and confirm with `cmp` against the snapshot.
10. Save the guide, the engine code, the fitted bands, the audit scripts and the examples in one dated folder in Mitra Artifacts, with a file map, plus a date-prefixed copy of the guide at the Mitra Artifacts root.

## Limits to state every time

- The labels are pattern-mapped at low confidence: what you report is strong evidence, not proof.
- Attributable transcripts cover only part of the year, so the profile says nothing about other periods.
- Speech is not writing. His written voice needs his sent emails, proposals and HTML decks. Writing should be his spoken structure (verdict, numbered points, numbers with their basis, a closing line), not a transcript of his speech.
