# Precision / Balanced / Rapid on the AD5X

Three configurations, one choice. The point is not to have three answers — it is to make the
trade-off explicit so the user picks it knowingly.

## Hard constraints (never traded away)

- Feature width ≥ ~0.42 mm at 0.4 nozzle / 0.20 mm layers; below that, thin-wall detection or a
  smaller layer is mandatory, or the feature will not exist.
- Peak extrusion demand (speed × line width × layer height) ≤ `filament_max_volumetric_speed`
  (8 mm³/s for FlashForge PLA on this machine).
- Build volume 220 × 220 × 220 mm; anything larger needs scaling, rotation or a cut — say it first.
- Any combination known to guarantee failure (raft on a flat wide base, spiral vase on a solid part,
  support on a surface that must stay pristine and cannot be reached).

## What actually differs between the three

| Lever | Precision | Balanced | Rapid |
|---|---|---|---|
| Layer height | 0.12–0.16 | 0.20 | 0.24–0.28 |
| Outer wall speed | 80–120 mm/s | 120–150 | 180–200 |
| Wall loops | 3–4 | 3 | 2–3 |
| Top / bottom shells | 5–6 / 4 | 5 / 4 | 4 / 3 |
| Infill | 15–20% gyroid | 15% gyroid | 10–12% |
| Support type | tree, tight interface | tree | tree, wider interface spacing |
| Interface spacing | 0.15–0.2 mm | 0.2 mm | 0.3–0.4 mm |
| Z gap | 0.12–0.14 at 0.16 | 0.18 at 0.20 | 0.2–0.22 at 0.24 |
| Seam | aligned / back | aligned | nearest |

Everything not in this table stays at the profile value. If you change a row not listed here, say why
in the change register.

## Choosing

- User says display piece, gift, visible face, sculpture → **Precision**, and say the time cost.
- User gives no priority → **Balanced** and say that is the assumption.
- User says test, fit-check, draft, iteration → **Rapid**, and warn which detail will be lost.
- User says both "fast" and "beautiful" → that is a real constraint conflict: state the two
  candidates and the cost of each, then let them choose. Do not average them silently.

## What you must not do

- Do not invent a score, weight or probability to make the comparison look quantitative. Compare on
  named axes; say which axes are unquantified.
- Do not present the three profiles as equally researched if only one was sliced.
- Do not let a Pareto argument hide a hard constraint: the cheapest configuration that violates the
  volumetric cap is not on the curve.
