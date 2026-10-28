# Support settings in Orca-family slicers

Applies to Flash Studio Desktop / Orca-Flashforge, OrcaSlicer, and vendor rebrands built on the
same engine (the install ships `Orca-<vendor>.dll` and a `resources/profiles/` tree).

## Where the truth is

| Question | File |
| --- | --- |
| Which printer / filament / process is selected | `%APPDATA%/<app>/<app>.conf` → `orca_presets` (a list, one entry per active nozzle setup) |
| The values each preset really has | `<app>/resources/profiles/<Brand>/{process,machine,filament}/*.json` |
| Brand-wide and engine-wide defaults | `.../process/fdm_process_<brand>_common.json`, `fdm_process_common.json` |
| The exact wording of a control | `<app>/resources/i18n/en/*.po` |
| User-saved presets | `%APPDATA%/<app>/user/default/{process,machine,filament}/` — often empty |

Each preset JSON has `name`, `inherits` and **only its overrides**. Never read one file and
quote it as the whole story: resolve the chain first
(`scripts/resolve_preset_chain.py --app "<app dir>" --filter support`).

## The two layers of the Prepare phase

1. **Process settings → Support** — global rules the slicer obeys at slice time: enable, type,
   style, threshold angle, top/bottom Z distance, interface layers and spacing, base pattern,
   XY distance, build-plate-only, support filament.
2. **Prepare-page paint tools** — per-object intent: support painting, enforcer, blocker
   (right-click the object, or the left toolbar). Painting creates no geometry; it records
   where the rules must be overridden. Nothing appears until you slice and open Preview with
   supports shown.

## Decision table

| Knob | Rule | Move it when |
| --- | --- | --- |
| Support type | `tree(auto)` for organic shapes, miniatures, isolated overhangs, cavities; `normal` only for flat wide planar overhangs or a deliberately straight wall of support | tree tips leave a bumpy roof on a large flat face |
| Threshold angle | 30° is the working default. **A bigger number means MORE support**: the engine generates support for overhangs whose slope is *below* the threshold, so raising it catches more overhangs | Raise toward 45–50 when a shelf is going unsupported (PETG, weak part cooling, unattended prints); lower toward 20–25 to leave shallow overhangs alone on a part that bridges well |
| Top Z distance | 0.7–1.0 × layer height | welding / torn surface → raise; sagging rough underside → lower |
| Bottom Z distance | same reasoning against the model below | supports fusing where they meet the part |
| Interface top layers | 2 normal, 3–4 for a visible underside, 1 when hidden | roughness vs removal time |
| Interface spacing | smaller = smoother roof, harder to remove | 0.4–0.5 when supports must snap off clean |
| Base pattern | rectilinear / lightning for minimum material; snug / grid / honeycomb for tall supports that topple | supports break or wobble mid-print |
| Support/object XY distance | 0.3 mm default | 0.4–0.5 on soft or detailed side walls that get scarred |
| Support on build plate only | check when contact marks on upper surfaces are unacceptable | leaves anything above the plate unsupported — never for one-piece geometry that needs support rising off the model |
| Support filament | a dissimilar interface material on multi-spool machines | visible undersides only; purge time is per changing layer |

## Reading a knob's direction from the app itself

Half the support knobs read backwards from their names, so take the direction from the app's own
tooltip rather than from intuition or a tutorial. The tooltip body is in the same `.po` file as
the label, as a multi-line `msgid`:

```bash
cd "<app>/resources/i18n/en"
awk '/msgid "Threshold angle"/{f=1} f&&/Support will be generated/{print; exit}' *.po
sed -n '16900,17260p' *.po | tr -d '\r' | grep -v '^msgstr ""$'   # a whole settings block
```

Grep the label to find its neighbourhood, then read the tooltip lines under it. The shipped text
is the only authority on which direction adds material — for `Threshold angle` it says support is
generated for overhangs whose slope is **below** the threshold, i.e. bigger = more support.

A key that is absent from the resolved chain has no readable value: the profile JSONs carry
overrides only, and everything else is a compiled engine default. Describe the effect and say
"leave it at the app default" instead of quoting a number you cannot source.

## FlashForge specifics (engine defaults as shipped)

`fdm_process_flashforge_common.json` and `fdm_process_common.json` set:

    enable_support                 0            <- supports off unless switched on
    support_type                   normal(auto) <- AD5M/AD5X process presets override to tree(auto)
    support_threshold_angle        30
    support_top_z_distance         0.18
    support_bottom_z_distance      0.18
    support_interface_top_layers   2
    support_interface_bottom_layers 2
    support_interface_spacing      0.5 (AD5X presets tighten to 0.2)
    support_base_pattern           rectilinear, spacing 2.5
    support_object_xy_distance     0.3
    support_line_width             96%
    support_speed                  150 mm/s, interface 80 mm/s
    tree_support_branch_angle      45, wall count 0, tree-with-infill off

Layer-height-dependent overrides sit in the process presets (for example 0.16 mm and 0.24 mm
AD5X presets move both Z distances to 0.16 and 0.20). The AD5X machine profile declares
`single_extruder_multi_material = 1`, i.e. one nozzle fed from several spools — this is what
makes a dedicated interface filament possible.

## Verification before sending

Slice, then Preview with supports visible: every overhang steeper than the threshold has contact,
no support starts in the air, no support is buried in a sealed cavity, and the supports that were
painted are the only manual ones on the plate. Save tuned values as a user preset so they survive
the next preset reload.

## Reporting

State the preset name and the values that came out of the chain, so the user can see you read
their install. If the GUI was not opened, say so in one clause and separate it from the parameter
names and numbers, which are exact.
