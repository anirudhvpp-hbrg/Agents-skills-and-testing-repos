---
name: chrome-extension-mv3
description: Use when building a Chrome MV3 extension or page exporter.
---

# Chrome MV3 extensions

Covers popup + content script + service worker, and the page-to-Markdown export pattern.

## Procedure
1. Files: manifest.json, popup.html/js/css, content_script.js, background.js, libs/. No bundler: vendor libs as plain files via `curl -sfLO https://cdn.jsdelivr.net/npm/<pkg>@<ver>/<dist-path>` (Readability.js, turndown.browser.umd.js, turndown-plugin-gfm.js, jszip.min.js).
2. Permissions: `activeTab`, `scripting`, `downloads`, plus `host_permissions: ["<all_urls>"]` only if the worker must fetch cross-origin (images).
3. Popup injects on click: `chrome.scripting.executeScript({files:[libs..., 'content_script.js']})`, then a second call `func: () => window.__fn()`. The isolated world persists between calls and a returned promise is awaited, so the content script just defines `window.__fn`.
4. Content script works on `document.cloneNode(true)`; copy live state onto the clone by index (`currentSrc` for lazy images, SVG bounding boxes) because the clone has no layout.
5. Page work (DOM, blob: URLs, Readability, Turndown) stays in the content script; the worker does cross-origin `fetch` (15 s AbortController, check `res.ok` and `content-type: image/*`, small fixed pool, dedupe by URL) and the download.
6. Pass images through Markdown as `![alt](@@IMG:n@@)` placeholders with a metadata array (src, alt, title, figcaption, nearest heading, nearby paragraph); the worker swaps each for a file/data URI or a Mermaid fallback.
7. Mermaid fallback: quote every label, strip quotes, brackets, parens, `|`, `#`, `;` from label text, cap label length, split caption/alt on `->`/`→`/`then` into a chain, put a `%%` comment saying it is a structural stand-in.
8. Verify without Chrome: `node --check` each file, then run libs + content_script in jsdom (`new JSDOM(html,{url, runScripts:'outside-only'})`, `window.eval` each file) on a fake page with nav/aside/cookie banner/table/code/figure; assert boilerplate absent, table and fence present, no `@@IMG` left. State plainly that real-Chrome loading was not tested.

## Pitfalls
- MV3 workers have no `URL.createObjectURL`, and `data:` download URLs hit a size ceiling on multi-MB payloads. Return the text/bytes to the popup in the message response and save there: `URL.createObjectURL(new Blob([res.md], {type:'text/markdown;charset=utf-8'}))` then `chrome.downloads.download({url, filename})`. The popup must stay open until the download starts; revoke the URL after about 60 s.
- When a user says to "address the skipped part", fix the stated ceiling in code; do not restate it as a caveat.
- Class-name prune selectors (`[class*=share]`, `sidebar`, `modal`) can match the article's own wrapper: never remove an element that is, or contains, `article, main`.
- Do not prune `header` globally; only those outside `article, main`.
- Declare `let` for locals in the worker; implicit globals persist across events.
- Workers die when idle: keep no state in variables across messages.

## Install note to give the user (every build)
1. `chrome://extensions`, turn on Developer mode.
2. Load unpacked, pick the folder that directly contains `manifest.json` (not a parent, not `libs`).
3. Pin via the puzzle-piece icon; click the icon, then the export button.
4. After code changes: reload arrow on the extension card, then refresh the tested page.
5. Errors: load errors show file and line; click "service worker" on the card for the background console. `chrome://` pages and the Web Store cannot be exported.

## Output format
- Match the output file to what the user names: "export to md" means one `.md` file, not a ZIP. When a brief says bundle/ZIP but the button says export to Markdown, default to the single named file (images inlined as base64 data URIs, failures as Mermaid) and offer ZIP as an option; ask once rather than shipping the heavier format first.
- Save the project under the user's artifacts folder with a date-prefixed folder name.
