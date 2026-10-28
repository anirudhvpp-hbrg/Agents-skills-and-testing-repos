# Revision constraint ledger

- **Type:** managed skill
- **Source:** Dropbox `MITRA Memory/managed-skills/revision-constraint-ledger`
- **Guardrails:** G26

## Purpose
Across 870 sessions, 8.5 percent of user turns (762 of 8,966) were corrections, and the largest class was re-proposing something the human had already settled.

## How it works
- Extract every hard constraint in the human's own words, grouped as fixed numbers, killed content, vocabulary, asset bindings, structural mandates, audience boundaries.
- Draft against the ledger, not the previous version; verify each constraint mechanically with grep or a hash; never re-ask a settled question.

## What AEGIS takes
- Implemented as `guardrails.check_constraints` (banned and required rows) for regression testing of revised artifacts.

## What AEGIS leaves
- Its use as a drafting aid; AEGIS uses it only to verify.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
