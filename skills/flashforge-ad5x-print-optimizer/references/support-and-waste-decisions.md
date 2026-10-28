# Support, strength and waste decisions (FlashForge AD5X / Flash Studio)

Depth for Step 3 of the skill. Everything here was either read out of the installed app's own
profile files or measured off a mesh in print space; re-read the app if a profile changes, and
re-measure if the model changes.

## The support block, and why each value

| Setting | Value | Reason |
|---|---|---|
| Enable support | On | It ships **off** in the AD5X process presets — nothing generates until it is ticked |
| Type | Tree (auto) | Branches reach under arms and knees with a fraction of the plastic of towers |
| Style | Default (organic) | Merges branches and touches the part as little as possible |
| Threshold angle | 30° unless the measured table says otherwise | Bigger number = MORE support. On an organic statue 30°→45° doubled the supported area, 55° tripled it |
| Top / bottom Z distance | ≈ 0.75–1.0 × layer height (0.18 mm at 0.20 layers) | The gap that decides weld-versus-release. Never carry a downloaded project's gap across a layer-height change |
| Top / bottom interface layers | 2 / 2 | 3–4 when the underside is a visible face; 1 when hidden |
| Interface spacing | 0.2 mm | 0.4–0.5 mm when support must release easily |
| Base pattern / spacing | Rectilinear / 2.5 mm | Light and stable for supports under ~25 mm; Grid/Honeycomb for tall towers |
| Support/object XY distance | 0.3 mm (0.4–0.5 on delicate side walls) | Keeps contact marks off visible surfaces without giving the overhang room to curl |
| On build plate only | Off | On blocks support that must rise from the model itself |
| Critical regions only | Off | Too aggressive — it skips flat undersides |
| Don't support bridges | Off for display pieces | PLA bridges well, but a failed bridge on a showpiece costs the print |
| Independent support layer height | Off | Predictable contact beats the time it saves |
| Support wall loops | 2 once branches are long | Thin branches over ~25 mm wobble; 0 means auto |
| Tree branch angle | 45° | Preset value; bigger reaches further and is less stable |
| Auto brim width / tree brim | On / 5 mm | Wide foot stops trees tipping on a long print |
| Branch diameter · tip diameter · density · distance | App default | Only touch after a tree has actually broken |
| Support filament / interface filament | 0 — same spool as the part | A second plastic means purge waste at every layer switch |
| Support speed / interface speed | 150 / 60 mm/s | Slower roof gives a cleaner contact face |

## Strength for display pieces

- **3 walls**, not 2. Armlets, fingers, jewellery and topknots are usually under 2 mm; they fail
  when support is pulled off, not while printing.
- **Bottom shell layers 4** when the piece has a heavy base that will be handled.
- **Top shell layers 5**, infill 15 % gyroid or crosshatch — more infill does nothing for thin
  features and costs plastic on a solid-looking statue.
- **Detect thin walls: On**, and **Ensure vertical shell thickness: All**, when the model has
  sub-2 mm detail. This changes the outcome more than any infill setting.

## Waste levers, in order of how much they save

1. **Prime tower off** on a single-colour print. On a multi-colour print leave it on unless this
   spool has already blobbed the tower and shifted a layer. One AD5X user saw that above about
   5 mm of tower and turned the tower off while leaving flush on. Another video treats the tower
   as what restores nozzle pressure. Name which case you are in. Do not copy either as a default.
2. **One spool for everything, unless the underside is a face and a non-welding plastic is already
   loaded.** A PETG interface under PLA released easier on one mask and still left a scar. The
   price is a filament change at every interface layer. Read the change count from Preview. Do not
   guess it. The slicer's gram total omits firmware purge — one frog read 25 g on screen and 122 g
   on a scale. Never "correct" that with a made-up factor. Weigh model, tower, and poop separately.
3. **The measured-minimum threshold angle**, not a habitual 45 °.
4. **Tree, not normal.**
5. **No raft when the base contact patch is wide** (tens of cm²); an outer brim of ~5 mm is the cheap
   insurance instead.
6. **Lower infill only after walls are right.** 15 % is a floor for a piece that will be handled.

## Material estimate (say it is an estimate)

```
shell   ≈ surface_area_cm2 × 0.095      # ~0.95 mm effective shell: 3 walls + 5 top + 4 bottom
infill  = (solid_volume - shell) × 0.15
PLA mass ≈ volume_cm3 × 1.24 g/cm3
```

State the method in one line and add "the figure the slicer prints after slicing is the one to
trust". Never present a computed print time as fact.

## Reading a downloaded 3MF's own settings

`Metadata/project_settings.config` holds the author's whole configuration, so the useful output is a
**file had / set to / why** table. The same handful of rows are wrong again and again:

- Z gap inherited from a different layer height (e.g. 0.265 mm set for 0.24 layers).
- Prime tower enabled with one filament loaded.
- `wall_loops: 2` on a model with thin features.
- Independent support layer height on, which makes the contact gap unpredictable.
- Support wall loops 0/auto on tall branches.
- Speeds set for throughput on a piece whose faces will be looked at.

## AD5X profile values worth knowing (as installed)

- Build volume 220 × 220 × 220 mm, 0.4 nozzle.
- `Flashforge PLA Basic @FF AD5X`: nozzle 210 °C (first layer 215), bed 60 °C, flow 0.98,
  max volumetric speed 8 mm³/s, fan 100 % from layer 2.
- `0.20mm Standard @FF AD5X`: 0.20 mm layers / 0.25 first layer, 3 walls, 5 top / 3 bottom shells,
  15 % crosshatch infill, outer wall 200, inner 300, infill 270 mm/s, travel 500, brim auto 5 mm,
  prime tower enabled (turn it off for single colour), arc fitting off.
- Slower outer wall (120–150 mm/s) is the single biggest surface-quality gain on a display piece,
  and the one place where spending time is worth it.
