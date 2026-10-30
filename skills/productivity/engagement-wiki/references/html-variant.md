# HTML variant of an engagement wiki

Use when the owner asks for the wiki or record as a formatted HTML page with charts. Same facts, same corrections, different rendering.

## Build

1. Compute every chart number in code from the verified source (hours per track = core + modules + F5 + capstone; ask classes must sum to the denominator; assert it). A chart that contradicts the prose is worse than no chart.
2. Convert the existing Markdown pages with the `markdown` package (`extensions=['tables','sane_lists']`); it is present in the 3.13 venv (`C:/MITRA/venv313`) and absent from the default python. Drop each page's H1, keep the rest as collapsible `<details>` sections.
3. Put the visuals first, hand-built as inline SVG/CSS with no external libraries or fonts (works offline and in print): stat cards, stacked hours bar per track, donut per coverage count (one donut for the current file, one for the earlier count when both are cited), dated mail/call timeline colour-coded by sender, decisions-for-the-client table, corrections table (earlier claim, corrected, source id).
4. Keep the status banner ("proposed, not approved") and the not-read list on the page; a visual layer must not make the record look more complete than the evidence.
5. Write the build script with write_file and run it with the interpreter that has `markdown`; do not inline it in a shell heredoc.

## Check before reporting

- Tag balance: count `<svg`, `<table`, `<details`, `<section` against their closers.
- Render with headless Chrome (`chrome.exe --headless --disable-gpu --hide-scrollbars --window-size=1200,2600 --screenshot=<png> file:///...`, spaces as %20) and inspect the PNG for overlap, clipped labels and broken columns.
- Save to the artifacts folder with a date-prefixed name; leave the Markdown pages in place.
