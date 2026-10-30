---
name: portcon
description: "Use when /portcon, 'port this conversation', 'save this conversation', or exporting a thread into a durable Capability Ledger under v10 slim spec."
version: 10.0.0
metadata:
  hermes:
    tags: [conversation, export, ledger, capability, portcon, reconstruction]
---

# /portcon

> Ports a conversation into a durable Capability Ledger — conversation entity, every material source, five altitudes, two strata, measured fidelity, reference closure.

| | |
|---|---|
| **Invoke** | `/portcon` — with nothing (reconstructs the current thread), a path, session, date, or title, `tier: full \| standard \| lite`, or `resume: <path>` |
| **Type** | Personal skill (`~/.claude/skills/portcon/SKILL.md`) |
| **Source** | `C:\Users\AnirudhParvatikar\.claude\skills\portcon\SKILL.md` |
| **Trigger phrases** | `/portcon`, "portcon", "capability ledger", "port this conversation", "reconstruct this conversation", "conversation reconstruction", "ledger this thread", or asking to save, port, or export the conversation into a durable capability ledger without reopening originals later |
| **Supporting files** | `references/capability_ledger_spec_v10_slim.yaml` (~27 KB, the bundled runtime copy of the spec). A same-named personal command exists separately at `~/.claude/commands/portcon.md` — see Notes. |

## What it does

PORTCON reconstructs a conversation as a connected knowledge system, so that the conversation and every material source remain independently understandable, deeply contextualized, and composable — without reopening the originals when those materials were accessible to the runtime.

Its most important structural fact is that it is not the authority on its own behavior. The SKILL.md describes itself as a shortcut into the canonical v10 slim spec: the YAML is the authority, and the SKILL.md is the invocation and runtime wiring only. It is a spec executor, not a free-form summarizer.

The core thesis has five parts. **Skeleton plus soul** — facts alone, an accurate logline without lived depth, is failed memory. **Embed, don't reference** — payloads live inside the ledger, verbatim for prompts, commands, errors, numbers, names, tables, and code, and faithful-dense for long prose. **Measured, not asserted** — claim-tuple recall is a number, while depth is qualitative (PASSES RE-TELL or COLLAPSES TO SYNOPSIS) and a depth percentage is never faked. **Two strata always** — Reasoning (L0–L4) plus an Evidence Appendix; reasoning-only is a failure. **One rule list** — the YAML `rules` section is the only constraint list, and no parallel gates are invented in the SKILL.md.

The non-negotiable result: a future reader must understand the conversation, its decisions, its artifacts, and the meaning of every accessible referenced source without reopening the originals. Where a source was inaccessible, truncated, unreadable, or beyond capacity, the limitation is stated precisely and full reconstruction is never implied.

## When to use it

Use it at the end of a substantial conversation whose reasoning, decisions, and sources you want to keep. Use it when the conversation touched files, documents, or URLs whose content matters and that you do not want to reopen later. Use it when you need a durable, auditable record rather than a summary.

## When NOT to use it

Do not use it on a genuinely thin conversation — rule R7 covers this, and the correct output is a Provenance Header, Framing, and a one-line explanation, then stop. History is never manufactured. Do not use it for meeting preparation; that is `/meetingprep`. Do not use it expecting a readable narrative summary; it produces a spec-conformant ledger.

## Inputs it expects

Nothing is required. The user may pass:

- nothing → reconstruct this conversation, the current thread
- a path, session, date, or title → reconstruct that target
- `tier: full | standard | lite` → honored if given; otherwise the tier is chosen per the YAML `tiers` section and declared in the Provenance Header
- `resume: <path>` → append-only, per rule R4 and `naming_and_honesty.resume`

`$ARGUMENTS` or the remaining instruction is the scope override.

## How it works

**Load the canonical source first, always.** Two locations, in order: the bundled copy at `references/capability_ledger_spec_v10_slim.yaml` relative to the skill directory, which is the preferred runtime load; and the apex path at `C:\Users\AnirudhParvatikar\Downloads\AI_Architecture_OS\0.00 Apex Importance\Capability Ledger Spec — Conversation Reconstruction v10 (slim).yaml`, which is authoritative if the two diverge. The rule is explicit: read the full YAML before building; if bundled and apex diverge, apex wins. Apply `rules` (R1–R21), `build_protocol`, `output_schema`, `mechanical_gates`, `review_prompts`, `uncertainty_labels`, `graceful_degradation`, `tiers`, and `naming_and_honesty` exactly as written. Do not invent a parallel rule list.

**Build protocol — execute in order**, following YAML `build_protocol.steps` exactly:

