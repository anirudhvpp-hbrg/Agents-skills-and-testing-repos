# What 15 AD5X videos actually taught, and what not to copy

Read 2026-10-21 from English transcripts, not from titles. 15 of 15 fetched.
A number below is that speaker's observation. It is not a setting for the next model
until this machine and this spool have shown the same thing.

| # | Video | id | What it is good for |
|---|---|---|---|
| 1 | Orca FlashForge Setting for AD5X | pDM9kGvNt-M | One user's changed fields. Mostly a 0.6 mm nozzle and rapid PETG. |
| 2 | How to Use AD5X for Multicolor Printing | 35DpMT3fjPU | Load IFS, then open advanced settings. No numbers. |
| 3 | Multicolor in stock Orca vs Orca-Flashforge | qAIh2ZQ2JXU | Slot order is the filament list. Stock Orca does not sync IFS. |
| 4 | The ONLY Orca Flashforge tutorial | qSaXOn6l70k | Rotate before supports. Preview warns. Tree vs normal. |
| 5 | PETG interfaces for PLA supports | MYLuzS6TK64 | One mask. PETG interface released easier. 29 changes. Still scarred. |
| 6 | Purge not in the slicer | n1LTD-E8fDg | Firmware owns purge. Slicer grams omit it. Short retract does not make swaps fast. |
| 7 | So Much Waste | rlTWq5BJpjQ | One frog: slicer 25.14 g / 6 h 1 min; scale 122 g (14 model + 108 purge and tower). |
| 8 | Custom enclosures | v9vRlbnmh_Y | One panel: 838 filament changes, 323 g, over a day. Slicer hid the waste. |
| 9 | Waste vs Bambu A1 | AAoTPcPOR2E | One keychain: AD5X waste 6.5 g, A1 8.3 g. Not a law. A1 looked sharper. |
| 10 | TPU and multi-material | CCVAsDSqnjE | Repeat TPU fails from a gap at the cutter, filament buckle, clog. Not a speed knob. |
| 11 | Deep dive review | G-WBeTRClSo | 220 mm cube, quick-swap nozzle to 300 C, IFS is a switcher not a second nozzle. |
| 12 | 180-day review | EfxTrver7f0 | Light stringing on color changes, plucked off. One unicorn needed supports. |
| 13 | Unboxing and test prints | 0n-9mSPrWrY | Prime tower restores pressure. TPU and PLA do not stick; he printed a raft. |
| 14 | Compatible software | TAFw1HUiA-E | IFS slot pick in Flashforge's own software is the easy path. 751 characters. Thin. |
| 15 | Ricky Impey review | kW8Jy09-ns4 | Short tubes let TPU through IFS. Complex TPU still failed. Spool holders fight retract. |

## Use these. They showed up in more than one place, or they were measured.

1. **Do not quote the slicer's gram figure as the cost of a multi-color print.**
   Purge is done by the printer firmware. Orca-Flashforge often omits it (videos 6, 7, 8).
   The only cost number that counts is a scale: model, tower, and the poop pile, separately.
   One measured miss was 25 g on screen and 122 g on the scale. Say that gap exists. Do not
   invent a multiplier to "correct" it.
2. **Count filament changes in Preview before calling a complex color design printable.**
   29 changes was a mask with a PETG interface. 838 changes was one enclosure panel.
   If the count is in the hundreds, the design is the problem. Offer one color, or paint
   only the faces that need a second color. Do not "optimize infill" to save that.
3. **Filament list order is IFS slot order** when the file is sent from stock Orca.
   Orca-Flashforge asks you to confirm the map. Stock Orca does not, and it will print the
   wrong color without an error (video 3). Say which software the user is in before Send.
4. **Rotate the model before you enable support** (video 4). A support plan for a bad pose
   is the expensive answer.
5. **Default PLA supports on this machine are hard to pull off.** The PETG-interface test
   (video 5) needed cutters on the all-PLA mask and less force on the PETG-interface mask.
   The scar was smaller, not gone. Use a second material for the interface only when a slot
   already holds PETG (or another plastic that will not weld to the part), the underside is
   a face people will see, and the user accepts the change count the slicer shows.
   Same-spool first: raise the Z gap toward 1x layer height and open interface spacing before
   adding a material.
6. **TPU through IFS is possible and not a settings problem when it jams on the second print.**
   Video 10: a gap between the extruder gear and the guide lets TPU buckle; the cutter then
   cannot retract it. Video 15: complex flexible models failed even though a simple change
   worked. Tell the user to check the cutter and the path, not to drop outer-wall speed and
   hope. PLA and TPU do not bond (video 13). A raft or an interlock is a design choice.
   If TPU is the first material down, expect warp.
7. **A bad first layer is Z offset until offset is settled, then flow.** Live Z on the
   printer is the knob (video 1: 0.01 to 0.05, either sign, and stop before the nozzle
   scrapes). Flow rate and pressure advance come from that spool's calibration prints, not
   from a downloaded profile and not from video 1's 0.95 and 0.02.
8. **Cap speed with the filament's max volumetric rate**, not by editing every speed field
   because a video said the print was fast (video 1). Confirm the nozzle in the machine
   preset is the nozzle on the toolhead. A 0.6 mm user's line widths are wrong on a 0.4 mm
   AD5X.

## Do not copy these. They are one spool, one nozzle, or they contradict each other.

- Video 1 retraction 0.8 mm at 35 mm/s, wipe 2 mm, Z hop on top surfaces only, seam gap 6%,
  fuzzy skin 0.5 / 0.1, 6 top shells, 10% infill, tree brim off, Z distance 0.22 mm,
  interface spacing 0.35 mm, branch diameter 5 mm. He was on a 0.6 mm nozzle and rapid PETG.
  He also said the PETG range is 220-260 C and then set the nozzle to 270 C. Do not use 270.
- Video 1 turns the prime tower off because blobs on a tall tower knocked the nozzle and
  shifted layers, and he still enables flush. Video 13 says the tower is what restores
  pressure so the model does not have gaps. Both can be true. For a single color, tower off.
  For multi-color, leave the tower on unless this spool has already blobbed and shifted,
  and say which observation you are using.
- Video 9's "AD5X wastes less than an A1" is one keychain. Video 7's frog wasted 108 g.
  Do not pick a winner.
- "No brim" (video 1) is wrong when the measured base patch is small under a tall part.
