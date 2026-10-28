---
name: learner-cohort-formation
description: Use when forming training cohorts from intake survey data.
---

# Learner cohort formation from an intake survey

## Output preference (always)
- Deliver the analysis in chat. Do not write an MD/file artifact unless asked; if one was written and he asks to remove it, delete that single named file and paste the full content in chat.
- Sentence one is the verdict (how to form cohorts); then numbered sections with counts. Tables for track x level. Say what was not used (free text, manager input) and that survey levels are self-reported.
- Close with one decision question (e.g. build the per-learner allocation sheet once the diagnostic is fixed).

## Procedure
1. Load the sheet with openpyxl (data_only=True). The gateway Python often has no pandas; use openpyxl + collections.Counter rather than installing. Strip header newlines; a header may repeat with suffixes (e.g. 'pathway ...1', '...2'), one block per track, blank for other tracks.
2. Run scratch scripts with a Windows path: in git-bash `$TMPDIR` is /tmp, so call `python "$(cygpath -w $TMPDIR)/x.py"`.
3. Hygiene first: dedupe by lowercased email (keep latest row, check duplicates for conflicting track), count acknowledgement answers that are not 'Yes', learners with no live project in 6 months, 'Undecided' track.
4. Supply: count unique learners per chosen track; crosstab primary role vs chosen track, and chosen-track reason, to size the transition/bridge group.
5. Level signals per track: lab comfort, years, % work using AI, project recency, track-specific self-level. Print distributions per track before scoring; self-report skews high (check which tracks show no low answers).
6. Indicative tiering: weighted score (lab x2 + experience x1.5 + AI band + 2 if recent project), three tiers. State that tiers are survey-only and over-state the top tier; final level comes from a hands-on diagnostic per track, cut at 33rd/66th percentile per track.
7. Lane split inside level from the pathway column of each track; then size 20-25 for lab-heavy delivery, one cohort per level for thin tracks; constraints: cloud platform, time zone, project availability, grade mix.
8. Reserve a bridge cohort for transitioning/unsure learners; publish allocations with an appeal route when the form says selection is not confirmation of enrolment.
9. Report cohort count = ceil(group / size) per track and total.

## Placement engine (when he asks for who goes where)
- Buckets in order: HOLD (any ack 'No', blank acks, undecided) > REFILL (hard flags) > BRIDGE (reason interested/unsure/occasional AND role family != track) > PLACED (track-level, '*' = soft flag, diagnostic must confirm).
- Hard flags (refill): duplicate with different experience/project/lab/pathway/self-level; blank pathway/level/lab in own track block; 'designed and deployed' AI or 'independently delivered' DE with <=2 yrs; AI use 0% vs uses AI (or >=51% vs 'no AI'); QE architect but manual only; deployed claim with no live project.
- Soft flags: BU outside D&A, role!=track but reason 'directly my role', transition within same family, senior grade with weak lab, 'Other' pathway, senior without recent project. Cap L3 to L2 if <=1 yr experience or no recent project.
- No survey-only rejection: an ack 'No' is a hold, rejection only if it stays No after one follow-up.

## Pitfalls
- Ack check: blank is not 'Yes'. Check blank AND 'No' separately (undecided learners skip lab + all four acks). Counting only truthy non-Yes undercounts.
- Never truncate strings before diffing duplicate rows; it hides differences. Compare full strings, then truncate for display.
- Use the explicit rule for 'material' duplicate differences, not eyeballing.
- Free-text 'primary role' values need grouping before crosstabs, or counts fragment.
- Count unique learners, not rows: duplicates inflate tracks and cohort counts.
- Do not present survey tiers as final allocation; always name the diagnostic as the level-setter.
