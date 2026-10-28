# Footprint budget: 300-500 MB installed, ≤ 1.5 GB RAM at peak

These budgets are **hard requirements** for every app this agent builds, unless Anirudh overrides them in the brief. They are set at stage 2, designed against at stages 3-4, and enforced by CI at stage 6. An app that breaks a budget is not done, however good it looks.

| Budget | Target | Hard ceiling | Measured as |
|---|---|---|---|
| Installed size (app + runtimes + models) | 300 MB | **500 MB** | size of the install folder + model data dir after first run |
| Download (MSI/APK/AAB) | ≤ 250 MB | 500 MB | file size |
| Peak RAM (heaviest real flow, model loaded) | 1.0 GB | **1.5 GB** | peak private working set (Windows) / peak PSS (Android) over a scripted run |
| Idle RAM (window open, no model) | ≤ 150 MB | 250 MB | working set after 60 s idle |

## 1. Allocation (what each part may spend)

| Part | Disk | Peak RAM | Notes |
|---|---|---|---|
| App code + UI framework | ≤ 80 MB | ≤ 250 MB | Measure the stage-2 spike's hello-world: framework choice decides most of this |
| Inference runtime(s) | ≤ 40 MB | (counted with model) | llama.cpp Windows CPU build zip was 18.6 MB (b11146, observed in the MPDF packaging). ONNX Runtime 1.31.0 win-x64 zip is 83 MB, but ship only the DLLs you need and measure them. Pick **one** runtime if you can |
| Models | ≤ 300 MB total | one heavy model resident: ≤ 700 MB | Real sizes in § 2 |
| Working data (documents, images, buffers) | - | ≤ 250 MB | Stream, never load whole files |
| Headroom | ≥ 50 MB | ≥ 300 MB | Never plan to the ceiling |

## 2. Model sizes, measured (Hugging Face file listings, 2026-10-26)

At this scale the vocabulary and embedding tables make up a big share of the file, so **don't estimate from parameter count: look up the actual file**.

| Model | Params | File (quant) | Fits the 300 MB model budget? |
|---|---|---|---|
| SmolLM2-135M-Instruct | 135 M | 105 MB (Q4_K_M) · 145 MB (Q8_0) | ✓ with room for ASR + embeddings |
| LFM2-350M | 350 M | 229 MB (Q4_K_M) · 219 MB (Q4_0) | ✓ as the only generative model |
| Gemma 3 270M-it | 270 M | 253 MB (Q4_K_M) · 242 MB (Q4_0) | ✓ as the only generative model (big 262k vocab) |
| SmolLM2-360M-Instruct | 360 M | 271 MB (Q4_K_M) | ✓ alone, tight |
| Qwen3-0.6B | 0.6 B | 397 MB (Q4_K_M) | ✗ over the model budget; only if it is the *only* model and the code is ≤ 60 MB |
| Qwen2.5-0.5B-Instruct | 0.5 B | 491 MB (Q4_K_M) | ✗ |
| LFM2-700M | 0.7 B | 469 MB (Q4_K_M) | ✗ |
| EmbeddingGemma-300M | 300 M | 334 MB (Q8_0) | ✗ use MiniLM instead |
| all-MiniLM-L6-v2 (embeddings, ONNX) | 22 M | 23 MB (int8) · 90 MB (fp32) | ✓ use int8 |
| bge-small-en-v1.5 (ONNX) | 33 M | 133 MB (fp32) | quantize first (Olive) |
| Whisper base (whisper.cpp) | 74 M | 60 MB (q5_1) · 148 MB (f16) | ✓ use q5_1 |
| Whisper tiny | 39 M | 78 MB | ✓ |

**Default model kit for a 300 MB app**: one generative model of ≤ 230 MB (LFM2-350M or SmolLM2-135M), plus MiniLM int8 (23 MB) if search is needed, plus Whisper base q5_1 (60 MB) if speech is needed. Pick only what the R-IDs need, and confirm each with the eval set (`on-device-slm.md` § 5).

## 3. RAM rules (how peak stays under 1.5 GB)

