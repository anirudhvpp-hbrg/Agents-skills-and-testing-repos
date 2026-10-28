# Rendered legibility gate

- **Type:** managed skill
- **Source:** Dropbox `MITRA Memory/managed-skills/rendered-legibility-gate`
- **Guardrails:** G27, G04

## Purpose
HTML or SVG can pass every static check while rendering text at 3 to 4 px because a scaled SVG rescales its own labels.

## How it works
- Measure in a real browser at each claimed breakpoint: text against its shape, text against text, out of frame, and rendered size computed as authored size times rendered-to-bbox height.
- Floors: body at least 12 px, labels at least 9.5 px, measured as rendered pixels.
- Fix by shortening or wrapping the label, reducing letter spacing, or pinning the diagram in a scroll container; never shrink type to fit.

## What AEGIS takes
- The rendered-not-authored principle for any usability test of visual output (G27). Not implemented as code: it needs a browser.

## What AEGIS leaves
- Its CSS fixes.

This card is a summary written for this repository. The source remains the authority; it is not copied here.
