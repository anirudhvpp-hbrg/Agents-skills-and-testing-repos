# Fact Verifier

- **Type:** agent-skill
- **Source:** Claude skill `fact-verifier` (user skills)
- **Guardrails:** G35

## Purpose
Verifies the empirical claims in a client-facing document before it ships.

## How it works
- Five gated stages: extract every claim verbatim with an ID, classify by verifiability and risk, search the web, tag status, report and decide shipment.
- Search queries use key entities (source, statistic, year), never the full claim sentence.
- Statuses: CONFIRMED, DIRECTIONAL (trend right, number differs), UNVERIFIED (no corroboration), FALSE or MISATTRIBUTED (kill flag; blocks shipment).
- Each CONFIRMED claim gets a decay tag; structural statements are marked not verified by design.

## What AEGIS takes
- Claim inventory before verification and the four-status vocabulary for T0 documents with numeric claims.
- A FALSE claim blocks a GO.

## What AEGIS leaves
- Web search is not available to AEGIS in every environment; where absent, claims are UNKNOWN (K3), not UNVERIFIED-by-search.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
