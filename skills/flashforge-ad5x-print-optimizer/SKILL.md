---
name: flashforge-ad5x-print-optimizer
description: Use when printing an STL/3MF on a FlashForge AD5X.
---

# FlashForge AD5X Print Settings Optimizer

## When to use
User hands you a 3D model file (STL, 3MF, OBJ, STEP) and wants it printed on the FlashForge AD5X through Flash Studio Desktop (installed at `C:\Program Files\Flashforge\Flash Studio Desktop\flash studio.exe`). Produce a concrete, numbered settings recommendation across every tab, not a vague "use default settings" answer.

Full teaching guide (every tab, every field, verified ranges, AD5X-specific behavior, beginner-to-expert explanations with why/consequences/how-it-changes-with-complexity) lives in the folder:
`C:\Users\aniru\Downloads\FlashForge_AD5X_Complete_Guide\`
Start with `00_START_HERE.md` for the index, `03_YOUR_MODEL_EXPLAINED.md` for the five-question geometry checklist, `10_HOW_COMPLEXITY_CHANGES_EVERYTHING.md` for worked examples, and `12_CHEAT_SHEET.md` for the terse reference once you already know the material. Read the relevant files before recommending anything if you have not already internalized them this session. If that
folder is gone, the installed app is the durable source — see Stage 0.

**Precedence when the two sources disagree:** the Complete_Guide folder is beginner teaching
prose, written before Stage 0's grounding discipline existed — treat its direction-sensitive
claims (which way a knob moves, not just its name) as unverified until cross-checked. The
grounded sources always win: Stage 0's `.po`/profile reads, `references/*.md`, and anything
this session measured from the mesh. When a grounded read contradicts the Complete_Guide's
text, fix the guide's sentence in place (don't append a correction note) and keep going — this
has already happened once for "Threshold angle" (the guide had the direction backwards; the
`.po` text settled it, see Stage 2).

## Operating law

**Measure before inferring. Calculate before recommending. Slice before certifying. Observe before
learning. Validate before generalizing. Never copy a YouTube number onto this model.**

## What to tell him, in this order

A complex model gets a decision, not a tour of the tabs. Say these before the table, in plain words:

1. Will it fit. 220 mm on a side. If not, say split, scale, or turn it, and stop.
2. How it should sit. Turn it so the big flat face is down before you talk about supports.
   A support plan for a bad pose is the expensive answer.
3. What must be held up, from the mesh, at 20/30/45/55 degrees. Bigger angle means more support
   in this app. Pick the smallest angle that still holds the faces that will show.
4. Same plastic first. Default supports on this machine come off hard. Open the gap and the
   interface spacing before you add a second material. PETG under PLA is an option only when a
   slot already has PETG and the slicer change-count is a number he can accept.
5. One color or many. If many, the slicer's gram figure is not the cost. Purge is done by the
   printer and often omitted. Count the filament changes in Preview. Hundreds of changes means
   redesign the color, do not tweak infill.
6. Which software sends the file. In stock Orca the filament list order is the IFS slot order,
   and a wrong order prints the wrong color with no error. Orca-Flashforge asks. Say which one.
7. What this spool has not been measured for. Flow and pressure advance stay at the profile until
   he runs that spool's calibration. A smashed or loose first layer is Z offset on the printer,
   0.01 mm at a time, before it is a flow change.
8. The one trade-off. What you spent (time, plastic, a scar, a second color) and what you kept.

Then the full table. If you did not slice, the verdict is provisionally ready, and you say which
checks did not run. You cannot handle a clogged cutter, a wet spool, or a color map you were not
shown. Say that instead of inventing a setting.

The 15-video map, including what was rejected, is `references/video-learnings.md`.

Every model-specific number in an answer traces to one of four things: parsed geometry, the installed
app's own files, an explicit calculation with stated assumptions, or an experiment. A setting that is
merely conventional is not a recommendation — call it "profile default, unverified for this model"
and mean it. Never invent a print time, a gram figure, a probability, a score, or a toolpath check.

### Stages, and the gate each one closes

| Stage | Question it answers | Gate |
|---|---|---|
| 0 Grounding | which app build, which profiles, what the printer state is | G2 |
| 1a Project | what the author of the file already set, and how they posed it | G1 |
| 1b Geometry | size, volume, surface, base patch, support area per threshold | G1 |
| 2 Classification | which print class it is and which risks dominate | G3 |
| 3 Optimization | Precision / Balanced / Rapid, and which one the user's priority selects | G4 |
| 3b Recommendation | every value, grouped as the tabs present them | G4 |
| 4 Support design | what must be propped, where, and how it comes off | G5 |
| 5 Slice check | what the toolpaths actually do | G6 |
| 6 Adversarial review | where this reasoning could be wrong | G3, G7 |
| 7 Apply (optional) | drive the app when the user wants the values set | — |
| 8 Failure map | which failure modes this geometry actually invites | G7 |
| 9 Deliverables | the table, the card, and every claim's evidence label | G8 |
| 10 Calibration | what the print taught, and whether it may become a rule | — |

Gate definitions, the evidence tiers and the verdict classes are in
`references/evidence-register.md`. Anything that has not passed its gate is "provisionally ready"
or "blocked" — never "verified".

## Stage 0 — Ground every number in the installed app, not in memory

Flash Studio is an OrcaSlicer fork and ships its profiles and help text as files. Read them; never
quote a default from memory or from a vendor brochure.

- Process presets: `C:\Program Files\Flashforge\Flash Studio Desktop\resources\profiles\Flashforge\process\`
- Machine presets: `…\resources\profiles\Flashforge\machine\` (the `AD5X 0.4 nozzle` file holds the real printable area and height)
- Filament presets: `…\resources\profiles\Flashforge\filament\` (`Flashforge PLA Basic @FF AD5X`, `HS PLA`, …)
- User's active presets and bed choice: `%APPDATA%\Orca-Flashforge\Orca-Flashforge.conf` (`orca_presets`)
- Built-in help text and exact UI names: `…\resources\i18n\en\Orca-Flashforge_en.po`

Presets inherit (`inherits` runs child → `fdm_process_flashforge_<height>` →
`fdm_process_flashforge_common` → `fdm_process_common`). Resolve the chain before quoting a value: a
preset file holding 15 keys means the other 60 values come from its parents. Walk `inherits`, take
the first value seen per key, and say which file each value came from.

For "what does this setting actually do", grep the `.po` for the label — the tooltip text follows
the `msgid` as wrapped string literals:

```bash
grep -n -A4 '^msgid "Threshold angle"' Orca-Flashforge_en.po
```

This settles the direction of a knob factually instead of by inference, and it is the authoritative
inventory of what exists: every `msgid` containing "support" is a real control or warning in this
build.

## Stage 1a — 3MF projects carry the author's settings: read them first

A 3MF is already a zip. A file named `*.3mf.zip` is often that container with the wrong extension, not a zip of a 3MF. Flash Studio then logs `Decompresing of archive did not retrieve all files. Expected files: 2` and refuses the open. Rename to `.3mf` and open that file. Unzip yourself only to read the metadata table below — do not hand the `.zip` to the app.

A downloaded 3MF is a zip project, not just geometry. Unzip it and read:

| File | What it gives you |
|---|---|
| `Metadata/project_settings.config` | JSON, ~600–700 keys: the author's full print settings, printer, filament, supports, speeds, prime tower |
| `Metadata/model_settings.config` | object/part names, matrices, `source_in_inches`, repair statistics |
| `Metadata/plate_1.json` | per-object bbox, layer height, bed type, nozzle diameter |
| `Metadata/plate_1.png` | the plate thumbnail — cheapest way to see the model and its pose |
| `Metadata/slice_info.config` | which slicer and version authored it |

Then diff your recommendation against that file and present a **file had / set to / why** table. The
user's real question is usually "what should I change", not "what should I type". Expect the
author's settings to be wrong for robustness and waste in predictable ways: Z gap sized for their
layer height, a prime tower enabled on a single-colour print, two walls on thin features, infill
chosen for speed.

### 3MF geometry is in arbitrary units and an arbitrary pose

The mesh under `3D/Objects/*.model` is stored in model units (often inches or an unknown scale) and
the real placement lives in the build item's `transform` (3×3 + translation) in `3D/3dmodel.model`.
**Applying it is mandatory before any overhang analysis** — a 90° rotation about X means the faces
that need support in print space are not the ones pointing down in file space.

That 12-number matrix is ambiguous to read (row-major vs column-major). Do not guess: compute the
mesh both ways, drop each to z = 0, and keep the interpretation whose bottom slab is the wide one —
a part standing on a base has its largest cross-section near z = 0. Getting this wrong inverts the
model and inflates support area several-fold (36 cm² vs 7 cm² on one statue), which silently
changes every support recommendation you make. `scripts/analyze_3mf.py` does the resolution, the
overhang table and the project-settings dump in one run.

## Stage 1b — Extract geometry metrics

Run `scripts/analyze_mesh.py <path-to-file>` via terminal. `trimesh`, `numpy` and `scipy` are installed under the Microsoft Store Python at `C:\Users\aniru\AppData\Local\Microsoft\WindowsApps\python.exe` — invoke the script with that exact interpreter path (the managed Hermes venv's own `python`/`pip` do not have these packages and pip is blocked there by Smart App Control; do not try to reinstall there). It prints JSON with:
- `bbox_mm`: [x,y,z] bounding box
- `volume_cm3`, `surface_area_cm2`
- `triangle_count`
- `overhang_pct_30` / `overhang_pct_45`: % of facets whose normal implies an overhang steeper than 30°/45° from horizontal (upward-facing normals excluded)
- `thin_wall_flag`: heuristic true/false from volume-to-surface-area ratio (low ratio = thin-walled/shelled object, e.g. a vase or shell)
- `is_multibody`: number of disconnected mesh components (hints at multi-part/multi-color model)
- `max_dim_mm`: largest bounding-box dimension (checked against 220mm AD5X build volume — flag if it exceeds, since model would need splitting/scaling/reorientation)

If trimesh isn't available and can't be installed, fall back to reading just the STL/3MF header for bounding box (binary STL: parse facet count + vertices directly with `struct`, no deps) and state plainly that overhang/thin-wall analysis was skipped.

If the file is a 3MF with multiple objects/colors already assigned (common for pre-colored community models), note that multi-material settings apply even without further geometry analysis — read the 3MF's object count directly.

## Stage 2 — Classify the part

Using the manual's Part 6 quick-reference table as the base taxonomy, classify into one (or a blend) of:
- **Fast draft** — user explicitly wants speed over finish, or it's a test/fit-check print
- **Standard display** — default for sculptural/decorative models (most figurines, props, art)
- **Fine detail / figurine** — triangle density high relative to size, or user mentions faces/engraving/small features, or max_dim < 60mm with high triangle_count (small, detailed)
- **Functional / mechanical** — user says "bracket", "mount", "gear", "tool", "fixture", "load-bearing", or the geometry is mostly flat/rectilinear with thick walls
- **Flexible (TPU)** — user names a TPU/flexible filament, or model is a wearable/gasket/strap

Also independently flag, regardless of class:
- **overhang_pct_30 > 15%** → supports mandatory, Tree auto, consider branch diameter reduction
- **Never invert the threshold angle.** The app's own help text: "Support will be generated for
  overhangs whose slope angle is below the threshold. The smaller this value is, the steeper the
  overhang that can be printed without support." So a **bigger** angle means **more** support — the
  opposite of the usual 45°-rule habit. Compute support area at 20/30/45/55° from the mesh
  (`analyze_3mf.py` prints this table) and pick from the measurement: on an organic statue going
  30° → 45° doubled the supported area and 55° tripled it, so the 30° default was both the safest
  and the least wasteful choice.
- **thin_wall_flag true** → consider Spiral vase mode if it's a single open-top shell (ask the user if ambiguous — spiral vase removes top/infill entirely, confirm that's acceptable)
- **max_dim_mm > 220** on any axis → model will not fit; recommend reorientation, scaling, or splitting (Flash Studio's cut tool) before slicing at all — surface this FIRST, before any settings talk
- **is_multibody > 1** or pre-colored 3MF → walk through Part 3 of the manual (prime tower + flush strategy), count expected color changes if derivable, and warn concretely about added print time/waste rather than silently defaulting

## Stage 3 — Optimize: three profiles, one choice

Reason out three configurations before recommending one, and say what each sacrifices in a line:

- **Precision** — the thinnest layer the model's detail actually justifies, slowest outer wall,
  smallest support contact marks. Time is accepted as the price.
- **Balanced** — reliable quality with controlled time and material; the default when the user gives
  no priority.
- **Rapid** — the shortest print that still preserves structure and the geometry the user needs.

Then choose by the user's stated priority, not by preference: an overnight display piece is not a
draft, and a fit-check is not a showpiece. Compare on the axes that matter (quality, strength,
likelihood of completing, time, material, post-processing risk) and say which axes you could not
quantify. Do not score them with invented numbers or probabilities.

Constraints are hard and not tradeable: minimum printable feature width at this nozzle and layer
height; extrusion demand (speed × line width × layer height) above the filament's
`filament_max_volumetric_speed`; build volume 220 × 220 × 220 on this machine; and any combination
that guarantees failure. Levers and their consequences: `references/optimization-profiles.md`.

## Stage 3b — Produce the recommendation

Output a table with these exact rows (mirrors the actual Flash Studio tab structure, so the user can type values in directly):

| Tab | Setting | Recommended value | Why |

Cover at minimum: Layer height, First layer height, Seam position, Precise wall, Wall loops, Top/bottom shell layers, Sparse infill density + pattern, Support enable + type + threshold angle + on-build-plate-only + interface material, Prime tower enable + flush options (if multi-material), Brim type/width, Print sequence, outer wall speed.

For the support, strength and waste rows, take the values from
`references/support-and-waste-decisions.md` — it holds the settings that survived real prints on
this machine (tree style, Z gap by layer height, interface layers/spacing, wall loops for tall
branches, single-spool support, prime tower off) plus the estimate method for material.

**He asks for the complete set, not a shortlist** — "all the values for all the settings" means
machine/filament, quality, strength, support, speed, plate and misc, every row with a value, grouped
in the order the tabs present them so it can be typed straight in. A top-five answer reads as an
evasion. Keep the measured justification (bbox, base patch, support area per threshold) at the top
so the numbers are visibly derived rather than asserted, and put the long version in a printable
card beside the chat answer (PDF; state the absolute path) when the print will run overnight.

Always end with:
1. **One-line verdict**: expected print time category (quick/moderate/long) and a plain cost note (material waste expectation if multi-material).
2. **Trade-off stated explicitly**: what was sacrificed for what (e.g. "dropped infill to 12% for speed; if this will be handled/stressed, raise to 30%+") — never hide a default without saying so (problem → decision → reason → trade-off).
3. Note any geometry red flags from Stage 2 (oversized, needs supports, needs splitting) BEFORE the settings table, not buried after it.

## Stage 4 — Support engineering, not an angle habit

Measure first: support area at 20/30/45/55° with area-weighted height (`scripts/analyze_3mf.py`), so
you know whether this is a small low scaffold or a forest.

- **Confirm the angle convention from the slicer's own help text**, never from the 45° habit. In this
  build support is generated for overhangs whose slope is *below* the threshold, so a bigger number
  means **more** support.
- **Check clearance feasibility.** The Z gap must be representable at the chosen layer height and
  must exceed what the material and cooling tolerate. A gap copied from a different layer height is
  a defect, not a default: 0.265 mm belongs to a 0.24 mm print, not a 0.20 mm one.
- **Check that every contact point is reachable.** Support inside a cavity, behind a face, or under a
  finger no cutter can reach is a design problem — block it, reorient, or say the face will be
  scarred. Tighter spacing does not solve it.
- **Tree or normal follows the geometry.** Tree for isolated islands and organic forms; normal only
  where a large planar underside wants a planar roof.
- **Stability over height.** Beyond ~25 mm of branch, set `Support wall loops` = 2 and leave auto
  tree brim on; branch diameter, tip diameter and density stay at default until a tree has broken.
- **Never call a configuration optimal because its support area is smallest.** Area is a proxy;
  removal damage, contact quality and collapse risk are not in that number.

## Stage 5 — Slice before certifying

If Flash Studio can be driven (see Stage 7), slice and inspect: first-layer continuity and contact
patch; thin features still solid; supports touching the faces they were designed for; nothing
floating, nothing landing on a delicate surface; the effective gap visible in Preview; peak
volumetric demand under the filament cap; seam placement on visible surfaces.

Where slicing is impossible, name the checks you did not run and mark the verdict "provisionally
ready". A table of numbers is not a verification.

## Stage 6 — Adversarial review before delivery

Read your own answer as a hostile reviewer looking for:

- an angle convention or Z-gap rule borrowed from another slicer or another layer height;
- a recommendation justified only by convention;
- contradictory numbers (speed × width × layer above the volumetric cap);
- a support plan that cannot physically be removed;
- rounding: a gap lost to layer quantisation, a wall thinner than one extrusion width;
- a claim of optimality resting on a single proxy metric;
- the "printed fine, looks wrong" case — a print can pass every check and still be unacceptable.

An unresolved critical item blocks certification: fix it or disclose it as blocked.

## Stage 7 — Apply in the app (optional)

If the user wants it actually set in Flash Studio Desktop (not just advised), use `computer_use` to drive the app:
- Launch via `Start-Process 'C:\Program Files\Flashforge\Flash Studio Desktop\flash studio.exe'` if not already running.
- `capture(app='flash studio.exe', mode='vision')` first — background delivery mode does NOT reliably land clicks on this app; use `delivery_mode='foreground'` for every click/type/key action (confirmed empirically: background clicks silently no-op, foreground works).
- Tab bar order changes between Simple/Expert mode and the window must be captured fresh before every click — element indices from SOM are not stable across tab switches on this app; prefer coordinate clicks read directly off a fresh `mode='vision'` screenshot, scaled by whatever `bounds_scale` the most recent SOM capture reported (varies by dialog/state, re-derive each time rather than reusing a constant).
- After setting values, capture again to visually confirm before telling the user it's done.

## Stage 8 — Failure map

Name the three or four failure modes this geometry and material actually invite, in this form:

`failure mode → root cause → symptom you would see → preventive setting → how you verify it → recovery`

The full library (adhesion, warping, overhang collapse, stringing, detail loss, support collapse,
support fusion, breakage at removal, ringing, excessive extrusion demand, dimensional error) is in
`references/failure-map.md`. Rank by the geometry you measured, not by generic order, and do not
attach probabilities you cannot support.

## Stage 9 — Deliverables

In this order, compressing only when the ask is genuinely small:

1. **Geometry intelligence** — size, volume, surface, base patch, support area per threshold,
   triangle count; state what was measured and what was inferred.
2. **Risk map** — the critical features and the failure modes that follow from them.
3. **Precision / Balanced / Rapid** comparison, the one chosen, and why.
4. **Complete configuration** — every value, with units, location and reason.
5. **Change register** — original, recommended, reason, expected consequence. Mandatory whenever a
   3MF carried the author's settings.
6. **Verification checklist** — the Stage 5 checks, in the order to run them.
7. **Print card** — a printable PDF for anything overnight; state the absolute path.
8. **Evidence register** — verified / profile-derived / engineering-derived / provisional, per claim.
9. **Post-print protocol** — what to photograph, measure or log so the next recommendation improves.

Templates for 1, 8 and 9, plus the gate checklist for 4 and 6: `references/evidence-register.md`.

## Stage 10 — Calibration, but only from evidence

After a print, append one row to `references/calibration-log.md`:
`model → printer state → parameters → prediction → actual → adjustment`.

Promote a row to a reusable heuristic only when it repeats across more than one model or more than
one spool. Until then it stays a dated observation, labelled provisional. Never let one failure
rewrite a general rule: separate what was printer-specific, spool-specific and model-specific, and
say which you are generalising.

## Known pitfalls (learned live)
- Expert-mode toggle (circular switch next to Process/Global/Objects) roughly doubles fields per tab and adds a dedicated Speed tab — always check which mode you're describing values for.
- The app is Flashforge's OrcaSlicer fork ("Orca-Flashforge"); unfamiliar fields not directly verified in the live UI can be reasoned about using standard OrcaSlicer semantics, but say so if you're extrapolating rather than having seen it live.
- AD5X is single-nozzle + 4-channel toolchange (IFS), NOT IDEX — never describe nozzle offset calibration between colors; the relevant calibration is flow rate / first layer, done via the top-bar Calibration wizard (requires a connected printer).
- A toast warning ("model has >1M triangles... Simplify model") appears for dense meshes — recommend simplify for slicing performance only if triangle_count is extreme (>1-2M) AND the user's target layer height can't resolve that much detail anyway.
- **Never state a print time or gram figure you produced yourself.** Only the slicer knows. If you estimate material, state the method and label it an estimate (shell ≈ surface area × ~0.95 mm; infill = 15% of the remaining volume; PLA ≈ 1.24 g/cm³), and say the app's number after slicing is the one to trust.
- **Check the base before recommending adhesion settings.** Measure the contact patch (area of faces within ~0.6 mm of z = 0) — a wide flat base means no raft, just an outer brim; a small patch under a 100 mm print is a stability problem to raise before any settings talk.
- **On display pieces, thin features fail at support removal, not during the print.** Jewellery, fingers and topknots thinner than ~2 mm want 3 walls, bottom shells 4 and "Detect thin walls" on; raising infill instead does nothing for them.
- **Tall thin tree branches wobble.** Under ~25 mm of support, tree(auto) with default branch diameters is fine; set Support wall loops to 2 and leave auto tree brim on once branches get long, and do not touch branch diameter / tip diameter / density until a tree has actually broken.
- **Prime tower is waste on a single-colour print.** Check it in every downloaded project and turn it off unless the plate really carries more than one filament.
- **A "why did the print fail" question starts in the slicer log, and most lines there are not the print.** `%APPDATA%\\Orca-Flashforge\\log\\debug_*.log*` repeating `Slice i18n latest-version error` is the translation-update check, not a slice. `Failed to write fontlist cache` is a cache write. A real open failure is `Decompresing of archive did not retrieve all files`. Empty `FlashNetwork\\*.log` means nothing was sent to the printer — say that, do not invent a print-side cause.

## Regression benchmark

A known-geometry test case (the Shiva statue) with falsifiable expected numbers —
`references/regression-benchmark.md`. Re-run it after any edit to Stage 1a/1b (transform/geometry)
or Stage 2/4 (angle convention): if the check fails, the skill has regressed — fix before answering
another print question.
