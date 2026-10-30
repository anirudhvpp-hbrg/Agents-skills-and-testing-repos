# Visualization notes

All figures are inline SVG or CSS. No JavaScript, no external fonts, no images. The file opens offline.

## Choosing a figure

A figure earns its place only if it shows something prose cannot do efficiently: spacing in time, composition, dependency, conflict, ownership, scale. Do not draw boxes around a sentence. Length and figure count are not quality.

| Question the reader has | Figure kind |
|---|---|
| When did things happen, and how far apart? | `timeline` |
| What is the composition of each total? | `stacked_bar` |
| Where do the hours (or money) go? | `bars` |
| How uncertain is an estimate? | `range_bars` |
| What changed between two versions? | `paired_bars` |
| How long does each path take? | `gantt` |
| What flows into what, in what order? | `flow` |
| Who owns what? | `heat_table` |
| What are the ordered levels? | `ladder` |
| How many items are in each status? | `chips` plus `donut` (`from_chips` keeps one source of truth) |

## Construction rules (all implemented in the builder)

- One scale constant per chart. Segments must sum to the declared total; the builder fails if they do not.
- Label gutters are sized from the longest label, so labels are not clipped.
- Timeline: events are placed by calendar day; the builder estimates label widths and fails on overlap on one level or clipping at an edge. Use level `u2` or `d2` to separate events that fall within about ten days.
- Flow nodes: each line of node text must fit a 142 px box (about 22 characters). The builder fails on wider text; shorten or add `|` line breaks.
- Donut: dash lengths are `circumference * part / total`; offsets are the negative running sum.
- Every figure has a caption, an `alt` description (used as the SVG title) and tooltips. Color is never the only carrier: values are printed, chips carry their status as hidden text, legends include counts.
- Palette: gray, blue, orange, purple, green and red were chosen to reach at least 4.5:1 contrast against white text. Light fills (`amber`, `light`, `pale`, `mid`) automatically get dark text.

## What is checked and what is not

Checked by the builder: sums, overlap, clipping, node text width, alt text presence, palette contrast.
Not checked by the builder: whether the chart is the right chart, whether it renders well in every browser, print layout, screen-reader reading order. View the rendered page; cite what you viewed.

## Adding a figure kind

Add one function to `mitrapedia_build.py` that returns SVG or HTML, register it in `KINDS`, document its `data` in `data-schema.md`, and add a negative test to `tests/test_builder.py`. Add nothing the current subjects do not need.
