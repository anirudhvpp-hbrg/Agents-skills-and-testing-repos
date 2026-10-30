---
name: 3d-print-mesh-preflight
description: Use when a 3D print must succeed or settings chosen. FDM preflight and supports.
version: 1.3.0
author: mitra
license: internal
metadata:
  hermes:
    tags: [3d-printing, stl, mesh, fdm, slicer, watertight, scale, supports, orca]
    related_skills: [pdf, docx]
---

# 3D Print Mesh Preflight

## When to Use

- Someone asks whether a printer "will read" an STL/OBJ/3MF, or whether a downloaded model
  will print.
- A model needs checking before slicing: holes, floating shells, wrong scale, wrong up-axis,
  over-tessellation, support need.
- A printed part came out wrong (tiny, lying on its back, missing pieces) and the file is a
  suspect.
- Someone asks which support, overhang or process settings to use in a slicer, or why their
  supports welded, fell over, or were never generated.

Not for: designing a model, or diagnosing the printer's hardware. Slicer support and process
settings are in scope — see "Choosing support settings" below.

Answer "will this file print / will printer X read it" by opening and measuring the file.
Slicers accept almost any STL, so the honest answer is nearly always "it loads, but here is
why it prints wrong". Never answer from a spec sheet or from memory of what the file probably is.

## Rule zero: split the question

- "Will the printer read this STL?" — the printer never reads STL. STL/OBJ/3MF go into the
  slicer; the machine takes sliced output (gcode / vendor .gx / .3mf) over USB, LAN or Wi-Fi.
  Say that explicitly, then answer the real question: does the slicer accept it (by
  measurement) and will the result print.
- Do not recite a build volume or input-format list from memory. Verify on the vendor page,
  or read it in `references/fdm-printer-slicer-facts.md` if that machine is listed there.

## Procedure

1. List the model's folder before analysing: models ship split into parts, and the
   README/LICENSE name the source and the licence (report a non-commercial licence if the
   print is for a client).
2. Run the report script:

   `python scripts/stl_report.py "<file.stl>" --render <scratchdir> --target-height 200`

   It prints format, triangle count, bbox in mm and inches, triangle density,
   open edges, non-manifold edges, shell count, volume, surface area, overhang area,
   and a guessed up-axis. With `--render` it writes `view_x.png`, `view_y.png`,
   `view_z.png` silhouettes.
3. Look at the renders when the up-axis guess is close or the model is a sculpt (a sculpted
   back can look like a base plane). One glance settles orientation; do not reason it out
   from extents alone.
4. Check which slicers actually exist on the machine before promising anything will open the
   file: `ls "/c/Program Files"/*FlashPrint* "/c/Program Files"/*Orca* 2>/dev/null` and
   `ls "$LOCALAPPDATA/Programs"`. No slicer installed is a real finding, state it.
5. Report in this order: verdict line, measured key table, then numbered defects each with
   the number that proves it plus the fix, then one concrete offer (produce the corrected
   file, or install the slicer).

## Reading the measurements

- **open edges must be 0.** Any is a hole; the slicer may still load it but the toolpath
  is undefined there. Report as "repair needed".
- **edges used by more than 2 faces:** a few dozen out of millions is fine — slicers repair
  it silently. Widespread means self-intersections; say so.
- **shell count > 1:** floating parts, which print as separate pieces or fail. Report it.
- **Watertight and printable are two verdicts, not one.** A mesh can close every edge and still be
  several disconnected solids: a generated image-to-3D mesh measured `is_watertight` true with 9
  components, and repairing it bridged them into one body and moved volume 1.02 -> 1.61 (export
  units), inventing a solid the model never produced. Read open edges and component count
  independently, and keep the pre-repair file as the artefact to judge.
- **density:** triangles per mm² of surface. Above roughly 200/mm² is over-tessellated for
  FDM — decimate to a few hundred thousand triangles before slicing, or the slicer stalls and
  the gcode bloats.
- **overhang:** area of downward faces steeper than 45° from vertical, and how much of it is
  above the bed. Hundreds of mm² above the bed on a figure means supports are mandatory, not
  optional.
