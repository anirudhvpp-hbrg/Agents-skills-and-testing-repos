# Always-On Quality Gate

- **Type:** agent-skill
- **Source:** Claude skill `always-on-quality-gate`
- **Guardrails:** G20

## Purpose
A silent background gate on every substantive output, plus an explicit six-stage mode when improvement is requested.

## How it works
- Silent mode scans on every substantive output and only mentions a correction when a structural defect was fixed or the artifact is complex.
- Uses a domain defect-pattern library and an external memory page for prior defect history.
- Self-correction loop and an output contract.

## What AEGIS takes
- The idea of a standing pre-delivery check (AEGIS §12 and G20 apply it to its own report).

## What AEGIS leaves
- Silent operation: AEGIS reports every finding explicitly.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
