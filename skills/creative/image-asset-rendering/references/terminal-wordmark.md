# Rendering ANSI-Shadow terminal art to a PNG wordmark

For banner modules like `hermes_cli/banner.py`: a rich-marked constant holding six lines of
ANSI Shadow art (block glyphs plus box-drawing corners).

## 1. Pull the art out of the source constant

```python
import re
src = open('hermes_cli/banner.py', encoding='utf-8').read()
raw = re.search(r'MITRA_HERMES_LOGO = """(.*?)"""', src, re.S).group(1)
art = [re.sub(r'\[/?[^\]]*\]', '', ln).rstrip() for ln in raw.split('\n')]   # strip rich markup
print([len(l) for l in art], sorted(set(''.join(art))))                     # columns + glyph set
```

ANSI Shadow needs only `█ ═ ║ ╔ ╗ ╚ ╝` and space. Consolas (`C:/Windows/Fonts/consola.ttf`)
covers all of them; a font missing one renders it blank, so check the set before trusting the
output.

## 2. Sample the palette and geometry from the asset being replaced

```python
from PIL import Image
im = Image.open('assets/banner.png').convert('RGB')
print(im.size, sorted(im.getcolors(1 << 20), reverse=True)[:6])   # exact hexes to reuse
# colour-run dump down one column shows band boundaries: two text rows per colour
# => row height = band height / 2
```

Typical result: background `#141414`, bands `#FFD700` / `#FFBF00` / `#CD7F32`, two text rows each.

## 3. Render supersampled, then downscale once

```python
from PIL import Image, ImageDraw, ImageFont
BANDS = ['#FFD700','#FFD700','#FFBF00','#FFBF00','#CD7F32','#CD7F32']   # one colour per text row
BG, F, S = '#141414', 'C:/Windows/Fonts/consola.ttf', 80               # S = supersample size
f = ImageFont.truetype(F, S)
adv = f.getlength('█')                 # cell width  == advance
asc, desc = f.getmetrics()
ch = asc + desc                        # cell height == natural line height (never hand-picked)
nc = max(len(l) for l in art)
mx, my = 1.2 * adv, 1.0 * ch           # margins in cell units
W, H = int(mx*2 + nc*adv), int(my*2 + len(art)*ch)
img = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(img)
for r, line in enumerate(art):
    d.text((mx, my + r*ch + asc), line, font=f, fill=BANDS[r], anchor='ls')
fin = img.resize((2112, round(H * 2112 / W)), Image.LANCZOS)
fin.quantize(colors=192, method=Image.MEDIANCUT).save(out, optimize=True)
```

`anchor='ls'` (left, baseline) with the baseline at `row*ch + ascent` is what puts box-drawing
glyphs and full blocks in the same cell; drawing without it drifts the outlines off the bodies.

## 4. Verify

- Read the PNG back with vision: exact string, complete letters, nothing clipped, bands clean.
- A/B: paste old above new at the display width into one image and compare in a single look.
- Confirm the committed bytes: `sha256sum <path>` vs
  `git cat-file -p origin/main:<path> | sha256sum`.

## What does NOT work

Cutting an 11×26 px mask per character out of the existing PNG and re-tiling it for a new string:
re-rendering the *same* text this way is pixel-perfect, which makes it look validated, but any
different string garbles because each cell carries neighbouring ink and the source font's
sub-cell anchoring. Also, a hand-chosen row height (e.g. 26 px for an 11 px cell whose font em
is 21 px) leaves 5 px seams between rows and chops the letters into horizontal strips.