- **volume vs surface area:** a sanity check on filament mass and on whether the file is a
  closed solid.

## Repairing a broken mesh

Repair is only in scope when the measurements call for it — open edges, or a slicer that refuses
the file. Never repair a file that already measures clean: every repair library rewrites the
surface, and a clean file gains nothing but risk.

1. **Count the connected components before repairing, and say what each one is.**
   `pymeshfix` bridges a detached shell into the main body — a mesh measured at 2 shells came
   back as 1. That deletes the "floating part" finding the user needs, so report the pre-repair
   components first; the fix otherwise destroys the evidence for the defect.
2. Repair with the report script rather than by hand:
   `python scripts/mesh_repair.py "<file.stl>" "<out.stl>"` prints triangles, watertight, volume
   and components before and after, plus a warning when shells were merged and a check that the
   exported STL re-reads watertight.
3. **Verify, do not assume.** Required after repair: `is_watertight` true, volume > 0, volume
   within ~10% of the pre-repair figure (hole filling moves it a little — a deliberately
   40-holed sphere came back +2.7%), and the file re-loaded from disk still watertight. A
   volume jump of tens of percent means a cavity that was meant to be open got sealed.
4. Report open edges and non-manifold edges as two separate counts. `is_watertight` is one
   boolean that is False whenever an edge is shared by 3+ faces, so "0 open edges, 482
   non-manifold of 749,518" is a healthy repaired mesh, not a failure — slicers close those
   silently.

Any tool that repairs automatically before export must assert those three properties and fail
loudly, or it is a silent corruptor: the user gets a printable file that is no longer their
model.

## Scale and orientation traps

- **STL is unitless.** A bbox dimension that lands within ~1% of a multiple of 25.4 is an
  inch-unit export, so the file is 1/25.4 of the intended size. Report the as-is size, the
  scale factor to the user's target, and the resulting footprint against the build volume,
  including the margin.
- **Y-up exports land on their back** in a Z-up slicer. Detect via the flat-base area per
  axis, confirm on the render, and state the rotation (about −90° about X). Slicers do not
  auto-rotate or auto-scale.
- **Fit check needs the footprint, not the volume.** Give L x W x H in mm and the margin
  against the plate; a 220³ machine still cannot take a 210 mm part with supports on the bed.

## Tool pitfalls

- Parse binary STL by viewing the raw bytes as a structured dtype —
  `np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')])` — instead of pulling in a mesh library.
  Validate `84 + 50*tri == filesize` first; a mismatch means ASCII or a corrupt header.
- Weld vertices (`np.round(coords, 5)` then `np.unique(..., return_inverse=True)`) before any
  edge analysis, otherwise every triangle appears to have its own open boundary.
- scipy is not guaranteed: fall back to a plain union-find over the deduped vertices for the
  shell count (seconds for a few million edges).
- numpy 2 removed the `ndarray.ptp` method — use `np.ptp(a, axis=0)`.
- Render silhouettes with Pillow polygons on a **subsample** (~150k triangles) sorted
  back-to-front; rasterising millions of triangles is far too slow and shows nothing extra.
  Light the mesh from the camera side (e.g. `[0.45,-0.8,0.4]` for a view along Y) or every
  front face renders near-black and the preview is useless. A depth-sorted render of a sound
  mesh still shows speckle on grazing faces — that is the painter's algorithm, not damage.
- **Rotation sign matters.** To take a Y-up export to Z-up, rotate **+90 about X**
  (`(x,y,z) -> (x,-z,y)`): the base at y=min lands on the bed. −90 about X maps y->−z and
  prints the model **upside down** while still measuring the right height. Verify on the front
  render and by checking that a flat downward area sits at z=0 (base_area x scale²).
- **Decimate only after welding.** `trimesh.load(..., process=False)` gives unwelded triangle
  soup (vertices == 3 x faces) and quadric simplification on soup tears the shell: height came
  out 193.3 mm instead of 200 and volume 77 units instead of 605. Call `mesh.merge_vertices()`
  before `fast_simplification.simplify`. In trimesh 5.x `trimesh.grouping.merge_vertices`
  takes a mesh, not (vertices, faces), so the method on the object is the safe call.
