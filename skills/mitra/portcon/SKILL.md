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

**Durable output (R5 plus `naming_and_honesty`).** The default save root, mandatory unless the user overrides it, is `C:\Users\aniru\Downloads\Mitra Artifacts` (or `C:\Users\aniru\Downloads\AI_Architecture_OS\1. Conversation History` when that archive tree is mounted). Always write the ledger as `.md` under that folder, creating the directory if missing. Re-read the written file and report the true path and size. If the runtime cannot produce a durable file, say so plainly and provide the ledger inline with the intended filename stated. Never confirm a path or download that was not actually produced. Only use a different save path if the user explicitly overrides it in the invocation.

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
`/portcon` Expected result: the spec loads from the bundled YAML (or apex if it diverges); the current conversation is reconstructed; the tier is chosen per `tiers` and declared in the Provenance Header; a file lands under `.../AI_Architecture_OS\1. Conversation History` named with the conversation's start date; and delivery reports path and size, tier, the recall number, the depth verdict, entity and gap counts, and the reviewer outcome.

**2. Explicit tier on a heavy thread.**
`/portcon tier: full` on a conversation that opened several PDFs and a workbook. Expected result: a reference census covering every attachment, path, and URL including transitive references inside opened sources; a recursive source graph followed to closure or a documented stop with a cycle guard; a full L0–L4 two-strata mini-reconstruction per substantial source; and every manifest row dispositioned as `extracted_full`, `extracted_essence`, `out_of_scope_by_definition`, or `unresolved`.

**3. Thin conversation.**
`/portcon` on a three-message exchange. Expected result: per R7, a Provenance Header, Framing, and a one-line explanation, then a stop. No manufactured history.

## Notes and gotchas

- **A same-named personal command also exists** at `C:\Users\AnirudhParvatikar\.claude\commands\portcon.md`. These are separate definitions sharing a trigger name. The command is a five-line wrapper that instructs invoking the `portcon` skill, names both the canonical apex path and the bundled reference, and passes `$ARGUMENTS`. All substantive procedure lives in the skill and, above it, in the YAML. The two are maintained independently and can drift.
- **The YAML is the authority, not the SKILL.md.** This matters more here than in any sibling skill. The rules (R1–R21), gates (M1–M7), tiers, review prompts, uncertainty labels, and degradation behavior are all defined in the spec file, and the SKILL.md documents only its wiring. Anything in this reference that describes rule behavior is second-hand from the SKILL.md's summary — read the YAML for the actual constraints.
- **Two spec copies can diverge.** The bundled `references/capability_ledger_spec_v10_slim.yaml` is the preferred runtime load, but the apex copy at `C:\Users\AnirudhParvatikar\Downloads\AI_Architecture_OS\0.00 Apex Importance\...` wins if they differ. If the apex path is missing or moved, that arbitration cannot happen and the bundled copy is running unchecked.
- **The date rule is a common failure.** YYMMDD is the conversation's start date. Not today. Not the export date.
- **R16 review has a degraded mode that must be labeled.** If isolated sub-agents cannot be spawned, the two review prompts are run sequentially by the author, the review is labeled author-run and not independent, and R16 full trust is not claimed. Silently skipping this, or claiming trust from an author-run review, defeats the point.
- **Depth is never a percentage.** Claim-tuple recall is a measured number; depth is a qualitative verdict. Faking a depth percentage violates the core thesis.
- **No adjective fidelity.** Words like "comprehensive" and "complete" may not stand in for measured recall.
- **Never confirm a path that was not produced.** The skill re-reads the written file and reports the true path and size for exactly this reason.
- **Verify before trusting a "stale" completion notice.** When a background job reports a failure on a thread that already moved on, read the log's mtime and re-run the check once; assuming it is old is how a regression hides.
- **Pre-compaction turns are secondhand.** Tag every fact that rests only on the handoff summary `[SUMMARY]`, list the lost raw text in the Unresolved-Source Register, and re-verify what can be re-read from disk (versions, sizes, smoke tests) at ledger time.
- **Build the fidelity numbers by script, then fix the ledger, not the metric.** Derive the denominator from the SOURCE files (every non-empty cell of each sheet, every non-heading paragraph and table row of a report), never from a tuple list written out of the ledger's own variables: that test is circular and a reviewer will reject it. Score a source cell as recovered only when one ledger line holds both its row label and its value, and whole paragraphs and rows only as full-string containment. A bare-substring check on small integers matches anywhere. Add the missing items as Stratum B entries (embed small sheets and report tables verbatim as rows, so units and labels travel with the value). Declare what the denominator excludes (the per-learner corpus, unopened files, chat replies) with a reason, and report any first-pass number as withdrawn rather than deleting it.
- **Make each mechanical gate a real check or say it is not.** Write gates as regex or string tests on the final text (a number beside the recall statement, banned phrases absent, a disposition token per manifest row) and state that they prove presence, not truth. A gate hard-coded to True is a false self-description.
- **Do the number-floor check on the right tokens.** Exclude heading numerals, include report tables, and report the three-or-more-digit subset separately, because a set of small integers is recovered by any stray occurrence.
- **Handle reviewer findings with a closure table, not a rewrite.** Map every LOST, DEGRADED and false-sentence finding to added back, corrected or logged out_of_scope with a reason; keep the withdrawn sentences quoted in an append-only revision log at the end; state plainly that the revision has not been re-reviewed and R16 full trust is not claimed until it is. Offer one more isolated review pass instead of self-certifying.
- **Pin conversation-summary claims to the final artefact.** Re-extract headings, nav text and counts from the shipped file at ledger time; a state described mid-conversation (a heading, a tag) goes stale after later edits and a reviewer will flag it.
- **Keep the ledger builder as a script** (counts, matrices and source tables computed; narrative typed) and say so; typed narrative figures need reviewer checking, computed ones do not.
- **Audit the sources while porting.** Overclaims in the thread's own artifacts (e.g. "runs" when only "imports" was verified) and stale reference files are findings: record them, correct the artifact with a small logged edit, and note the correction in the ledger (append-only).
- **Write the ledger with the file tool.** Python heredocs with Windows paths corrupt backslashes. Spawn Reviewers A and B in one background delegate call and end the turn; results arrive as a new message, so leave a placeholder section for the review outcome and fill it on return.
- **Apex spec absent:** state it in the Provenance Header as `not_accessible_to_this_model` and note the bundled copy ran unchecked.
- Hard boundaries: US English, no false completeness, and platform, safety, and developer instructions remain authoritative above the skill.

## Related commands

- [/meetingprep](skill-meetingprep.md) — the other reconstruction skill; rebuilds context across connected systems for a meeting rather than porting a thread into a ledger.
- [/review](skill-bifocal-review.md) — document critique; PORTCON instead runs its own two-reviewer standing review defined in the spec.
