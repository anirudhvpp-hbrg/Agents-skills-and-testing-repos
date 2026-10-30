# Stage evidence recipes (stages 2, 4 and 5)

Use these to produce attachable evidence fast. Each one yields a number or a PNG, not a claim.

## 1. Package/registry check (stage 2 and G4b)
Before a package name goes into a brief or spec, resolve it against its registry with curl + `python -c json`:
- pub.dev: `https://pub.dev/api/packages/<p>` (latest.version, published). Platform support comes from `https://pub.dev/api/packages/<p>/score`: the `platform:*` tags. A playbook's "cross-platform" claim is often wrong per OS.
- crates.io: `https://crates.io/api/v1/crates/<c>` (send a User-Agent). Check `updated_at`, because a stale crate (years old) usually has a live successor under another name.
- npm `https://registry.npmjs.org/<n>`, PyPI `https://pypi.org/pypi/<n>/json`, NuGet `https://api.nuget.org/v3-flatcontainer/<id>/index.json`.
- GitHub releases (`api.github.com/repos/<o>/<r>/releases`): grep the bodies for windows/android/msvc to date platform claims.
- Hugging Face `https://huggingface.co/api/models/<repo>?blobs=true`: real .onnx/.gguf file sizes and licence for the footprint table.
Record VERIFIED / WRONG / stale-use-X in the agent's playbook. "Exists" is a registry fact, not a runtime test.

## 2. Framework spike (stage 2, measured size and RAM)
Tauri 2 + `ort` recipe:
1. `npx -y create-tauri-app@latest <name> --template vanilla --manager npm --identifier <id> --yes`, then `npm install`.
2. Add `rust-toolchain.toml` pinning `stable-x86_64-pc-windows-msvc` when the machine default is GNU. `ort` prebuilt binaries are MSVC builds.
3. Bundle the model through `bundle.resources`. Add a `--selftest` arg in `setup()` that runs one inference, writes the result to a temp file and calls `exit(0/1)`. This is the seed of `doctor`.
4. Run `cargo check` first, in the foreground, to catch API errors in seconds. Run `npx tauri build --bundles msi` in the background: a release LTO build takes about 10-15 min.
5. Measure without installing. Copy the MSI to a plain local folder (`%LOCALAPPDATA%\Temp\<name>\`), then run `MSYS_NO_PATHCONV=1 msiexec /a <win-path-to-msi> /qn TARGETDIR=<win-path>\x`. Build both paths with `cygpath -w`. Two msiexec exit codes to know:
   - 84 ("package could not be opened"): the MSI path is not a plain local path, e.g. it goes through a junction. Copy the MSI first.
   - 86 ("error opening installation log file"): the `/L*v` target is not writable. Drop `/L*v` or point it into Temp.
   Then use `du` / `find -printf '%s'` for the installed size.
6. Run the extracted exe with `--selftest` via PowerShell `Start-Process -PassThru`, polling `PeakWorkingSet64` for peak RAM.
Label the result ART (unpacked MSI), not REAL (installed).
`ort` 2.x API: `let env = ort::init().build()?; Session::builder(&env)?`. Older examples call `Session::builder()` with no argument.

## 3. Wireframe build and render check (stage 5, G5)
- One self-contained `index.html`, with the logo embedded as base64 (PIL-resize to about 360 px first; the wireframe must open offline).
- Drive screen and state from the query string (`?screen=&state=&dev=&menu=&dark=1`), so every screen, state, device frame and open menu can be rendered headless.
- Render each combination with `senses render "<file-url>?<query>" --out png/<name>.png --kind png --width 1400 --height 980`, then look at each PNG (vision) for clipping.
- Dropdowns near the right edge get clipped by the window frame's `overflow:hidden`: right-align them (`left:auto;right:0`).
- Patch the HTML with a Python script written to a file (write_file), then run it. Inline heredocs that contain JS template literals (backticks, `${}`) break bash quoting.
- On a phone frame, a side-by-side editor/preview stacks badly. Spec Edit and Preview tabs for Android.
