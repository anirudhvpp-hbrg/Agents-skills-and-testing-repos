# Subagent report sizing

- **Type:** managed skill
- **Source:** Dropbox `MITRA Memory/managed-skills/subagent-report-sizing`
- **Guardrails:** G28

## Purpose
Subagents that finish their work can still die on delivery when the final message is too large.

## How it works
- Put a numeric ceiling on the final message; split the cluster, not the rigor; make writers write files and return a receipt.
- Re-dispatch once, smaller; after a second stall do the extraction directly.
- Before synthesizing, confirm every cluster actually produced a report.

## What AEGIS takes
- Implemented as `guardrails.roster_gaps`; the numeric report cap in §11 budgeting.

## What AEGIS leaves
- Provider-specific stall messages.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
