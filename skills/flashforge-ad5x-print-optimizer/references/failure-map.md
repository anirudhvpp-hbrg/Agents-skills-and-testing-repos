# Failure map

Use the three or four modes that this geometry and material actually invite — not the whole table.
Format every entry as:
`mode → root cause → symptom → preventive setting → verification → recovery`.

| Mode | Root cause | Symptom | Preventive configuration | Verification | Recovery |
|---|---|---|---|---|---|
| Adhesion failure | contact patch too small, greasy plate, cold bed, fast first layer | corner lift, part slides, spaghetti after layer 20 | outer brim 5 mm, first layer 50 mm/s, bed 60 °C for PLA, clean plate | Preview first-layer width; watch layer 1 | stop, clean plate, re-slice with brim/raft, restart |
| Warping | uneven cooling, large flat area, draught | lifted corners, base bow | slower first layers, lower fan for first 3 layers, enclosure for ABS/ASA | inspect layer 5–20 | reprint with brim and reduced cooling; for ABS use enclosure |
| Overhang collapse | overhang beyond threshold with no support, insufficient cooling | drooping loops, rough underside | raise threshold angle (more support) or lower it only if bridging is proven; fan 100% | Preview shows support under each overhang | cut clean, or re-slice with support |
| Stringing | too hot, no retraction tuning, long travels | hairs between limbs | lower nozzle 5–10 °C, raise travel speed, enable wipe | inspect travel-heavy layers | trim; next print cooler |
| Detail loss | layer height too coarse for feature size, over-extrusion | soft faces, filled nostrils, merged fingers | smaller layer, flow ratio check, Detect thin walls on | Preview cross-sections at face height | none after the fact — reprint |
| Support collapse | tall thin branches, narrow base, fast support speed | fallen trees, blobs | Support wall loops 2, auto tree brim, slower support speed | Preview + first 20 layers | abort early, re-slice stronger |
| Support fusion | Z gap too small for the layer height, same-material bonding | support tears the surface | gap ≈ 0.75–1.0 × layer height; second spool for interface when the face shows | inspect contact faces after removal | sand, or reprint with larger gap |
| Breakage at removal | thin features plus support contact on a delicate surface | cracked fingers, snapped topknot | 3 walls, thin-wall detection, XY distance 0.3–0.5, block support on delicate faces | name every contact in Preview | repair with glue; next time block that contact |
| Ringing / vibration | acceleration too high for the machine, high speed on small features | ripples after corners | outer wall acceleration 3000, outer wall speed ≤150 | inspect vertical faces | reprint slower |
| Excessive extrusion demand | speed × width × layer above the filament cap | under-extrusion, clicks, gaps | respect `filament_max_volumetric_speed` (8 mm³/s PLA here) | compute the product before recommending | reduce speed |
| Dimensional error | flow, shrinkage, elephant foot | holes undersized, base flared | flow ratio calibration, elephant-foot compensation | measure two features | compensate in the model or profile |

## Ranking rule

Order by what the measured geometry makes likely, and say which measurement put each mode in the
list. A 100 mm statue on a 68 mm base invites detachment, ringing and removal damage; a flat bracket
invites warping and elephant foot. Never attach a probability you cannot support; "most likely" and
"least likely" are honest, "63% chance" is not.
