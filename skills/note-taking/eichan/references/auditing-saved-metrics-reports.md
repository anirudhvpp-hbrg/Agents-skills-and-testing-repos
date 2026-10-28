# Auditing a Saved Metrics Report

A folder of saved reports — benchmark output, evaluation JSON, a lab run, a scoring sheet — usually arrives with a
headline number and no harness. The job is to decide which of its numbers can support a claim and which cannot,
without re-running anything. Do this before writing one sentence of the note, because the note's verdict is a
statement about the measurement and not about the model.

## Step 1 — Infer the schema, and read what its shape claims

Open every file and print the top two levels: key names, value types, row count, and one full row. The shape states
what the harness believed it was measuring:

- A flat object keyed by reference text with hypothesis text as the value is a **paired per-item comparison**: two
  such files can be diffed item by item.
- A list of rows each naming an input, a duration, a reference count and a hypothesis count is a **whole-input
  score**: any alignment error anywhere in that input lands in that single number.
- A file holding only means, counts and model names is a **summary**, and a summary that small cannot carry its own
  provenance.

Write the inferred schema into the note before the analysis. A reader who cannot see what the payload thinks it is
measuring cannot check any conclusion drawn from it.

## Step 2 — Prove the two runs scored the same population

Before comparing any two runs, set-compare their item sets: identical keys, identical row identifiers, identical
input hashes. Two files whose headline means sit side by side are often scoring different samples, and the
difference between the means is then a difference between samples.

- Identical set — a paired delta is legitimate, and a per-item improvement count is the strongest statistic
  available.
- Different set with an overlap of one or two items — no comparison exists. Say so and refuse the delta, however
  tempting the two numbers look.

## Step 3 — Unit-sanity every row before trusting any average

Convert each row's own counts into a rate the physical world can produce, and check it:

- words ÷ minutes of audio (a speaker reaches roughly 140–200 in conversation),
- tokens ÷ second,
- bytes ÷ item count,
- rows ÷ sheet.

A row outside the physical band is a **reference-side error**, not a model error: a whole-document reference pasted
against one excerpt, a length counted in characters where words were scored, a sheet's used range read where the
declared range was meant. One impossible row corrupts a mean as thoroughly as six bad rows, because the mean has no
defence against it.

Report how many rows failed the check and what the mean becomes without them. That single subtraction is usually
the difference between a usable report and a decoration.

## Step 4 — Recompute every headline from the rows, and check the arithmetic closes

Take the stored mean and rebuild it. If the arithmetic closes, the summary is at least self-consistent. If it does
not, the summary is a stale number from an earlier run.

Then confirm what the rows do **not** record, and write that list down: model revision, decode parameters,
thresholds, seeds, input hashes, timestamps. A report that cannot be re-run from its own contents is a transcript
of a run, not a result — and the note says which.

## Step 5 — Decompose the residual instead of averaging it

A mean error figure hides the class of error, and the class decides whether the output is usable. Classify every
item by comparing normalised sequences, not raw strings:

| Class | Test | What it means |
|---|---|---|
| Exact | sequences equal after normalisation | nothing to do |
| Cosmetic | every differing token is a proper noun within two edits, nothing added or dropped | recoverable by a registry; not a hearing failure |
| Substantive | a dropped, inserted or changed ordinary token | needs a re-run or a human read |
| Degenerate | output longer than the reference by a wide margin, phrases repeated | unusable item; detect and exclude from the tail |

Report the four counts and the share of each. A residual that is mostly cosmetic is an orthography problem wearing
a transcription problem's clothes, and treating it as the latter buys weeks of model work that cannot help.

## Step 6 — Measure what the archive needs, not only what the harness reports

Ask what question the output has to answer later, then measure that. For a transcript archive the question is
identity: does each named mention survive, and does it survive as the right entity. That needs its own two figures —
survival share and wrong-entity count — because a word-level metric cannot see a fluent substitution of one real
name for another, and it scores such an item as a near-success.

Generalise the move: name the downstream question, define one measure that answers it, and report it beside the
harness's own number rather than instead of it.

## Step 7 — What the note says, and what it refuses

State in the verdict which files support a claim and which do not, with the count for each. Name the defects as
harness defects rather than model defects when that is what they are. Report the surviving comparison with its
population size and its tail, and put the class decomposition next to it.

Refuse these, in writing: a ranking across samples that are not shared, a mean that includes a row failing the
physical check, a before-and-after from two runs with no shared configuration, and any figure that cannot be
rebuilt from a row.

## Failure signatures to look for by eye

| Signature | Likely cause | Check |
|---|---|---|
| A row's reference far exceeds what the input could contain | whole-input reference against an excerpt | Step 3 |
| Two identical error figures with very different output lengths | metric blind to output size; a silent model scores like a wrong one | Step 5 |
| An error figure above 1.00 | output longer than reference, repetition loop | Step 5 |
| Several references and outputs ending at exactly the same character count | a builder cap, not a model behaviour | the schema's limits |
| The same input scoring differently in two files | unrecorded decode settings | Step 4 |
| A headline mean that no row set reproduces | stale summary | Step 4 |

## Worked illustration

Take a paired set of 500 items scored twice. Step 1 shows one flat object per round, keyed by reference text, so
the rounds are comparable. Step 2 confirms the key sets match exactly. Step 3 finds nothing to reject, because the
payload carries no durations.

Step 4 rebuilds both means to the second decimal and finds the file records no model revision, so the round
difference cannot be attributed to a named configuration change — it is a difference between two runs, which is
all the note may claim. Step 5 classifies the second round as 19% exact, 54% cosmetic, 27% substantive and under 1%
degenerate, which reframes a 13% error rate as mostly orthography. Step 6 adds the identity measure and finds a
third of the mentions missing, which is the finding the harness never reported.

The note then carries one comparison, one decomposition, one identity figure and a list of what the folder cannot
answer. That is the whole honest yield of a folder like this, and it is enough.
