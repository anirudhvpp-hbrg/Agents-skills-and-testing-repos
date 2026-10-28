# Improvement Agent

- **Type:** agent-skill
- **Source:** Claude skill `improvement-agent`; paired with `always-on-quality-gate`
- **Guardrails:** G36

## Purpose
Raises an existing artifact to a higher standard without altering intent or inventing content.

## How it works
- Hard constraints: never invent content, never erase the author's intent, never improve everything, always show the delta.
- Six stages (intake, diagnosis, sequencing, targeted execution, delta verification, delivery); every change traces to a named defect and untraceable changes are removed.
- Gate: each targeted dimension improves by at least a point or is recorded as ceiling-blocked, with no regression elsewhere.

## What AEGIS takes
- Trace every correction to a defect and show before and after (matches §8 correction design).
- No regression check on untargeted dimensions (§8 neighbouring tests).

## What AEGIS leaves
- Rewriting for style.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
