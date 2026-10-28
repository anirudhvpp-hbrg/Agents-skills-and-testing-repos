# Evidence register, gates and verdicts

Why this file exists: a confident-sounding settings table is worthless if nobody can tell which
numbers were measured and which were guessed. Every claim gets a label, every gate gets a pass or a
named failure.

## Evidence tiers

| Tier | Meaning | How you earn it |
|---|---|---|
| **Verified** | Inspected or measured in this session | mesh parsed; app profile read; Preview walked; print observed |
| **Profile-derived** | Taken from the installed app's own files | `resources/profiles/**`, `Orca-Flashforge.conf`, the `.po` help text |
| **Engineering-derived** | Calculated from stated inputs and assumptions | e.g. support area per threshold, shell+infill material estimate, volumetric demand |
| **Provisional** | A judgement awaiting a print | any untested recommendation, any heuristic not yet repeated |

Rules:

- Label per claim, not per document. One table can hold all four tiers.
- A calculation whose inputs include a provisional number is itself provisional.
- Never upgrade a label without a check. A second opinion is not a check; a slice or a print is.
- If a file cannot be parsed, say so and drop to Profile-derived or Provisional — do not fill the gap.

## Gates

| Gate | Passes when |
|---|---|
| **G1** Geometry integrity | file parsed; dimensions at print scale; base contact patch measured; overhang table produced; orientation validated |
| **G2** Printer and material | app build, machine profile, filament profile and nozzle read from disk; volumetric cap and build volume known |
| **G3** Critical risks | thin features, unreachable support, adhesion patch and orientation risks named with regions |
| **G4** Parameter consistency | every value checked against layer height, nozzle width, volumetric cap and profile inheritance |
| **G5** Support strategy | area per threshold measured; type chosen from geometry; contacts reachable; stability checked against height |
| **G6** Toolpaths | sliced and inspected where tools permit; otherwise explicitly listed as unchecked |
| **G7** Failure modes | top modes for this geometry mapped with prevention and recovery |
| **G8** Uncertainty disclosed | evidence register written; unverified items named in the answer |

## Verdict classes

- **Verified** — G1–G8 all pass with evidence, including a slice check. Rare; earn it.
- **Provisionally ready** — suitable for a controlled test, with named uncertainties. The normal
  verdict when the slicer was not run.
- **Blocked** — a critical item is unresolved (wrong orientation reading, inverted angle convention,
  infeasible gap, unreachable support, part larger than the build volume).

State the class in one line at the top of the answer. Never say "verified" in a chat reply without
the checks behind it.

## Template — geometry intelligence

```
file            <name> (<type>, <triangles> triangles)
printed size    <x> × <y> × <z> mm      (transform resolved: <interpretation>)
volume/surface  <cm3> / <cm2>
base patch      <a × b> mm, <area> cm2  -> adhesion strategy
support need    <area> cm2 at 20/30/45/55°, weighted height <h> mm
thin features   <regions named>, smallest ≈ <w> mm
measured vs inferred   <one line each>
```

## Template — evidence register

| Claim | Value | Tier | Basis | What would upgrade it |
|---|---|---|---|---|
| base contact | 67.9 × 66.2 mm | Verified | mesh faces within 0.6 mm of z=0 | — |
| support Z gap | 0.18 mm | Profile + derived | profile 0.18 at 0.20 layers | Preview gap inspection |
| print time | unknown | Provisional | not sliced | slice and read the estimate |

## Template — post-print protocol

1. Photograph: the plate after the first layer, the finished print before support removal, and the
   contact faces after removal.
2. Measure: actual dimensions on the two extremes, and the worst contact-face finish.
3. Log: fill one row in `calibration-log.md` with the prediction you made and the outcome.
4. Adjust: name the single setting you would change next time, and why.
