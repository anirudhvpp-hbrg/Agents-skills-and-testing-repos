# Local headless engine (moli)

Use when a page needs JavaScript to render, when `web_extract`/curl returns a
shell or a stub, or when you want the page as markdown, an accessibility tree,
a PNG or a PDF without opening a visible browser.

Moli (lexmount/moli) is a Rust engine with no Chromium dependency. Windows
build lives at
`C:\MITRA\tools\moli\moli-v1.1.19-x86_64-pc-windows-msvc\` with shims
`~/bin/moli` and `~/bin/moli.cmd`; Linux and macOS tarballs are on the same
releases page for the Mac mini and Termux.

## Recipes

```bash
moli fetch --dump markdown --wait-until done <url>        # readable text
moli fetch --dump semantic_tree_text <url>                 # AX tree with backendNodeIds
moli fetch --dump html <url>                               # rendered DOM
moli fetch --layout --dump screenshot <url> > page.png     # viewport PNG
moli fetch --layout --dump screenshot_full <url> > full.png
moli fetch --layout --dump pdf <url> > page.pdf
moli fetch --eval "document.querySelectorAll('a').length" <url>   # JS value as JSON
moli serve --port 9333                                     # CDP + WebDriver Classic/BiDi
```

`--dump` values are exactly: `json`, `html`, `markdown`, `screenshot`,
`screenshot_full`, `pdf`, `semantic_tree`, `semantic_tree_text`. There is no
`text` and no `links` value.

Attach an existing automation stack to the served endpoint rather than
re-driving it: `chromium.connectOverCDP("http://127.0.0.1:9333")`. The
`/json/version` endpoint answers as `Chrome/145.0.0.0` with a live
`webSocketDebuggerUrl` — that response is the proof the server is up, not the
absence of an error.

## Pitfalls

- **An invalid `--dump` value is misreported** as `error: unexpected argument
  '<url>' found`, so it looks like argument order. Read `fetch --help` before
  reordering flags.
- **Screenshots and PDFs need `--layout`.** Without it the command still
  succeeds and returns a DOM dump instead of pixels.
- **Binary dumps go to stdout only** (no `--output`); write them with a bash
  redirect. Routing the exe through PowerShell `... > page.png` produced no
  file.
- **Verify pixels with vision, not with file size.** A blank or clipped page
  is still a valid PNG; load it and look.
- **`moli serve` binds 127.0.0.1 and outlives the call** — kill it by process
  name when the task is done or the next run collides on the port.
- **A first fetch that returns content is not proof the page was really
  rendered** — confirm with `--eval "document.title"` or a link count before
  trusting an extraction from a JS-heavy site.

## Choosing an engine

- moli — DOM-first, ~1 s per page, semantic-tree output, CDP/BiDi, no
  fingerprint stealth.
- obscura — same role, adds stealth fingerprinting and a smaller memory
  footprint. Its unsigned Windows build is the kind Smart App Control may
  refuse, so run the start-up check in `mitra-tooling-standards` → "A newly
  downloaded tool binary that will not start" before choosing it, and use a
  host without SAC if stealth is genuinely the requirement.
- rust-headless-chrome / pyppeteer / headless-chrome-crawler — libraries over
  a real Chrome. Only worth it when the task also needs a browser you already
  have; the maintained engines above need no Chrome at all.

## Installing or moving it

Prebuilt archive → `C:\MITRA\tools\moli\`, keeping the versioned folder the
zip contains, then a bash shim (`exec "/c/MITRA/tools/moli/<versioned>/moli.exe" "$@"`)
and a `.cmd` shim for cmd/PowerShell. Prove it through the shim from `$HOME`,
not by calling the exe path directly — a shim with the wrong nested path
fails only when someone else uses it.