1. **`1_reference_census`** — build a Reference Manifest for every attachment, path, URL, and transitive reference inside opened sources. Unresolved entries become pending; they are never omitted.
2. **`2_recursive_source_graph`** — open real content and follow references to closure or a documented stop. A cycle guard is required. Per-filetype rules come from the YAML.
3. **`3_fidelity_extraction`** — build the experiential attribute graph and pull high-value payloads into Stratum B. Deduplicate by stating each fact once at full depth and recording corroborating sources.
4. **`4_disposition`** — every manifest row ends in exactly one of `extracted_full`, `extracted_essence`, `out_of_scope_by_definition`, or `unresolved`.
5. **`5_mini_reconstruction`** — a full L0–L4 two-strata block per substantial source, tier-aware.
6. **`6_compose`** — compose from linked entities; every conclusion traces to source evidence.

**Mechanical gates.** Before declaring done, verify YAML `mechanical_gates` M1–M7. Any CRITICAL failure gets a targeted fix of that bit only — never a full silent regeneration.

**Standing review (R16).** No ledger is trusted until two independent reviewers have run: **Reviewer A**, the reconstruction auditor (`review_prompts.reviewer_a_reconstruction_auditor`), and **Reviewer B**, the metric skeptic (`review_prompts.reviewer_b_metric_skeptic`). Spawn both as isolated sub-agents when the runtime supports it, so there is no shared author framing. Pass them the ledger path and the source paths. They return evidence — quoted source-versus-ledger diffs — not vibes. Trust only when both PASS, or when every LOST or DEGRADED item is either added back or logged `out_of_scope_by_definition` with a reason, and Reviewer A's depth verdict is PASSES RE-TELL.

If the runtime cannot spawn isolated reviewers, run the two review prompts yourself as separate sequential passes with no carry-over flattery, label the review **author-run (not independent)**, and do not claim R16 full trust.

**Uncertainty labels**, used everywhere, per the YAML: `not_captured`, `inferred`, `unverified`, `not_accessible_to_this_model`, `filename_not_visible`. Detail is never invented as fact (R1).

## Output

A downloadable Markdown ledger, emitted in this assembly order per YAML `output_schema.assembly_order`:

1. `# {YYMMDD — specific capability title}`
2. Provenance Header
3. Framing
4. Conversation Entity (CONV)
5. Source Entity Registry (SRC-n)
6. Recursive Reference Graph
7. Conversation Five-Altitude Reconstruction (L0–L4)
8. Source-Specific Blocks
9. Cross-Source Synthesis
10. Claim & Evidence Registers
11. Fidelity & Depth Report
12. Unresolved-Source Register
13. Composability Result
14. Evidence Stratum (audit)
15. Final Capability & Next-State Summary

**Filename:** `YYMMDD — [specific capability title].md`. YYMMDD is the conversation **start** date — never the export, write, or today's date. An unknown date uses the `[date not captured]` token where the YAML requires it. A multi-day conversation uses the earliest date for the filename.

**Durable output (R5 plus `naming_and_honesty`).** The default save root, mandatory unless the user overrides it, is `C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\Sessions History` (mirrored to `C:\Users\aniru\Downloads\Mitra Artifacts`). Always write the ledger as `.md` under that folder, creating the directory if missing. Re-read the written file and report the true path and size. If the runtime cannot produce a durable file, say so plainly and provide the ledger inline with the intended filename stated. Never confirm a path or download that was not actually produced. Only use a different save path if the user explicitly overrides it in the invocation.

**Delivery after build** — six items, in order:

1. Path and size of the ledger.
2. Tier used and reconstruction status (full, or degraded with exact limitations).
3. Claim-tuple recall number, method, and verified-class score.
4. Depth verdict sentence (PASSES RE-TELL or COLLAPSES TO SYNOPSIS).
5. Count of SRC entities, unresolved gaps, and CRITICAL gate status.
6. Reviewer A and B outcome, or the author-run limitation.

The YAML is never narrated back to the user. The instruction is to ship the ledger.

## Worked examples

**1. Current thread, no arguments.**
`/portcon` Expected result: the spec loads from the bundled YAML (or apex if it diverges); the current conversation is reconstructed; the tier is chosen per `tiers` and declared in the Provenance Header; a file lands under `C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\Sessions History` (mirrored to `C:\Users\aniru\Downloads\Mitra Artifacts`) named with the conversation's start date; and delivery reports path and size, tier, the recall number, the depth verdict, entity and gap counts, and the reviewer outcome.

