# FDM printer and slicer facts

Re-verify from the vendor spec page before quoting any number here; specs change between
revisions and this table is a cache, not the authority. The one thing that does not change:
**the printer does not read STL** — the slicer does, and the machine takes sliced output.

## FlashForge AD5X

| Field | Value |
|---|---|
| Build volume | 220 x 220 x 220 mm |
| Kinematics | CoreXY, open frame |
| Extruder | 1, plus IFS module for 4-filament multi-colour |
| Nozzle | 0.4 mm default; 0.25 / 0.6 / 0.8 optional |
| Layer height | 0.05 - 0.4 mm |
| Temps | bed to 110 C, nozzle to 280 C |
| Speed | 600 mm/s max travel, up to 300 mm/s print |
| Input files | STL, OBJ, 3MF, FPP |
| Sliced output | GX / gcode |
| Slicers | Orca-Flashforge, FlashPrint 5 (also claims PrusaSlicer / Cura) |
| Transfer | USB stick, Wi-Fi, Ethernet |
| Materials | PLA, PLA Pro/HS/Matte/Silk, PETG, PETG Pro/CF, TPU64D-75D, PLA-CF, ASA |

Fit rule: usable height is 220 mm, but leave clearance for supports and the purge/prime area;
report footprint L x W x H and the margin, never just "it fits".

## Detecting what is installed on a Windows machine

```
ls -d "/c/Program Files"/*FlashPrint* "/c/Program Files"/*Orca* \
      "/c/Program Files"/*Prusa3D* "$LOCALAPPDATA/Programs"/* 2>/dev/null
```

A missing slicer is a legitimate finding: say which slicer the user needs and offer to install
it rather than implying the file can be opened with what is on the machine.

## Licence note

Thingiverse and similar model pages carry licences in `LICENSE.txt` next to the mesh. Read it
and report NonCommercial / NoDerivatives terms whenever the print is client work or will be
resold.
