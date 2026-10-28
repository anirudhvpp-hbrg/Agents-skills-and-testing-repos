# Rater (document quality engine)

- **Type:** agent-skill
- **Source:** Claude skill `rater` v2.0
- **Guardrails:** G37

## Purpose
Rates a provided artifact across up to seven layers (strategic, structural, content, narrative, visual, functional, client readiness), activating only the layers that apply.

## How it works
- Extracts requirements from the document itself, then builds a bespoke rubric.
- Scorecard is evidence-anchored: every anchor must hold if the author reads it.
- Automatic score ceilings apply when a named failure signal is confirmed; they cannot be overridden without an explicit, justified exception.
- Generates a precise improvement prompt for each dimension below 9.

## What AEGIS takes
- Layer activation by artifact type (matches AEGIS applicable-domain selection).
- Score ceilings from confirmed failure signals (matches K4 ceilings).

## What AEGIS leaves
- Numeric 1 to 10 scoring: AEGIS reports verdicts and defects, and treats scores as diagnostic only (§9).

This card is a summary written for this repository. The source remains the authority; it is not copied here.
