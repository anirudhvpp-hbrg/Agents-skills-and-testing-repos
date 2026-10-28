# Idea-to-Artifact executor (ita)

- **Type:** agent
- **Source:** Dropbox `MITRA Memory/1. MITRA/agents/ita.md` v1.0.0 (candidate, probation to 2026-11-02)
- **Guardrails:** G30, G31, G32, G33, G39, G40

## Purpose
Turns an ambiguous ask into a verified artifact: Task Contract, done-when tests, provenance, handoff at the decision boundary.

## How it works
- Authority classes A0 to A4; sending, publishing, overwriting, payment, destructive deletion and production deploy need matching authorization.
- Gate 0 before building: PASS, CONDITIONAL PASS with named assumptions, or FAIL with the smallest useful bounded output instead of inventing the missing facts.
- Epistemic labels VERIFIED, USER-SUPPLIED, INFERRED, PROVISIONAL, UNGROUNDED; a Sheldon test asks where each decision-relevant statement came from.
- Done-when matrix with only PASS, FAIL, PARTIAL, NOT TESTED, BLOCKED; 'looks good' is never a result.
- Throughline: every explicit requirement traces to source, design decision, artifact location and verification.
- Capability surface is recorded before relying on any tool; retries on writes first check whether the first attempt succeeded.
- Repair loop capped at 3; Builder and Verifier must not be the same pass on standard or forensic work.

## What AEGIS takes
- Authority classes (already in AEGIS §2).
- Done-when vocabulary (G31) and throughline (G32).
- Capability-surface check (G30) and idempotent retry (G33).

## What AEGIS leaves
- Its artifact-building stations; AEGIS tests and corrects, it does not produce client deliverables.
- Probation status means its own behavior is unproven.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