1. **One heavy model resident at a time.** Load it lazily on first use, unload it after an idle period (default 60 s) and on Android `onTrimMemory`. Never load at startup.
2. **Cap the context.** Set `n_ctx` to what the task needs (2k-4k for short tasks). The KV cache grows with context, so quantize it (q8) where the runtime supports that. Record the cap in the spec.
3. **Admission check from measured numbers**: before loading, compare free memory with the model's *measured* peak from its ledger row, plus a margin. Don't use a guessed multiplier: an earlier local build blocked a model needing 286 MB because its gate demanded 2.04 GB. If memory is short, show the "model not ready - free memory" state from the spec; never crash.
4. **Stream data**: process files in chunks (any2md lesson: audio in ~5 min chunks kept memory flat at ~1 GB instead of growing ~100 MB per minute). Use virtualized lists, decode thumbnails at display size, and cap every in-memory cache by size.
5. **.NET runtime settings**: workstation GC (default), `System.GC.ConserveMemory` (try 5-7 and measure), and `System.GC.HeapHardLimit` as a safety net set under the RAM budget minus the native model memory. Dispose native handles (model sessions) explicitly.
6. **Memory-map model files** (llama.cpp does by default). Report both private bytes and working set, because mapped pages are reclaimable but still show in Task Manager.

## 4. Size rules (how install stays under 500 MB)

- **Models go in their own MSI feature / Play Asset Pack / verified first-run download**, so a code update is a few MB (any2md lesson: a fix re-shipped 155 MB of models).
- **One architecture per package** (separate x64 and arm64 MSIs; Android ABI splits). Never ship a fat multi-arch bundle.
- **.NET**: framework-dependent + Windows App SDK runtime if the target machines have it, or self-contained + `PublishTrimmed` (measure: WinUI trimming support has gaps). ReadyToRun trades size for startup, so measure both and record the choice. Strip PDBs from the package; keep only the satellite languages you ship.
- **Android**: R8 + resource shrinking on, ABI splits, WebP/vector assets, no unused native libs.
- **Never bundle a second UI runtime** (no Electron/Chromium inside a native app; a WebView2 app uses the OS's shared WebView2).
- WiX: `MediaTemplate` with high compression, one cabinet embedded in the MSI.

## 5. Framework footprint (decided by a stage-2 spike, not by reputation)

At stage 2, build the hello-world of the top two candidates (≤ 1 hour each): one window, one list of 10k items, one model call. Measure installer size, installed size, idle RAM and peak RAM, and record the numbers in `02-framing.md`.

| Framework | Windows MSI | Android | Footprint profile | Default use |
|---|---|---|---|---|
| WinUI 3 / WPF (.NET) | ✓ (WiX) | ✗ | Native; size mostly .NET + Windows App SDK runtime | Windows-only apps |
| Kotlin + Compose | ✗ | ✓ | Smallest Android footprint | Android-only apps |
| **Tauri 2** (Rust + web UI) | ✓ (built-in WiX MSI bundler) | ✓ | Tiny binaries; uses OS WebView2 / Android WebView; RAM = WebView processes | **One codebase, Windows MSI + Android, small size** |
| Avalonia (.NET) | ✓ (WiX) | ✓ | Own renderer (Skia); one C# codebase | C# team wanting both platforms |
| Flutter | MSIX/EXE (MSI via WiX wrapper) | ✓ | Engine adds a fixed few tens of MB | UI-heavy both-platform apps |
| React Native (+ RN-Windows) | MSIX default | ✓ | JS engine + bridge | Only if a RN codebase already exists |
| Electron | ✗ by default | ✗ | Bundles Chromium: fails the RAM target in practice | **Avoid** |

## 6. Gate G-FP (runs in CI on every build after the skeleton)

```
installer size        ≤ 500 MB              (fail build)
installed size        ≤ 500 MB              (fail build)
peak RAM, scripted    ≤ 1.5 GB              (fail build); ≤ 1.0 GB target (warn)
idle RAM after 60 s   ≤ 250 MB              (fail build)
growth vs last release > 10% size or RAM    (warn; explain in CHANGELOG)
```

Windows measurement: launch → FlaUI drives the heaviest flow (model loaded, largest sample input) → read `Process.PeakWorkingSet64` and `PrivateMemorySize64` → compare. `dotnet-counters` (dotnet/diagnostics) is for investigating, not gating.
Android: Macrobenchmark + `adb shell dumpsys meminfo <pkg>` (TOTAL PSS) at the same point in the flow, on the lowest-RAM device in scope.