**2. Explicit tier on a heavy thread.**
`/portcon tier: full` on a conversation that opened several PDFs and a workbook. Expected result: a reference census covering every attachment, path, and URL including transitive references inside opened sources; a recursive source graph followed to closure or a documented stop with a cycle guard; a full L0–L4 two-strata mini-reconstruction per substantial source; and every manifest row dispositioned as `extracted_full`, `extracted_essence`, `out_of_scope_by_definition`, or `unresolved`.

**3. Thin conversation.**
`/portcon` on a three-message exchange. Expected result: per R7, a Provenance Header, Framing, and a one-line explanation, then a stop. No manufactured history.

## Notes and gotchas

- **A same-named personal command also exists** at `C:\Users\AnirudhParvatikar\.claude\commands\portcon.md`. These are separate definitions sharing a trigger name. The command is a five-line wrapper that instructs invoking the `portcon` skill, names both the canonical apex path and the bundled reference, and passes `$ARGUMENTS`. All substantive procedure lives in the skill and, above it, in the YAML. The two are maintained independently and can drift.
- **The YAML is the authority, not the SKILL.md.** This matters more here than in any sibling skill. The rules (R1–R21), gates (M1–M7), tiers, review prompts, uncertainty labels, and degradation behavior are all defined in the spec file, and the SKILL.md documents only its wiring. Anything in this reference that describes rule behavior is second-hand from the SKILL.md's summary — read the YAML for the actual constraints.
- **Two spec copies can diverge.** The bundled `references/capability_ledger_spec_v10_slim.yaml` is the preferred runtime load, but the apex copy at `C:\Users\AnirudhParvatikar\Downloads\AI_Architecture_OS\0.00 Apex Importance\...` wins if they differ. If the apex path is missing or moved, that arbitration cannot happen and the bundled copy is running unchecked.
- **The date rule is a common failure.** YYMMDD is the conversation's start date. Not today. Not the export date. Take it from the first exchange in state.db, not from `sessions.started_at`. A session row created just before midnight, with its first message after midnight, starts on the later date. Note both timestamps in the Provenance Header.
- **R16 review has a degraded mode that must be labeled.** If isolated sub-agents cannot be spawned, the two review prompts are run sequentially by the author, the review is labeled author-run and not independent, and R16 full trust is not claimed. Silently skipping this, or claiming trust from an author-run review, defeats the point.
- **Depth is never a percentage.** Claim-tuple recall is a measured number; depth is a qualitative verdict. Faking a depth percentage violates the core thesis.
- **No adjective fidelity.** Words like "comprehensive" and "complete" may not stand in for measured recall.
- **Never confirm a path that was not produced.** The skill re-reads the written file and reports the true path and size for exactly this reason.
- **Verify before trusting a "stale" completion notice.** When a background job reports a failure on a thread that already moved on, read the log's mtime and re-run the check once; assuming it is old is how a regression hides.
- **Pre-compaction turns are secondhand.** Tag every fact that rests only on the handoff summary `[SUMMARY]`, list the lost raw text in the Unresolved-Source Register, and re-verify what can be re-read from disk (versions, sizes, smoke tests) at ledger time. Search the session store before embedding a summary sentence as the user's words. A miss is `not_captured`, not a paraphrase marked verbatim.
- **Bind each count to one tree.** A verified delete on a synced root is not the live state at ledger time. Re-list the named paths. If a snapshot and the live tree disagree, state both counts. Do not pick one and call it the result.
- **Build the fidelity numbers by script, then fix the ledger, not the metric.** Derive the denominator from the SOURCE files (every non-empty cell of each sheet, every non-heading paragraph and table row of a report), never from a tuple list written out of the ledger's own variables: that test is circular and a reviewer will reject it. Score a source cell as recovered only when its value sits after its own row label and before the next label of the same class (a bounded window on one line). Score whole paragraphs and rows only as full-string containment. A plain line-level rule ("label and value both somewhere on the line") is entity-blind. A line that lists every role's total, or a chart's aria-label carrying every series, matches any rotated value, and the decoy proves it. Skip label occurrences nested inside a longer label ("Managers" inside "Senior Managers"). Widen the window per class only where a long middle cell separates label and value. A bare-substring check on small integers matches anywhere. Add the missing items as Stratum B entries (embed small sheets and report tables verbatim as rows, so units and labels travel with the value). Declare what the denominator excludes (the per-learner corpus, unopened files, chat replies) with a reason, and report any first-pass number as withdrawn rather than deleting it.
  - Once Stratum B embeds the source documents verbatim, whole-ledger recall is 1.000 by construction. Always report Stratum-A-only recall beside it (text before the Evidence Stratum heading), and score the verified class on Stratum A too. The whole-ledger figure proves the payloads travel with the ledger; only the Stratum A figure says anything about the reasoning.
