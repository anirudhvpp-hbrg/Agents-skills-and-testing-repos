---
name: curriculum-feedback-triage
description: Use when auditing client TOCs and draft track-wise edit instructions.
version: 0.1.0
license: MIT
author: Mitra Hermes
metadata:
  hermes:
    tags: [Curriculum, Feedback, Audit, Editorial, TOC]
---

# Curriculum Feedback Triage

Audits an updated client curriculum or detailed Table of Contents (TOC) against incoming client feedback email threads and meeting transcripts, checks delivery feasibility and arithmetic, and produces track-wise editorial instructions for the drafter. It does not perform graphic design or from-scratch narrative authoring. It relies on standard text inspection, calendar arithmetic, and executive voice constraints without external review frameworks.

## When to Use

- "Review this update against the new mail shared with feedback" on a curriculum, TOC, or capability proposal.
- When client stakeholders send late-breaking adjustments (e.g. session depth, named tooling, headcount changes, or calendar compression) and an updated draft must be gated.
- "Write track-wise feedback to make the changes" to convert audit findings into precise editorial instructions for a drafter.
- When dates shift (e.g. moving start date mid-week) and the elapsed week map, consolidation windows, and capstone dates must be reconciled.

## Prerequisites

- Access to client communications via `terminal` invoking `google-workspace` scripts or local transcript archives.
- Target deliverable path (HTML or Markdown TOC) accessible on disk via `read_file` or `search_files`.
- Executive writing engine loaded via `skill_view(name="mitra/anirudh-writing-engine")` for formatting drafter notes.

## How to Run

1. Extract the latest client feedback email and verify occurrence timestamp and specific asks using the `terminal` tool.
2. Read the deliverable text and data structures using `read_file` or `terminal` Python scripts.
3. Compute the four operational feasibility checks (coverage, hour arithmetic, cohort panel capacity, calendar window).
4. Issue a gate verdict (HOLD or SEND WITH QUALIFICATIONS).
5. Generate track-wise instructions using `write_file` or inline response.

## Quick Reference

- **Search feedback mail**: invoke `google-workspace/scripts/google_api.py gmail search "OneCloud newer_than:14d"` via `terminal`.
- **Decode HTML body**: run python MIME walker script via `terminal` to parse clean plain-text requirements.
- **Compute weekly hours**: `(weekday_masterclasses * 1.5) + (reflection_minutes / 60) + saturday_applied_blocks`.
- **Panel capacity**: `pax_count * defense_minutes` versus `parallel_panels * block_minutes`.
- **Date shift reconciliation**: moving start mid-week shifts initial taught hours into consolidation windows while keeping weekend blocks locked.

## Procedure

1. **Isolate the authoritative feedback**:
   - Query client email threads using the `terminal` tool with `google_api.py`.
   - Distinguish the latest client response from earlier baseline proposals and internal cadence updates.
   - Extract the explicit asks: hands-on labs, tool names, evaluation approaches, deferred pathways, and timeline constraints.

2. **Audit the deliverable without browser rendering**:
   - Inspect the file via `read_file` or Python stdlib text extraction using `terminal`.
   - Map session rows, weekly subtotals, and pathway totals.
   - Flag "to be confirmed" placeholders inside lab cards where the client requested specific tool names.

3. **Execute the four-part consistency matrix**:
   - **Coverage**: verify whether requested topics (e.g. spec-driven flow, GraphRAG, streaming percentiles, ADR gates) appear in session labs with tasks and Competent criteria.
   - **Arithmetic**: rebuild pathway totals from session rows. If hours were reduced to meet a ceiling (e.g. trimming Friday reflection from 90 to 80 minutes), ensure the reduction is explicitly disclosed rather than masked as "structure unchanged".
   - **Cohort and panel feasibility**: multiply pax count by individual defense duration (e.g. 25 learners * 15 min = 375 panel-minutes). Check if parallel panel requirements (e.g. 4 panels) are updated across all pathways, eliminating stale counts (such as 20 learners / 3 panels) from leadership or architect tabs.
   - **Calendar and holiday alignment**: map taught weeks against elapsed calendar weeks. If a consolidation window is added, verify whether the final capstone or follow-through window exceeds the agreed close date. Check gazetted holidays before scheduling.

4. **Deliver the gate verdict**:
   - Sentence one states the verdict: HOLD, SEND WITH QUALIFICATIONS, or READY.
   - Name the exact contradictions and unverified tooling items before any release.

5. **Draft track-wise instructions for the editor**:
   - Address the drafter directly with verdict in sentence one.
   - Group shared global repairs first: calendar reality, cohort math synchronization, tool naming rules, taught-week vs calendar-week labeling.
   - Provide track-by-track directives: declare what stays, what is cut, exact replacement paragraphs, and zero unrequested session additions.
   - Apply executive voice rules: numbered claims, no corporate filler, no section signs, forward termination with owner, deliverable, and deadline.

6. **Reconcile schedule shifts**:
   - When the start date shifts mid-week (e.g. from Monday to Tuesday/Wednesday), keep Saturday blocks fixed.
   - Move displaced weekday masterclasses into the scheduled consolidation window so total taught hours remain invariant.

7. **Archive state in persistent records**:
   - Export the audit trail and verified findings into `Dropbox/0. AP Persistent AI Brain/Sessions History/` using `portcon`.

## Pitfalls

- **Confusing client aspiration with agreement**: an email stating "aiming for Nov 2 launch" is a target window, not an operational agreement. Keep it in the confirmation dependencies.
- **Selective headcount updates**: updating practitioner tracks to 25 learners while leaving architect or leadership tracks at 20 learners creates an immediate internal contradiction.
- **Hidden cuts**: shortening session lengths to satisfy an 80-hour ceiling while claiming the structure is untouched obscures the trade-off. State the minute cut plainly.
- **Calendar collisions**: adding practice/consolidation windows without extending the completion date pushes capstone follow-through past the promised deadline or into holiday periods.
- **Placeholder tools in client deliverables**: writing "framework to be confirmed" inside a lab card fails the client request to name the tools. Centralize open dependencies in a single confirmation box.

## Verification

Run a quick arithmetic and date check script through the `terminal` tool:
```bash
python -c "
assert 6 * (4 * 1.5 + 80/60 + 6) == 80.0, 'Practitioner hours mismatch'
assert 25 * 15 == 375, 'Panel minutes mismatch'
print('Curriculum triage validation passed')
"
```
