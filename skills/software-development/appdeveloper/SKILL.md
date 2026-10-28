---
name: appdeveloper
description: Use when building a Windows MSI or Android app.
---
# appdeveloper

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

Claim discipline for briefs and reference docs:
- Write "imports" or "kernel runs" until a real input has gone through a real model; "runs SF3D/InstantMesh" needs weights fetched and one inference done. A brief that overstates readiness gets trusted and skips the check.
- After an install or build session, re-edit the reference file you wrote earlier (UNVERIFIED banners, "no MSVC", "hardest install" notes): stale environment claims mislead the next session. Run any spike the file names before marking it VERIFIED.
- When a user hands over a folder of zips, list the whole folder first and account for every archive (packaged / skipped with reason); an unopened one silently drops out otherwise.
- Edit files containing Windows paths with the file tool or a raw/escaped string, never a python heredoc with plain backslash sequences: escapes like `\v` silently become control characters.