- **Make each mechanical gate a real check or say it is not.** Write gates as regex or string tests on the final text (a number beside the recall statement, banned phrases absent, a disposition token per manifest row) and state that they prove presence, not truth. A gate hard-coded to True is a false self-description.
- **Do the number-floor check on the right tokens.** Exclude heading numerals, include report tables, and report the three-or-more-digit subset separately, because a set of small integers is recovered by any stray occurrence.
- **A reviewer finding is a claim to check, not a verdict.** Re-open the source at the cited spot before accepting it. Transcript lines can run to hundreds of characters, and a reviewer who reads only the start of a line will call a real quote false. Mark a refuted finding REJECTED in the closure table with the verbatim line as proof.
- **Handle reviewer findings with a closure table, not a rewrite.** Map every LOST, DEGRADED and false-sentence finding to added back, corrected or logged out_of_scope with a reason; keep the withdrawn sentences quoted in an append-only revision log at the end; state plainly that the revision has not been re-reviewed and R16 full trust is not claimed until it is. Offer one more isolated review pass instead of self-certifying.
- **Pin conversation-summary claims to the final artefact.** Re-extract headings, nav text and counts from the shipped file at ledger time. A state described mid-conversation (a heading, a tag) goes stale after later edits, and a reviewer will flag it.
  - This includes the skill and reference files the thread edited. A background skill reviewer can rewrite them between turns. Compare their mtimes with the thread's turn times, describe the shipped version, and record any edit not made in a turn as a finding (author `inferred`).
