---
name: appdeveloper
description: Use when building a Windows MSI or Android app.
version: 1.2.0
author: MITRA
license: private
metadata:
  hermes:
    tags: [windows, msi, android, apk, tauri, on-device-ml, wireframe]
    related_skills: [ponytail-code-style, test-driven-development, dogfood, harness-senses]
---
# appdeveloper

## When to Use
Any request to design, build, package or review a Windows (MSI/MSIX) or Android (APK/AAB) app, including "show me the architecture/UI first" and requests to add features or rename an app mid-design.

This skill covers Windows (MSI/MSIX) and Android (APK/AAB) apps, built in seven gated stages with two sign-offs before any code.

The agent card is the source of truth. Read it first and follow its stages in order:
`C:\Users\aniru\Dropbox\MITRA\40 MITRA\40 Agents\appdeveloper\AGENT.md`
(references/ and templates/ sit next to it).

Non-negotiables:
- Stage 4 (screen spec MD) and stage 5 (clickable HTML wireframe) each stop for Anirudh's sign-off. Write no app code before both.
- Build the update path and the `doctor` self-test first (v0.0.1), then add features in vertical slices.
- Label every result SIM / SRC / ART / REAL. Done = every R-ID passes on the installed artifact on a clean machine.
- Footprint contract: ≤ 500 MB installed (target 300, models included) and ≤ 1.5 GB peak RAM (target 1.0). CI gate G-FP fails the build when either is exceeded. See the agent's references\footprint-budget.md, which also lists measured model file sizes. Use those real sizes, not params × bits.
- The footprint contract is a default, not a law: Anirudh can lift it per app in the stage-1 brief (he did for vision/3D apps). When lifted, replace G-FP with G-OPT: an optimisation pass at the final build with before/after size and RAM attached. Read the brief before enforcing a cap.
- On-device models must be < 1 B params, picked by an eval on target hardware, shipped as a separate data package, with a ledger row and a no-model fallback. This applies to SLM apps; vision/3D apps follow references\vision-3d-stack.md instead.
- A big build request ("develop X, then make the MSI") starts at stage 1: review the prompt for conflicts (detail vs watertight, target VRAM vs the real GPU, speculative features), write the brief with R-IDs and acceptance checks, ask the few direction-changing questions, and stop for sign-off. Do not jump to code even when the environment is already installed.
- Vision/3D apps (OpenCV, PyTorch, SF3D, InstantMesh, TensorRT): read the agent's references\vision-3d-stack.md. Packaging rule: thin MSI + separate runtime pack + model pack; compiled CUDA extensions are per GPU architecture and TensorRT engines are per GPU, so build them on the target or ship several arches. Check each dependency's licence (SF3D community licence, nvdiffrast non-commercial) before any shared or client release.

Windows CUDA/native-extension builds (pytorch3d, nvdiffrast, SF3D texture_baker): see references/windows-cuda-builds.md.
Stage evidence (registry checks, framework spike with measured MSI size and RAM, wireframe query-string rendering and PNG checks): see references/stage-evidence-recipes.md.

Cross-platform ML apps (one codebase for MSI + APK/AAB, on-device ML, local LLM, offline search): read the agent's references\cross-platform-ml-playbook.md (Anirudh's playbook, 2026-10-29).
- Default candidate at stage 2: Tauri 2 + ONNX Runtime (`ort`) + Zvec or SQLite Vector + llama.cpp only if an LLM is required. Alternatives: Flutter, .NET MAUI; Electron is Windows-only and needs a separate Kotlin app.
- ML rule: same model on both platforms = ONNX Runtime; Android-primary PyTorch = ExecuTorch; chat LLM = llama.cpp GGUF (ORT-GenAI first where the model is supported). One ONNX embedding model serves search on both platforms.
- Search is hybrid: vector top-K + FTS5 top-K, merged and reranked.
- Packaging: MSI via WiX (Tauri `--bundles msi`, electron-builder, or a WiX project for MAUI/Flutter); APK for testing, AAB for Play; `--split-per-abi` when size matters. Package MSI + AAB first, then add slices.
- It is stage-2 input, not an override: score it and spike it, and keep the footprint contract and the < 1 B model rule unless the brief lifts them. The playbook carries the registry verdicts. Several of its original names were wrong for some OS or stale (`flutter_hybrid_search` is not on Windows; use `llama-cpp-2`, not `llama-cpp-rs`; there is no `ort-genai` crate; npm Zvec is `@zvec/zvec`), so re-check any package before naming it in a spec.
- Measured baseline, at ART level: a Tauri 2 + `ort` MSI with a 14 MB model is about 30 MB as an MSI and about 60 MB unpacked, with a peak working set of about 50 MB. Spike source: C:\MITRA\spikes\tauri-ort. The recipe and pitfalls are in references/stage-evidence-recipes.md § 2.

