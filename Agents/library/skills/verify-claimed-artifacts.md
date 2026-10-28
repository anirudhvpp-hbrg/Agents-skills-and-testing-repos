# Verify read-only agent artifact claims

- **Type:** managed skill
- **Source:** Dropbox `MITRA Memory/managed-skills/verify-readonly-agent-artifact-claims`
- **Guardrails:** G25

## Purpose
A read-only agent can return a plausible file path for a write it never made, with status completed and valid-looking JSON.

## How it works
- Never trust a claimed path from a read-only role; check it on disk.
- Write the task prompt so nothing depends on a write: require full content inline.
- Redispatch once with the corrected prompt rather than recovering a discarded run.

## What AEGIS takes
- Implemented as `guardrails.verify_claimed_files`; claimed-but-absent is UNKNOWN.

## What AEGIS leaves
- Dispatch mechanics specific to OMP.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