- **Volume is the integrity check after decimation**: a solid scales as s³, so
  `source_volume x scale³` should match the decimated volume within ~1%; surface area scales
  as s² and is the second tell.
- **Decimation adds non-manifold edges.** A 33-non-manifold-edge source became 482 out of
  749,518 after 85% reduction, with 0 open edges — report the counts, not trimesh's single
  `is_watertight` boolean, which is False for any edge shared by 3+ faces.
- **STL attribute bytes can carry colour** (ViSCAM/Materialise 15-bit, bit 15 = valid).
  Decode before promising a multi-colour print: a uniform near-white (e.g. 64478 = 30/31 in
  all three channels) means single-colour and the 4-spool IFS buys nothing.
- Write previews and caches to the explicit scratch path. `os.environ.get('TMPDIR','.')` inside
  the code kernel falls back to cwd, which is the user's home directory — files land there
  silently.
- **pymeshfix 0.18 + trimesh 5.x moved the API.** `MeshFix.repair()` takes no `verbose=` kwarg,
  `return_mesh()` no longer exists, and `MeshFix.mesh` returns a **pyvista** polydata so using it
  drags in pyvista. Read the arrays instead: `mf = MeshFix(mesh.vertices, mesh.faces);
  mf.repair(); fixed = trimesh.Trimesh(mf.points, mf.faces, process=True)` then
  `fixed.merge_vertices()`. `scripts/mesh_repair.py` is that sequence, tested.
- **Hole filling and part separation need different libraries.** `pymeshfix` closes holes by
  bridging gaps, which is what an accidental tear wants and what a genuinely separate part does
  not. Keep `manifold3d` (installs cleanly next to it) for booleans and solidification — part
  splitting, combining two meshes, making a thin shell thick — and do not reach for it to close
  holes.

## Choosing support settings (slicer advisement)

When the ask is "which settings should I pick", answer from the user's own installed presets,
never from generic defaults found on the web.

1. Identify the slicer build and the preset actually in use. Orca-family installs (Flash Studio
   Desktop, Orca-Flashforge, OrcaSlicer and vendor rebrands) keep the active printer / filament
   / process triple in `%APPDATA%/<app>/<app>.conf` under `orca_presets`. The app's
   `user/default/{process,machine,filament}` folders are often empty even when the app is fully
   configured, so an empty folder is not evidence of a fresh install.
2. Read the bundled profiles instead of the GUI: `<app>/resources/profiles/<Brand>/`
   `{process,machine,filament}/*.json`. Each file carries only its own overrides plus a
   `name` and an `inherits` pointer; resolve the chain with
   `python scripts/resolve_preset_chain.py --app "<app dir>" --filter support`.
   Brand defaults usually live in `fdm_process_<brand>_common.json` and `fdm_process_common.json`.
3. Confirm the UI wording in `<app>/resources/i18n/en/*.po` before naming a control. It is the
   app's own string table, so a label quoted from it exists in that build and a label that is
   absent does not. Read the **tooltip body** under the label as well — that multi-line `msgid` is
   the authoritative statement of what the knob does and which direction adds material, and
   several Orca-family knobs are counter-intuitive (see pitfalls and
   `references/orca-family-support-settings.md`).
4. Give one decision rule per knob — what it does, which direction adds material, and the
   symptom that means move it — rather than a wall of numbers. The decision table lives in
   `references/orca-family-support-settings.md`.
5. Close with the verification step, because the prepare page only declares intent: slice, then
   open Preview with supports shown and confirm every real overhang is touched, no support
   floats in mid-air, and none sits in a cavity that cannot be broken out.

Pitfalls:

- **`enable_support` is 0 in most vendor process presets.** Supports are not generated until it
  is switched on; lead with that when someone says the app "has no supports", and check the
  value in the resolved chain rather than assuming a default.
- **Do not repeat option names from blog and forum tutorials.** They mix slicer generations and
  name fields that do not exist in the current build ("Support Roof", "Minimum Support Area"
  belong to other software). A control you cannot find in the `.po` file or the profile JSON is
  not in the app; passing it on sends the user hunting for a checkbox that is not there.
