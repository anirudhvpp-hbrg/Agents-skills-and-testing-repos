# Prove a sensor fires before trusting green

- **Type:** managed skill
- **Source:** Dropbox `MITRA Memory/managed-skills/prove-sensor-fires-before-trusting-green`
- **Guardrails:** G22, G23

## Purpose
A check that cannot see the defect and a check that found nothing both print nothing, so a new check must be shown to fire on known-bad input.

## How it works
- Measure the defect by hand first; run the check and require a finding; print the intermediate (which file, how many candidates, how many matches).
- Prefer recorded ground truth to reconstruction; let a second check report the first one's coverage gap; record runtime and size examined.
- Two real failures: a regex that matched quoted prose instead of the injected block, and 'newest file' selecting a sidecar with no telemetry.

## What AEGIS takes
- Implemented as `guardrails.prove_sensor` returning PROVEN, BLIND, NOISY, BROKEN or UNPROVEN.

## What AEGIS leaves
- Estimating token counts (specific to MITRA telemetry).

This card is a summary written for this repository. The source remains the authority; it is not copied here.
