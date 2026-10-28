# Rust layer in the harness

## Toolchain (Windows, no Visual Studio)

1. `rustup-init.exe -y --default-host x86_64-pc-windows-gnu --profile minimal --component clippy,rustfmt --no-modify-path`, then add `%USERPROFILE%\.cargo\bin` to the user PATH with `[Environment]::SetEnvironmentVariable('Path', ..., 'User')` (not `setx`, which truncates at 1024 chars).
2. Crates with C inside (rusqlite `bundled`, wasmtime) need a real C compiler; the GNU toolchain's `self-contained/x86_64-w64-mingw32-gcc.exe` is a linker driver only. Use a WinLibs GCC **msvcrt** build (matches Rust's windows-gnu target), unzipped to a path WITHOUT spaces (e.g. `%USERPROFILE%\.toolchains\mingw64`): `ld` splits paths at spaces and fails with `cannot find C:/Users/.../Mitra` — and `C:\MITRA` resolves to `Documents\Mitra Hermes`, so anything under it breaks.
3. Prepend `/c/Users/<u>/.toolchains/mingw64/bin:$HOME/.cargo/bin` to PATH for every cargo/maturin call.
4. Smoke test: `cargo new x && cargo run` must print Hello. If App Control refuses `rustc` (os error 4551), sign the toolchain exes/dlls with `sign_binary.ps1`, then re-run the smoke test.

## Building

- Binaries: `cargo build --release -p <crate>` from `rust/`. A wasmtime crate takes ~8 min cold; run it with `background=true` and output to a file (foreground calls stop near 180 s).
- Python extension: PyO3 with features `extension-module, abi3-py313, generate-import-lib` (abi3 = one wheel for 3.13 and 3.14; `generate-import-lib` lets the GNU target link without Python import libs). Build: `maturin build --release -m mitra_rs/Cargo.toml -i <a python 3.13+>`.
- PyO3 0.26+ renamed `allow_threads` to `py.detach(...)`. Pin crate versions from crates.io `max_stable_version`, never `"*"`.
- Release GIL around the whole Rust body; take `&[u8]` for float32 blobs; validate table/identifier names before formatting them into SQL.

## Installing

- Exes go in `%USERPROFILE%\Documents\MitraData\MitraHermesAgent\bin` (already on the Windows PATH; `~/bin` is only on the bash PATH).
- Wheel into every runtime that imports the plugin: `uv pip install --python <native C:/ path to python.exe> --reinstall <wheel>` (the managed gateway env has no pip). The running gateway only sees it after a restart; restarting from inside a session kills that session, so tell the owner to run `mitra gateway restart` from a separate terminal.
- Python must degrade without the extension: `try: import mitra_rs except ImportError: return []`, and keep the old path as the fallback.

## Proving it

- Leave one runnable check next to the extension that compares it with a plain-Python/numpy reference on live data (`rust/check_recall.py`), plus a second call to prove caches return the same answer.
- Test native exes with NATIVE paths (`C:/...`): an MSYS `/tmp/x` passed to a native program becomes `C:\tmp\x`, silently writing outside scratch.
- Sandbox (wasmtime) checks worth keeping: stdio output + guest exit code, wall-clock timeout (exit 124), fuel exhaustion and memory cap (exit 125), file open denied with no preopen (WASI errno 8).

## Commit

The fork often carries someone else's uncommitted edits in the same files. Stage only your hunks (`printf 'n\ny\n' | git add -p <file>` in hunk order), confirm with `git diff --cached`, and leave theirs unstaged. Document the layer in the single Technical Plugin Notes spec for the repo, not a README.
