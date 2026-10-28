---
name: image-asset-rendering
description: Use when creating or regenerating brand image assets.
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [image, png, pil, wordmark, banner, readme, branding, assets]
    category: creative
    related_skills: [github, mitra-harness-deployment]
---

# Image Asset Rendering

Making or replacing a raster asset that carries product identity — a README banner, a wordmark,
an app icon, a badge. The asset is generated, not drawn by hand, and it is generated from the
same string the product actually prints.

## When to Use

- The product was renamed or rebranded and a static asset still shows the old name.
- The user asks to "update the image" / "fix the banner" in a repo, often with a screenshot of
  the running product attached.
- A README, docs page or app needs a wordmark, hero banner, icon or badge generated from code.
- An existing PNG must be regenerated at higher resolution or smaller file size without changing
  how it reads.

Not for: diagrams, infographics, decks or web mockups (those have their own skills), and not for
editing a photo.

## Rules

1. **Source of truth is the code, not the old image.** Grep for the identity string
   (`MITRA_HERMES_LOGO`, `PRODUCT_NAME`, a version constant) and render from it. An asset that
   was rendered from a constant goes stale the moment the constant changes, and nothing in the
   repo will tell you — the file still looks fine.
2. **What ships defines "correct".** If the user hands you a screenshot of the running product,
   that screenshot is the specification: letterforms, colours, background, spacing. Look at the
   real pixels before rendering, and compare the result against them afterwards.
3. **Match the existing asset's palette by sampling, not by eye.** `im.getcolors()` gives the
   exact hexes already in the repo; inventing near-miss golds and bronzes is instantly visible
   next to the original.
4. **Output 2x the display width.** A README slot is ~1000 px; emit ~2100 px so GitHub's
   downscale stays sharp. Flat-colour art quantizes well (see step 5) — size is not a reason to
   emit small.
5. **The alt text is part of the asset.** Every localized README that embeds the image carries
   the product name in `alt=`; update them all in the same commit, or screen readers keep
   announcing the old name.

## Procedure

1. Find the source of truth: `search_files` the identity string, then find the asset that
   embeds it (`grep -n 'assets/' README*.md`).
2. Measure the current asset with code, not vision: size, mode, palette, ink bounding box, and
   the per-column colour runs that reveal the band/row geometry.
3. Render supersampled (3–4x) with a real font via PIL, then downscale once with `LANCZOS`.
   Hand-placing rectangles or re-using cropped tiles produces seams; a font plus one downscale
   produces the anti-aliasing a terminal renderer would.
4. Save with `optimize=True` and `quantize(colors≈192, method=MEDIANCUT)` for flat-colour art;
   check the delta against the pre-quantize render — max ≤20 per channel and mean <1 is invisible.
5. Verify with vision by reading the final PNG back: the letters must be the intended string,
   complete, unclipped at the canvas edge, with clean bands. Then A/B it: stack the old asset
   above the new one at the target display width in one image and compare style in a single look.
6. Commit the asset with the README/alt-text edits; verify the push by blob hash, not by a
   browser view (see the `github` skill).

## Pitfalls

- **Never rebuild a wordmark by cutting per-cell glyph masks out of an existing render and
  re-tiling them for a different string.** Cell slices carry the neighbouring glyph's ink and the
  source font's sub-cell anchoring, so a new string assembles into garbled letters even though
  re-rendering the *original* string this way looks perfect. Render from the character data with
  a font.
- **Cell height must equal the font's natural em (`ascent + descent`); cell width must equal
  `font.getlength('█')`.** Pick anything else and full-block glyphs (█) leave 5–9 px seams
  between text rows: the letters break into horizontal strips and read as noise.
- **Different source font ⇒ different aspect is honest.** A regenerated wordmark at the font's
  natural cell (~0.54 w/h) will be wider than one hand-tuned to ~0.42. Keep the letterforms
  clean rather than non-uniformly stretching the image to match unknown original metrics; say so
  in the handover instead.
- **Don't ship a crop of the user's screenshot as the wordmark** unless they asked for a
  screenshot: it is clipped at the window edge, low-resolution, and carries UI that is not part
  of the identity.

## Reference

`references/terminal-wordmark.md` — full working recipe for rendering ANSI-Shadow / box-drawing
terminal art to a PNG (banner modules), including the char set, band colouring, and the exact
PIL calls.