- **Take a knob's direction from its tooltip, never from its name.** `Threshold angle` in this
  family generates support for overhangs whose slope is *below* the threshold, so a bigger number
  adds support — the reverse of the intuitive reading. Inverting it produces advice that fails on
  exactly the overhang the user asked about, and a document built on it has to be reissued.
- **A key missing from the resolved chain is not a default value.** Profile JSONs carry overrides
  only; anything not in the chain comes from compiled engine defaults that cannot be read from
  disk. Describe the effect and say "leave it at the app default" rather than quoting a number
  you cannot source.
- **Reorienting beats supporting.** A rotation that lands the overhang on the bed wins on
  material, time, surface finish and failure rate almost every time. Support is the fallback.
- **Z distance scales with layer height, not with the job.** Top Z ≈ 0.7–1.0 × layer height:
  supports welding or tearing the model means raise it, a rough sagging underside means lower
  it. Read the layer height out of the same preset chain before quoting a millimetre value.
- **Multi-spool, single-nozzle machines** (FlashForge IFS / AD5X, Bambu AMS) allow a dissimilar
  interface filament, which lets Z distance go to ≈0.0–0.05 because the materials do not bond.
  It costs purge time on every layer that changes, so reserve it for visible undersides.
- **The install directory and the config directory need not share a name.** Flash Studio Desktop
  installs under `Program Files/Flashforge/Flash Studio Desktop` (engine `Orca-Flashforge.dll`)
  while its configuration lives in `%APPDATA%/Orca-Flashforge/Orca-Flashforge.conf`. Locate both
  sides by globbing — `ls "Program Files"/*Flash* "Program Files (x86)"/*Flash*
  "$LOCALAPPDATA/Programs"/*Flash*` and `ls "$APPDATA" | grep -iE "flash|orca"` — instead of
  deriving one path from the other.
- **Take the version from the config, not from the executable.** Launcher exes can ship empty
  FileVersion/ProductName resources; `<app>.conf` carries the build and engine versions
  (`flashforge_profile_version`, `version`), which is what to quote as "the build".
- **Presets inherit across machine models.** An AD5X process preset walks the AD5M Pro chain
  (`0.20mm Standard @FF AD5X` → `0.20mm Standard @Flashforge AD5M Pro 0.4 Nozzle` →
  `fdm_process_flashforge_0.20` → `fdm_process_flashforge_common` → `fdm_process_common`), so a
  value can originate on a printer the user does not own. Report the file each value came from
  rather than asserting "your defaults are X".

## Answer shape

Plain text and space-indented columns: this user reads in a terminal where markdown renders
literally. Verdict first line, numbers everywhere, no narration of the steps taken, one offer
at the end.

## Support files

- `scripts/stl_report.py` — the measurement and preview tool described above.
- `scripts/mesh_repair.py` — repairs a broken mesh with pymeshfix and verifies it (watertight,
  volume delta, component count, STL round-trip). No arguments runs its own self-check on a
  deliberately holed mesh.
- `scripts/prep_for_print.py` — applies the fix: detects the up-axis, rotates to Z-up (+90
  about X for Y-up), scales to a target height, welds, decimates, centres on the bed and
  exports a print-ready STL with a JSON report (height, footprint, volume, faces). Needs
  `numpy trimesh fast-simplification pillow` in its own venv, never the harness venv.
- `references/fdm-printer-slicer-facts.md` — verified build volumes, input formats and slicer
  names per machine; extend it when a new printer arrives.
- `references/orca-family-support-settings.md` — where an Orca-family slicer keeps its truth
  (profile JSON, `.conf`, `.po`), the support decision table, and FlashForge preset specifics.
- `references/mesh-generation-models.md` — what each image-to-3D model actually is and what it
  needs before it can print (SF3D, LGM, shap-e, zero123, CraftsMan, multi-view PixArt), the lean
  install manifest, the texture/UV cut that removes the compiled submodules, and the measured
  disk/RAM floors that decide whether the app ships torch or ONNX Runtime.
- `scripts/resolve_preset_chain.py` — resolves a preset's `inherits` chain (active preset read
  from the app's `.conf`) and prints effective values with the file each came from.
