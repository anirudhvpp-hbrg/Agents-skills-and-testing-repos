# Verify shared enums by execution

- **Type:** managed skill
- **Source:** Dropbox `MITRA Memory/managed-skills/verify-shared-enums-by-execution`
- **Guardrails:** G24

## Purpose
One executor consuming an op value from two producers with different intent can duplicate rows silently while each function looks correct.

## How it works
- Give each producer intent its own enum value, or test every producer through the shared executor.
- Verify by running the transition twice and diffing `SELECT status, COUNT(*) ... GROUP BY status`, not by re-reading the diff.
- Re-audit every executor branch when a second producer is added.

## What AEGIS takes
- Per-caller before/after state counts as the oracle for state-mutating code (§5 database/storage conservation).

## What AEGIS leaves
- The specific bitemporal-memory example.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
