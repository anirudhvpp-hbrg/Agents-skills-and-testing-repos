# The single-file document

One `.md` file, no size limit, seven numbered sections in this order. A reader can stop after section 0 and know
what the thing is; every later section exists for someone who must change, port, rebuild or trust it.

## 0 — Orientation
What it is in one paragraph, what problem it removes, what it is not. Then: verified state (commit or archive
hash, date, what was executed and what was not), the five reproducibility questions answered in one line each,
and a map of sections 1–6. Under 80 lines.

## 1 — Architecture
Module map with one line per module and its role; the top-level data flow across modules; what is loaded at
import vs at call; where state lives (files, config, database) and who writes it; packaging and entry points.
Every claim anchored.

## 2 — Capabilities
One section per capability. For each: outcome contract, purpose and trade-off, executable procedure,
provenance, parameter register, mechanism graph (anchored), rules, applicability matrix, validation.
This is the section that makes re-implementation possible: it must describe the mechanism in terms of
interfaces and state transitions, not in terms of the source's own helper names.

## 3 — Contracts
Entry points and their contracts; input/output schemas; config keys with defaults, units and valid ranges;
environment variables; error model; side-effect classification (read-only / reversible write / irreversible);
permissions and secrets; idempotency and revert path. Any key found by the inventory gate appears here or in
the explicit exclusion list.

## 4 — Operations
Install command, run command, test command (real, copy-pasteable), requirements and version floors,
platform limits, observability (logs, markers, state files), backup and revert procedure, upgrade notes.
If a command was not executed, mark `NOT_RUN` with the blocker.

## 5 — Evidence
The inventory summary (file counts, skipped trees, truncation), the exact revision described (commit, or the
archive sha256 when there is no `.git`), the gate output verbatim, a claim ledger (claim, label, anchor), the
list of modules read fully vs skimmed, the contradictions found between stated intent and code, licences and
provenance, and every UNKNOWN with its probe. This is the section a sceptical reader opens first.

## 6 — Reproduce
Numbered steps (five or more), each with the anchor of what it reproduces and the acceptance check for that
step; the minimum viable version of the mechanism (what can be dropped without changing identity); the
regression corpus (inputs and expected outputs from the original); and the ablation plan that would prove
which parts are necessary. Ends with the failure boundary: `FAILS WHEN`, `DEGRADES WHEN`, `INVALID AS`.

## Gate mapping

| Gate | Checks |
|---|---|
| G1 | all seven numbered sections present |
| G2 | every source module named (small repo) or every source directory named (repo over 200 modules) |
| G3 | every executable entry point named (or "no entry point" stated) |
| G4 | every config/env key covered or in the exclusion list |
| G5 | section 4 carries a runnable install command and a runnable test command |
| G6 | every `UNKNOWN`/`UNVERIFIED` line names what would settle it |
| G7 | section 6 has >= 5 numbered steps and >= 5 anchors |
| G8 | every line containing `OBSERVED` carries an anchor on the same line |

Depth scales with tier (S/M/L); the gates do not. A small repo passes the same eight gates as a large one.

Two gates need care on a big repo. **G2** above 200 modules is satisfied per source directory, which is only
honest if the document enumerates those directories — append a generated list with per-directory module counts.
**G4** must be scoped to shipped code: scanning tests, CI configuration and vendor trees pulls in test-only
names and lint codes, and the resulting list cannot be documented by any reader who is telling the truth.
Generate the appendix from the same scan the gate runs so the contract and the check cannot diverge.
