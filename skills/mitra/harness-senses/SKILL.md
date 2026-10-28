---
name: harness-senses
description: Use when MITRA must see a deck, PDF, video or JS lib.
version: 1.0.0
author: MITRA
license: MIT
metadata:
  hermes:
    tags: [senses, rendering, office, media, javascript]
    related_skills: [powerpoint, docx, xlsx, pdf, client-deck-review]
---

# Harness senses (render · office · media · jsx)

Four senses the Python runtime cannot supply, wrapped in one CLI: `senses`
(`C:\MITRA\tools\senses\senses.py`, stdlib only; shims `~/bin/senses`, `~/bin/senses.cmd`). Use it instead of
hand-rolling a Chrome, PowerShell or ffmpeg command line. Every subcommand prints one JSON object and exits 0/1,
so read `status` rather than guessing from silence.

```
senses render <html|url> --out <file.pdf|file.png> [--kind pdf|png] [--page a4|a4-tight|letter|slide16x9|slide4x3] [--width 1280 --height 720]
senses office <doc> --to pdf|csv|xlsx|txt|png --outdir <dir>
senses media  <file> [--thumb out.png --at 00:00:01] [--gif out.gif --duration 2 --fps 12] [--transcode out.mp4] [--audio out.wav]
senses jsx    pkg@ver [pkg2@ver ...] --script "<ES module source>" [--keep]
senses selftest
```

## Sense vs prosthetic

A **sense** is in-process: usable inside the turn, every turn (`stdlib`, `numpy`, `sqlite3`, `psutil`).
A **prosthetic** spawns something — Chrome, PowerShell COM, ffmpeg, node — and costs a round trip plus a
spawn that can paint a window. `senses` exists so every prosthetic behind it is spawned one way, under the
no-console rule. When a capability needs a spawn, wrap it in `senses` rather than hand-rolling the command
line in a session; when a wheel can do the job, the wheel wins because it is a sense.

## When to use which

- **render** — HTML you wrote or was handed to you must become a PDF or a PNG: decks, one-pagers, client-shareable
docs, slide previews, print checks. This is the harness's file-producing HTML renderer; there is no wkhtmltopdf.
  To *read* a live page instead of producing a file — especially a JS-heavy one `web_extract` cannot reach — use
  the local headless engine (moli), not `render`: the blocked-page-recovery skill carries the recipes, in its
  local-headless-engine reference.
  `--page slide16x9` injects `@page { size: 1280px 720px; margin: 0 }`, which is what makes a deck export as
  16:9 instead of A4 letter.
- **office** — a real Office file must be read, converted or published: legacy `.doc/.xls/.ppt` (openpyxl,
python-docx and python-pptx cannot read those), PDF export through the same engine a client's reviewer uses,
or per-slide PNGs of a deck. Also the cheapest way to get a workbook to CSV with Excel's own coercion rules.
- **media** — any audio or video: duration, codec/stream facts, a thumbnail at a timestamp, a short GIF, a
  transcoded MP4, or a 16 kHz mono WAV for transcription.
- **jsx** — a JavaScript library is genuinely the right tool for one job (exceljs, pdf-lib, sharp, docx). It
  installs into a throwaway directory under the scratch tree, runs, and is deleted. Nothing is added to the
  runtime's dependency set, so no Smart App Control lottery and no drift.

## Rules that cost time

- **Office COM is Windows-only.** `office` and `render` exist on this host; the Mac mini and Android do not have
  them. Never describe either as a fleet capability — say which device has it.
- **Never leave an Office process alive.** The PowerShell body sets `Visible=false`, `DisplayAlerts=false` and
  quits in a `finally`; if you write your own COM snippet, do the same or Excel stays resident and later opens
  files read-only behind a lock.
- **The bundled Playwright Chromium is broken here.** `tools\chromium-1208\chrome-win64\chrome.exe` starts, then
  its network and GPU services crash and it never writes output. The tool tries installed Chrome, then Edge, then
  that build last. Do not reorder it to the front "because it is bundled".
- **A Chrome timeout is not a failure.** Chrome can write the file and then linger behind a crashed helper; the
  tool checks the output and reports `timed_out` separately from `status`.
- **Outputs carry the source extension** (`probe-xlsx.pdf`, `probe-pptx.pdf`, `shots/probe-pptx/slide-01.png`).
  A workbook and a deck with the same stem would otherwise overwrite each other's PDF.
- **Nothing may flash a console.** Every spawn uses `CREATE_NO_WINDOW`; keep it if you extend the tool.
  Owner rule 2026-10-21.
- **PDF page size comes from `@page`,** not from a CLI flag. If a client PDF comes out letter-sized, the source
  HTML is missing the `@page` rule.

## Verification

Run `senses selftest` after any change: it builds its own fixtures and asserts 8 checks (render PDF header +
1280x720 PNG, xlsx→csv content, xlsx→pdf, pptx→pdf, pptx→slide PNG, media probe/thumb/gif/audio, ephemeral
dayjs). 8/8 PASS is the acceptance bar. For a one-off, verify the artefact itself: a PDF must start `%PDF-`, a
PNG must be the pixel size you asked for, and CSV content must contain a value you put in.

Full inventory and rationale for every sense, Python and non-Python:
`Documents\Mitra Hermes\Ops Notes\Skills\senses\HARNESS-SENSES.md`.
