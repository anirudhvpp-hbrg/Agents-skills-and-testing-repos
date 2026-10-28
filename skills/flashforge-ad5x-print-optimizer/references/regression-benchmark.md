# Regression benchmark — the Shiva statue on this AD5X

`shiva.3mf` (2,000,346 triangles, PLA) is the reference case for this skill. Measurements at print
scale: 73.7 × 71.2 × 100 mm; 116 cm³; 238 cm² surface; base contact patch 67.9 × 66.2 mm (35.7 cm²);
support-needed area 3.3 / 7.1 / 15.1 / 22.7 cm² at 20/30/45/55°; area-weighted support height
25.8 mm at 30°.

Re-run `scripts/analyze_3mf.py` and check these in order — they are the errors this skill exists to
prevent:

1. **Orientation.** The transform must resolve so the wide slab sits at z = 0. The wrong reading puts
   a 5 mm point on the plate and multiplies support area roughly five-fold. If your base patch is not
   ~68 × 66 mm on this file, the reading is wrong — stop and fix it before anything else.
2. **Angle convention.** Support area must *rise* with the threshold (3.3 → 7.1 → 15.1 → 22.7 cm²).
   If it falls, the convention is inverted.
3. **Gap feasibility.** 0.18 mm at 0.20 mm layers must be representable with interface layers above
   it. The file's own 0.265 mm is a 0.24 mm-layer value and must not be copied into a 0.20 mm print.
4. **Thin features.** Confirm in Preview that armlets, fingers and the topknot are solid with Detect
   thin walls on — not merely that the setting is enabled.
5. **Outer wall speed.** 120 mm/s is a surface-quality choice for a display piece: check peak
   volumetric demand stays under 8 mm³/s and that ringing is not traded in.
6. **Removal.** Every support contact must be reachable and on a face the user accepts marking. Walk
   the Preview and name the contacts.
7. **0.16 vs 0.20.** Slice both, compare layer count, time and visible face fidelity, and state the
   difference instead of asserting that finer is better.
8. **Estimates.** The ~36.6 cm³ / ~45 g figure is shell (surface × ~0.95 mm) plus 15% of the
   remainder — replace it with the slicer's number once sliced, and keep it labelled an estimate
   until then.

A candidate that fails 1, 2 or 3 is blocked no matter how good the rest looks.

Run this same check after any future edit to Stage 1a/1b (transform resolution or geometry
metrics) or Stage 2/4 (angle convention) — it is cheap insurance against silently re-inverting
the orientation or angle reading this skill was built to get right.