- **Attribute only stored user text to the user.** The harness appends mode blocks and skill bodies to user turns at runtime, and those are not in `messages.content`. Check state.db before reading an instruction out of such text. If the thread acted on an interpretation that rests on injected text, log it as `inferred` and raise it with the user. The injected text sits in `messages.api_content` (what the model saw). Check that column before saying which turns carried an injection: one ledger wrote "from turn 2 on" when `api_content` had it from turn 1.
- **Verbatim source tables in Stratum A make its recall containment too.** Generated tables lift a strict scorer to 1.0 for those classes. Say so beside the number, score the typed-narrative classes on their own, and keep the reviewer's sampled-union figure as the outside estimate.
- **Keep the ledger builder as a script** (counts, matrices and source tables computed; narrative typed) and say so; typed narrative figures need reviewer checking, computed ones do not. Copy the builder and the generators of the artefacts it describes into a folder you control next to the deliverable (not only a scratch `_build` dir): a shared output folder can be tidied by another session between turns, and a ledger that names a missing builder claims a rebuild it cannot do.
- **A resume (second /portcon) appends; it does not rebuild.** When the thread has moved to new work, or the user names a different save root, write the new file as the old ledger's exact bytes plus an appended R-n section. Give it a title that covers both parts and leave the old file untouched at its path. Continue the SRC ids. Read the ledger first, check on disk that every file it names still exists (size, mtime, sha256), record anything missing as a gap with `cause not established` (a missing file is not evidence of who removed it), recompute the headline numbers from the source and compare them with the stated ones, then append a revision section that lists each superseded sentence with its reason. Prove append-only by hashing the first N bytes of the new file against the old file's hash, reading in binary: text-mode reads on Windows change line endings and make a heading comparison fail falsely. New inputs since the last pass (a second invocation, reviewer results, skill changes) are logged as turns or sources, and user turns are counted separately from system notifications.
- **A source that vanished between the work and the port is enumerated, not estimated.** Diff the durable per-file record the thread produced (ledger xlsx, journal) against disk and list every row whose file is gone, by name, in the Unresolved-Source Register with `not_captured` / cause not established — a missing file is not evidence of who removed it, and a bare count difference reads as data loss the ledger failed to account for. Where the ledger-time recomputation disagrees with a number the thread itself reported, both stay visible and the earlier one is marked superseded; the disk number is authoritative, and the surviving per-file record is what makes the enumeration possible, so it is worth writing even when every count reconciles at the time.
- **Audit the sources while porting.** Overclaims in the thread's own artifacts (e.g. "runs" when only "imports" was verified) and stale reference files are findings: record them, correct the artifact with a small logged edit, and note the correction in the ledger (append-only).
- **Write the ledger with the file tool, and edit the builder with the patch tool.** Python heredocs with Windows paths corrupt backslashes, and a heredoc replacement script that quotes a regex (`\d`, `\b`) double-escapes it so the anchor silently fails to match.
- **Census deliverables by content hash, not by the path the turns named.** A deliverable can be renamed between the last turn and the port; when a named path is missing, search the folder by byte size and sha256 before declaring it lost, record the old and new names, and say the filename now disagrees with the content (cause not established). Spawn Reviewers A and B in one background delegate call and end the turn; results arrive as a new message, so leave a placeholder section for the review outcome and fill it on return.
- **Apex spec absent:** state it in the Provenance Header as `not_accessible_to_this_model` and note the bundled copy ran unchecked.
- **A denominator built only from surviving files can flatter the ledger.** When the thread deleted its own working evidence (logs, caches, scratch runs), the measured numbers exist only in the transcript and cannot enter an on-disk denominator; the figure then covers a handful of files and a 1.000 reads as coverage it does not have. Name that missing class of source inside the metric row itself (not only in the register), keep the figure as the narrow thing it is, and let the reviewer's independent denominator be the check — never widen the claim to "all numbers verified".
- **Freeze the scorer next to the deliverable, and expect the number to move between runs.** A line-level noise rule (`.py:<line>`, log prefixes, PIDs) can classify one token differently in two runs of nearly the same script and shift the recall; ship the scorer beside the ledger, quote both figures, and name the token that flipped rather than presenting only the higher one. For the rotated-value decoy, bump the *last* numeric segment of a value so multi-dot version strings do not raise on `float()`.
- **Do not build the recall denominator from the aggregates the ledger reports.** A scorer fed by the same walk that produced the ledger's numbers cannot fail, and it silently enrols only the tuples you got right. Enrol every recomputable tuple, including the ones you expect to miss, and quote both partitions. The method sentence must name the same set the script enrolled; a prose list wider than the script is a false sentence even if the fraction is right. A rotated-value decoy (all labels right, values off by one) must score far below 1.0 or the matcher is entity-blind.
- **A live source moves between the decision and the ledger.** Re-fetch counts at ledger time and keep both numbers. Records after the decision clock are a labeled delta, not a silent edit of what the conversation decided.
- **Embed-don't-reference does not license credentials.** Redact password, login, and any stem before a reviewer or a working extract leaves scratch. Do not write the stem into the ledger to prove it is gone — name the message id only.
- **Apply reviewer findings with a scripted replacement list, each anchored with a count assertion, and keep the withdrawn sentences verbatim in an append-only revision log.** One script applied 32 anchored edits in a pass where 12 hand-patches would have raced; an anchor that matched zero times aborted before any write, so the file was never half-edited.
- **Verify the code you embed actually compiles.** Quoting a router without the tables it reads produced 19 undefined names and a false claim that the block "is the whole classification policy"; reviewers catch this instantly and it costs a revision.
- **Embeds must not truncate or rewrite cells silently.** A prefix-based scorer (first 40/60 chars) counts a cell cut at N characters as fully recovered, so also compare total characters kept per column against the source and embed long cells in full. If the table delimiter forces a substitution (pipe to slash), count the affected cells and disclose it; never head a block "verbatim" when either applies.
- **Prove a new strictness test on rows you know are present before quoting its score.** A row-anchored check that ignores padding cells or leading pipes reports a false low recall; withdraw a defective check in the revision log instead of citing it.
- **Label source tables by their real index.** Count the report's tables (including the appendix that is excluded) before writing "tables 1 to N"; a mislabel propagates into the registry, the metric table and the headings.
- **Assistant replies are recoverable, including compacted ones.** Final assistant messages live in the session store (state.db, read-only, filtered by session id, no tool calls); embed them verbatim instead of logging them as unverifiable, and scan the block for credentials first. After a context compaction the original turns stay in the table as `active=0, compacted=1`. The active rows that follow are replayed copies with re-stamped timestamps, so take text and times from the originals and do not filter on `active=1` alone. Count user rows separately from system notifications stored with the user role (delegation results arrive that way).
- **When a build folder is found empty, read the evidence of cause before asserting any.** `write_file` returning `dirs_created: true` plus directory creation times (st_ctime) show whether the tree existed before your own write; a file created after the absence cannot be evidence of who removed it. Keep "cause not established" unless a timestamp before the loss supports a claim.
- **After a resume, supersede stale sentences where a reader starts.** Turn counts, builder-exists claims, "read only to first rows" register rows and manifest dispositions left in the original sections contradict later revisions; list each in a closure table and give corrected manifest/register rows in the revision.
- Hard boundaries: US English, no false completeness, and platform, safety, and developer instructions remain authoritative above the skill.

## Related commands

- [/meetingprep](skill-meetingprep.md) — the other reconstruction skill; rebuilds context across connected systems for a meeting rather than porting a thread into a ledger.
- [/review](skill-bifocal-review.md) — document critique; PORTCON instead runs its own two-reviewer standing review defined in the spec.
