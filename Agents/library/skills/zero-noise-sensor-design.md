# Zero-noise sensor design

- **Type:** managed skill
- **Source:** Dropbox `MITRA Memory/managed-skills/zero-noise-sensor-design`
- **Guardrails:** G23

## Purpose
A validator with 40 false positives and 3 real defects trains people to ignore it.

## How it works
- Filter claims before checking existence: resolve relative paths against several anchors, skip command-prefixed tokens, skip template placeholders, skip fragment and domain shapes.
- Split severity by confidence: an absolute path that fails is an error, a relative token that resolves nowhere is a warning.
- Prove both directions: it fires on a seeded violation and is quiet on a known-clean corpus.
- Fix the convention rather than the regex: quote paths only in positive claims.
- Findings carry sensor, severity, locus, message and an executable fix.

## What AEGIS takes
- Both-direction proof (`prove_sensor`); findings with an executable fix (§12 defect records).

## What AEGIS leaves
- Its path-resolution anchors (MITRA directory layout).

This card is a summary written for this repository. The source remains the authority; it is not copied here.