Before stage 1 and around the stages:
- Search the estate for an existing app that already covers the ask (`Dropbox\1. My Applicaitons\2. Final Installable Apps`, `0. Development Phase`, memory_search) and put "extend it" into the stage-2 scoring as a real option. any2md, for example, already converts documents, OCR and audio to Markdown. Rebuilding blind repeats solved work.
- Every MITRA app carries the canonical MITRA logo and a palette taken from it. Brand rule: `Dropbox\Systems\Anirudh MAC Mini\brand\BRAND.md`; logo `MITRA_logo_cropped.png`. Use the lockup (logo top-left, app name beside it) in the title bar, sidebar, Android top bar and app icon. Copy the logo into the app's assets; never hotlink. Wireframe palette used: navy #0B2A55 (primary), saffron #F26B1D (the single primary action), amber #F9A825 (warnings, decision nodes), blue #1E8FD8 (progress, links), red #E8432A (errors only), green #1F9D6B (passed checks).
- When Anirudh asks to see the architecture, UI, colours and logo before development, deliver it all in one pass and show it in the chat itself, numbered: what it does, the key design decision, the stack and its trade-off, a component diagram, a screens-and-buttons table, a palette table with logo placement, the size/RAM budget, an OUT list, and the build order. Attach the clickable wireframe plus render PNGs. If the wireframe jumped ahead of stages 3-4, say so in one line.
- Mid-design renames or added features (e.g. an editor, export): add R-IDs with acceptance checks to the brief, add the screen with its states and side-panel text to the wireframe, update the framing diagram, rename the project folder and the Mitra Artifacts copy, re-render and re-check the PNGs, then re-ask sign-off with the open decisions numbered and defaults in brackets. State in one line how an ambiguous phrase was read (e.g. "create an architecture diagram" = an in-app feature).
- Asked "is it built/installed?": the first sentence names the level reached: designed, spiked, built (ART), installed in a sandbox, or installed for real. Then list what exists and the remaining steps. A spike is never the app.
- A model generating structured output (diagram to Mermaid, tables, forms): the model fills a grammar-constrained JSON schema and code emits the target syntax, so the output always parses. Validate it with the real parser and check every generated label against OCR text, so invented nodes get flagged instead of shipped.

Code style: all code in stage 6 follows skill `ponytail-code-style` (load it): stop at the first rung of the ladder (skip it / stdlib / native platform / installed dep / one line / minimum code), no unrequested abstractions or scaffolding, fewest files, shortest diff, `ponytail:` comments naming a shortcut's ceiling and upgrade path, and one runnable check per non-trivial logic path. Never simplify away validation at trust boundaries, data-loss error handling, security, accessibility, or anything an R-ID requires. Playbook machinery (event bus, CQRS, feature flags, Crux core) enters only when an R-ID needs it.

Claim discipline for briefs and reference docs:
- Write "imports" or "kernel runs" until a real input has gone through a real model; "runs SF3D/InstantMesh" needs weights fetched and one inference done. A brief that overstates readiness gets trusted and skips the check.
- After an install or build session, re-edit the reference file you wrote earlier (UNVERIFIED banners, "no MSVC", "hardest install" notes): stale environment claims mislead the next session. Run any spike the file names before marking it VERIFIED.
- When a user hands over a folder of zips, list the whole folder first and account for every archive (packaged / skipped with reason); an unopened one silently drops out otherwise.
- Edit files containing Windows paths with the file tool or a raw/escaped string, never a python heredoc with plain backslash sequences: escapes like `\v` silently become control characters.
