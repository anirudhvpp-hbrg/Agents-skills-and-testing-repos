---
name: reverse-engineering-analyze
description: "Use when a binary, APK, firmware or model file must be reverse-engineered. Produces a dossier a stranger can rebuild from, not a scanner report."
version: 2.0.0
author: Mitra Hermes
license: MIT
metadata:
  mitra:
    source: capability-registry
    kind: capability
    risk: R2
    capability: reverse_engineering.analyze
---

# reverse_engineering.analyze

REA v7.1.0 (github.com/mytechnotalent/rea, pure Rust) is installed at `C:/MITRA/tools/rea/rea.exe`
and registered as MCP server `rea` (38 tools, `rea serve`) in config.yaml. REA is the extractor. The deliverable is a dossier.

## The deliverable is a dossier, never the REA report

REA's own report is a header dump: hashes, sections, mitigations, and a decompilation of runtime internals. It does not say how the program works, how to rebuild it, or how to make it better. Anirudh rejected it as too shallow on 2026-10-27.

Every analysis ends in a dossier written to `references/dossier-contract.md`'s nine sections: what it is, how it is built, how it behaves, the parts that matter, what is weak, the exact rebuild commands plus the check that proves it works, one elevation with its proof, what was not established, and provenance. The test: a stranger who has never seen the original can rebuild a working equivalent from the dossier alone.

Rules that keep a dossier honest:

- REA's capability and rule hits are hypotheses. Check each against the runtime before it survives. `SetThreadContext` in a Go binary is the Go runtime, not process injection; `gets` in a Go binary is a string, not CWE-242.
- Where the binary embeds its own module path and version, the rebuild uses that source at that tag. Decompiling a program whose source is named inside it is wasted work, and the dossier says so.
- An elevation is one named change with a proof the original cannot pass. A wishlist is not an elevation.
- Label every claim Observed, Derived or Inferred. An unlabelled claim reads as invented.

Worked example: `Downloads/Mitra Artifacts/REA/2026-10-27-github-mcp-server/DOSSIER.md`, written against the official GitHub MCP server v2.0.2 binary. The full standard is the forensic note `Final Notes/2026-10-27-FORENSIC-github-mcp-server-rebuild.md`: it actually rebuilt the binary, proved fidelity by behaviour (same 46 tool names over a live MCP session), and shipped a tested patch with a kit (patch, test, exe, probe scripts) under that REA folder's `kit/`. A dossier with an unrun rebuild or an unbuilt elevation is a draft.

Pitfalls met on Go rebuilds (Windows):
- Clone with `git -c core.autocrlf=false`, or Go snapshot tests fail on stray `\r` and look like your change broke them.
- Go rejects MSYS paths: set GOPATH/GOCACHE/GOMODCACHE via `cygpath -m`. Portable Go zip from go.dev/dl needs no admin.
- Prove fidelity by behaviour, not bytes; a different Go version and `-s -w` change the bytes.
- Probe the elevated build against the original live; the first elevation here hid 7 working tools and only the live diff caught it.
- Never widen a rule to an unverified case (here `ghu_` tokens); a missing scope header parses as empty and hides everything.

## Use

- In-session: call the `mcp__rea__*` tools (inspect_*, decompile, strings, compare_binaries, get_sbom, get_evidence_bundle, inspect_model_artifact for GGUF/safetensors).
- CLI: `rea info|strings|decompile|sbom|evidence|model|diff <file>`; `rea <file>` writes `re-<name>.md/.pdf/.json` BESIDE the target, so copy the target into scratch first, never run it inside Dropbox or a client folder.

- Explorer: right-click any file, then "Analyze with REA" (on Windows 11 it is under "Show more options"). This runs `C:/MITRA/tools/rea/rea-explorer.vbs` (key `HKCU\Software\Classes\*\shell\REA`), which copies the file to `Downloads/Mitra Artifacts/REA/<date-time>-<name>/`, runs REA there hidden and offline, then opens `re-<name>.md`. A large Go binary (30 MB) takes more than 6 minutes.

## Offline guard (do not remove)

REA's AI mode posts target data to openrouter.ai when `REA_API_KEY`/`OPENROUTER_API_KEY` is set, and it also reads the nearest `.env` from its cwd. The MCP entry pins `REA_API_BASE=http://127.0.0.1:9/offline` and `OPENROUTER_API_KEY=''` so nothing leaves the box. On the CLI, export the same two vars.

## Rebuild (Windows, GNU Rust host, no MSVC)

1. Portable WinLibs MinGW (msvcrt build) lives at `C:/Users/aniru/AppData/Local/mingw64`. It must sit on a path WITHOUT spaces: under `C:/MITRA` (a junction to a folder with a space) gcc's ld splits the path and fails on `default-manifest.o`.
2. In bash, prepend it as `/c/Users/aniru/AppData/Local/mingw64/bin` (MSYS form; `C:/...` breaks PATH on the colon). Rust's bundled self-contained dlltool fails with `CreateProcess` because it has no `as`.
3. `cargo build --release -p rea` takes ~20 min; run with terminal background=true.
