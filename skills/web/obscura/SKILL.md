---
name: obscura
description: "Use when a page needs JS: headless fetch, render and CDP."
version: 1.0.0
author: Mitra Hermes
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [Browser, Scraping, Rendering, CDP, MCP]
    related_skills: [blocked-page-recovery, harness-senses]
---

# Obscura — headless browser engine

## When to Use

Load this when a task needs a page's rendered DOM, a bot-walled page, a bulk scrape, a screenshot or
PDF of a live page, a CDP endpoint, or any browser work on a host without Chrome. Do not load it for
a plain HTML article (`web_extract` is cheaper) or for authenticated clicking (use `browser_exec`
over real Chrome).

A Rust browser that runs real JavaScript on V8, renders natively (no Chromium), speaks CDP, and
serves 38 `browser_*` MCP tools. ~70 MB binary. Installed on this box at `C:\MITRA\bin\obscura\`
with the shim `obscura` on PATH. Install/update any device with
`python C:/MITRA/tools/install_obscura.py`; health gate `python C:/MITRA/tools/obscura_selftest.py`.

## Pick the right tool first

| need | tool |
|---|---|
| read an article, docs page, article-like HTML | `web_extract` (cheapest) |
| page behind a bot wall, paywall tease, or JS-only render | **obscura `--stealth`** or `fetch --dump markdown` |
| structured DOM-first extraction for an agent | moli (`semantic_tree_text`) |
| click through a login, fill forms, real user profile, extensions | `browser_exec` (real Chrome) |
| bulk scrape of N URLs with concurrency | `obscura scrape` |
| a browser inside an agent loop with no Chrome installed | obscura MCP `browser_*` tools |

Chrome is the right answer for authenticated interactive work; obscura is the right answer for
rendering at scale, for hosts without Chrome, and for pages that refuse a stock headless client.

## Recipes verified on this install (v0.2.5)

```bash
obscura --version                                            # 0.2.5
obscura fetch -q <url> --eval "document.title"                # JS runs, value printed as JSON
obscura fetch -q <url> --dump markdown                       # token-cheap read
obscura fetch -q <url> --dump html|text|links|assets|cookies|original
obscura fetch -q <url> --selector "main" --dump text          # narrow to a CSS selector
obscura fetch <url> --screenshot 'C:\path\out.png'            # render-enabled build only
obscura scrape -q --format json --concurrency 10 <url1> <url2> ...   # parallel, uses obscura-worker
obscura serve --port 9222                                    # CDP: Playwright/Puppeteer connect
obscura --stealth fetch -q <url> --dump markdown              # fingerprint + TLS impersonation + tracker block
obscura fetch -q <url> --storage-dir C:\state --dump cookies   # persistent jar across processes
obscura mcp                                                  # stdio MCP server, 38 browser_* tools
```

`serve` answers `/json/version` as `Chrome/145.0.0.0` with a `ws://…/devtools/browser` endpoint;
`Target.createTarget` → `Target.attachToTarget {flatten:true}` → `Page.navigate` → `Runtime.evaluate`
→ `Page.printToPDF` all work, so existing CDP code needs no adapter.

## Pitfalls (each one cost a call)

- **Global flags come before the subcommand, fetch flags after it.** `obscura -q fetch …` fails with
  `unexpected argument '-q'`. Same for `--stealth`, `--obey-robots`, `--allow-private-network`,
  `--v8-flags` (global) versus `--dump`, `--eval`, `--selector`, `--wait`, `--timeout`, `--storage-dir` (fetch).
- **`--storage-dir` at the top level is silently ignored by `fetch`** — it is only read by `mcp`
  there. Pass it after the subcommand or cookies never persist and no file appears in the dir.
- **Output paths must be native Windows paths.** `--screenshot /c/Users/...` writes to a literal
  `c\Users\...` directory and still reports success.
- **Loopback and RFC1918 are blocked by default** (SSRF guard). Local dev needs
  `--allow-private-network`, or `OBSCURA_ALLOW_PRIVATE_NETWORK=1`.
- **There is no `--fail` or `semantic_tree` dump here** — those are moli's flags. Obscura has
  `original` (raw response body) where moli has nothing, and `text` where moli has `semantic_tree_text`.
- `obscura-worker.exe` must sit beside `obscura.exe`; `scrape` spawns it and fails without it.
- Windows refuses the unsigned download under Smart App Control — this install is signed with the
  local MITRA tool-signing cert. Re-sign after any update, or the exe stops running:
  `powershell -NoProfile -ExecutionPolicy Bypass -File C:\MITRA\tools\sign_binary.ps1 -Path <exe>`.
  Never disable SAC to make a tool run (owner rule).

## Cross-device

`install_obscura.py` resolves the right asset per host and verifies GitHub's published digest:
Windows x86_64 (needs the signing step), macOS x86_64/arm64, Linux x86_64/arm64 (glibc 2.35+).
It **refuses** Termux/Android (Bionic, not glibc) and Windows ARM64 (no upstream build) rather than
installing something that cannot load. Installs to `C:\MITRA\bin\obscura` on Windows,
`~/.mitra/bin/obscura` elsewhere, shims beside it; `--check` reports, `--uninstall` reverses.
macOS downloads via curl carry no quarantine flag; the script strips it if a browser fetched the zip.

## Harness integration points

- PATH shim `~/bin/obscura` (+ `.cmd`) — every bash session and subprocess can call it.
- MCP server `obscura` in `config.yaml`, 38/38 `browser_*` tools — available in **new sessions**
  (or after `/reload-mcp`); trim with `mitra mcp configure obscura` if the tool list costs too much context.
- Capability `web.headless_browser` in the estate registry (`MITRA Memory/system/capabilities/registry.json`).
- Health gate: `python C:/MITRA/tools/obscura_selftest.py` — 9 checks (version, eval, markdown,
  render, CDP endpoint, MCP tool count, and on Windows the SAC/signature state), exit 1 on failure.
- Pinned source at `C:\MITRA\src\obscura` (tag v0.2.5, commit bd95294) for provenance; building it
  needs Rust + MSVC, which this box does not have — use the release binary.
