# Elevation & Synchronization Governance Protocol

This reference outlines the required invariants and verification checklist when adding, modifying, or auditing capabilities in the MITRA estate.

## 1. The Six-Point Synchronization Checklist

When any foundational capability, tool, or runtime component is added or elevated, all six points below must be verified to prevent estate drift across devices:

1. **Engine Implementation (`C:\MITRA\tools\<tool_dir>\`)**
   - Implemented in standard Python (stdlib-first, zero unvetted dependencies to prevent Smart App Control blocks).
   - Must include a deterministic `selftest` function exercising 100% of capabilities.

2. **System PATH Shims (`~/bin/` & `C:\Users\aniru\bin\`)**
   - Provide both Unix bash (`#!/usr/bin/env bash` with `chmod +x`) and Windows batch (`.cmd`) shims.
   - Target interpreter must be pinned explicitly (e.g. `py -3.14`).

3. **Skill Runtime (`HERMES_HOME\skills` & `Dropbox\...\Skills`)**
   - Because `HERMES_HOME\skills` is a symlink to Dropbox authoritative storage, creating or patching a skill updates all enrolled machines simultaneously.
   - Skill description MUST contain a self-contained trigger in the first 57 characters: `Use when <trigger>.`

4. **Authoritative Capability Registries**
   - Register the capability ID in `Dropbox\MITRA Memory\system\capabilities\registry.json`.
   - Update `Dropbox\0. AP Persistent AI Brain\Skills\mitra\INDEX.md`.

5. **Ops Notes & Artifact Delivery**
   - Detailed operational documentation must land in `Documents\Mitra Hermes\Ops Notes\Skills\<name>\`.
   - Work product / evaluation artifacts must land in `Downloads\Mitra Artifacts\<date>-<name>.md`.
   - Deliverable must be verified with `elevation verify <path>`.

6. **Governed Self-Improvement Ledger**
   - Log task outcome via `python C:\MITRA\tools\evolve\evolve.py outcome --subject <sub> --task <task> --result <result> --label-source owner_explicit`.
   - Confirm hash-chain integrity via `python C:\MITRA\tools\evolve\evolve.py verify`.

---

## 2. Memory Bloat Remediation (CAP-02 Protocol)

When `elevation governor` reports `status: CRITICAL` (>95% of the 24,000-character cap):
- Run `elevation governor` to list procedural violations.
- For each entry with procedural keyword density (e.g. `[fact #runtime]`, `[fact #tools.highway]`):
  1. Verify the workflow already exists inside its dedicated skill (e.g. `mitra-harness-deployment`, `file-highway`).
  2. Compress the always-on memory entry to declarative facts only (stating what and why, removing terminal commands and multi-step procedures).
  3. Re-run `elevation governor` to confirm character usage has dropped below 80%.

---

## 3. GitHub Synchronization & Pre-Commit Lint Gate

When updating estate capabilities to GitHub:
- **Authoritative Product Repo:** `C:\Users\aniru\Documents\MitraHermes\hermes-fork` tracking `anirudhvpp-hbrg/mitra-hermes-agent.git` (branch `main`).
- **File Mirroring:**
  - Copy new engine tools: `cp -r C:/MITRA/tools/<name> hermes-fork/tools/`
  - Copy new skills: `cp -r "Dropbox/.../Skills/mitra/<name>" hermes-fork/skills/mitra/`
  - Purge bytecode before staging: `rm -rf hermes-fork/tools/<name>/__pycache__`
- **Lefthook Pre-Commit Gate:**
  The repo enforces strict Ruff rules. If `git commit` fails, do not bypass with `--no-verify`. Run:
  ```bash
  cd "C:/Users/aniru/Documents/MitraHermes/hermes-fork"
  ruff check --fix .
  ```
  Ensure common compliance patterns:
  - Use `dict` and `list` (builtin) instead of `typing.Dict` and `typing.List`.
  - Use `re.IGNORECASE` instead of `re.I`.
  - Add explicit `check=False` to `subprocess.run` calls.
  - Use `from datetime import UTC` and `datetime.now(UTC)` instead of `timezone.utc`.
