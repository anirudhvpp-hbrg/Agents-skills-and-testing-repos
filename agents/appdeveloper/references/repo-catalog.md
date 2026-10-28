# Repo catalog: what to read, what to copy, what to install

All repos below were verified on GitHub on 2026-10-26: they exist, are not archived and were updated in October 2026, unless noted otherwise. Stars give a rough sense of maturity and are not a quality score. The 13 zips already in `Dropbox\Skills and Repo\Windows App Development Skills` are covered in `stack-and-packaging.md` § 4. This list is the **additions**.

How to use: **Install** = a dependency or tool in the build. **Reference** = read or copy patterns, never vendor the whole repo. Download a reference repo as a zip into the skills folder only when a stage actually needs it (ponytail: no hoarding).

## Windows: packaging and updates

| Repo | Stars | Role | Why it matters here |
|---|---|---|---|
| `wixtoolset/wix` | 1.2k | Install | **The MSI tool** missing from the folder. v7.0.0 (2026-04-06). ⚠ Binary releases are under the Open Source Maintenance Fee EULA (`docs.firegiant.com/wix/osmf/`). Check its terms before any commercial or client release |
| `velopack/velopack` | 2.4k | Install (alt.) | Successor to Squirrel: Setup.exe + delta auto-update, cross-platform, active (1.2.161, 2026-09-29). Use when "installs and updates itself" matters more than "is an MSI" |
| `microsoft/winappCli` | 1.3k | Install | `winapp` CLI: Windows SDK, MSIX packaging, app identity, manifests, certificates for any framework. Scriptable packaging for CI |
| `microsoft/msix-packaging` | 1.1k | Reference | MSIX SDK: pack/unpack/inspect MSIX in scripts and tests |
| `microsoft/winget-create` | 0.7k | Install | Generates the winget manifest so users can `winget install <App>` |
| `microsoft/winget-pkgs` | 11k | Reference | Manifest examples and the validation rules a submission must pass |

## Windows: UI and architecture references (real, shipped apps)

| Repo | Stars | Role | Read for |
|---|---|---|---|
| `microsoft/PowerToys` | 140k | Reference | Large modular WinUI/C++ app: settings architecture, per-module isolation, `installer/PowerToysSetupVNext` (production installer), CI pipelines, telemetry-free logging |
| `files-community/Files` | 46k | Reference | Full WinUI 3 + C# + MVVM app: navigation, large-folder virtualization, async file I/O, packaging |
| `microsoft/terminal` | 105k | Reference | Performance discipline (startup allocation work is a Microsoft case study), settings schema with migration, release channels |
| `microsoft/WinUI-Gallery` | 3.7k | Reference | Every WinUI control with code: the source of "which control implements this element" in stage 4 |
| `microsoft/WindowsAppSDK-Samples` | 1.0k | Reference | Feature samples: AppLifecycle (single instance), notifications, windowing, deployment, Windows ML |
| `microsoft/microsoft-ui-xaml` | 8.6k | Reference | WinUI source and the **issue tracker**: search here before working around a WinUI bug |
| `microsoft/WPF-Samples` | 5.7k | Reference | When the stage-2 decision is WPF |
| `microsoft/Windows-classic-samples` | 5.7k | Reference | Win32 APIs (shell, COM, services) that WinUI does not wrap |
| `CommunityToolkit/dotnet` | 3.8k | Install | `CommunityToolkit.Mvvm`: source-generated observable properties and commands. Removes most MVVM boilerplate |
| `CommunityToolkit/Windows` | 1.1k | Install (pick) | Extra WinUI controls/helpers (SettingsCard, etc.). Add a package only when a spec element needs it |

## Windows: quality, testing, performance

| Repo | Stars | Role | Use for |
|---|---|---|---|
| `FlaUI/FlaUI` | 3.2k | Install | **UI automation tests** for WinUI/WPF/Win32 via UI Automation. Replaces WinAppDriver |
| `microsoft/WinAppDriver` | 4.1k | ✗ Avoid | Last release v1.2.1 on **2020-11-05**: effectively unmaintained. Do not build new tests on it |
| `stryker-mutator/stryker-net` | 2.1k | Install | Mutation testing for the core library: the "a test must fail when code breaks" gate, automated |
| `dotnet/BenchmarkDotNet` | 11.5k | Install | Micro-benchmarks for hot paths, with regression checks in CI |
| `microsoft/vs-threading` | 1.0k | Install | `Microsoft.VisualStudio.Threading.Analyzers`: catches UI-thread deadlocks and `async void` at compile time |
| `microsoft/perfview` | 4.8k | Install (tool) | .NET CPU, allocation and GC analysis; single exe, flight-recorder mode for rare hangs |
| `microsoft/accessibility-insights-windows` | 0.6k | Install (tool) | FastPass accessibility check (< 5 min) per slice; automation-friendly |
| `microsoft/vstest` | 1.0k | Reference | Test runner behind `dotnet test`; read when CI test discovery misbehaves |
| `dotnet/dotnet-monitor` | 0.7k | ✗ Skip | Built for services/containers; desktop apps use PerfView + local logs |

## Android

| Repo | Stars | Role | Use for |
|---|---|---|---|
| `android/nowinandroid` | 22k | Reference | **The reference architecture**: Kotlin + Compose, offline-first, unidirectional data flow, modularization, Baseline Profiles, test strategy (fakes over mocks), CI |
| `android/architecture-samples` | 46k | Reference | Smaller version of the same patterns; easier to copy for a 3-5 screen app |
| `android/testing-samples` | 9.3k | Reference | Espresso, UI Automator, JUnit, Robolectric examples |
| `android/performance-samples` | 1.4k | Reference | Macrobenchmark (startup, frame timing), Baseline Profiles, JankStats |
| `square/leakcanary` | 30k | Install (debug) | Automatic memory-leak detection in debug builds |

## On-device models (< 1 B)

| Repo | Stars | Role | Use for |
|---|---|---|---|
| `ggml-org/llama.cpp` | 132k | Install | GGUF inference on Windows and Android: one model file for both |
| `microsoft/onnxruntime-genai` | 1.1k | Install | Generative ONNX models with DirectML/QNN on Windows, also Android |
| `microsoft/ai-dev-gallery` | 1.5k | Reference | **Closest template for stage 7 on Windows**: WinUI 3 app showing local models (ONNX, DirectML, NPU, Whisper) with model download, caching and hardware detection |
| `microsoft/foundry-local` | 2.6k | Reference / optional | Local model service with OpenAI-style API; only if a shared background runtime beats an in-process one (usually not, because it is an extra install) |
| `google-ai-edge/gallery` | 25k | Reference | **Closest template for stage 7 on Android**: on-device GenAI app with model download/management UX |
| `google-ai-edge/LiteRT-LM` | 6.7k | Install (Android alt.) | Google's on-device LLM runtime; consider when the target model ships in LiteRT format |

## Small-footprint additions (verified 2026-10-26, for the ≤ 500 MB / ≤ 1.5 GB contract)

See `footprint-budget.md` for the budget. Every footprint figure below must be measured in the stage-2 spike; none of them has been measured here.

### App frameworks (stage-2 candidates)

| Repo | Stars | Role | Why |
|---|---|---|---|
| `tauri-apps/tauri` | 112k | Install (candidate) | Rust + web UI on the OS WebView. Has a built-in WiX MSI bundler and an Android target. **Smallest one-codebase route to both a Windows MSI and an Android app** |
| `AvaloniaUI/Avalonia` | 32k | Install (candidate) | C#/XAML on Windows and Android, with its own Skia renderer |
| `unoplatform/uno` | 10k | Install (candidate) | WinUI-compatible XAML on Android/web. Use if a WinUI app later needs an Android port |
| `flutter/flutter` | 180k | Install (candidate) | UI-heavy apps on both platforms. An MSI needs a WiX wrapper |
| `wailsapp/wails` | 37k | Reference | Go + WebView. Desktop only, no Android |
| `neutralinojs/neutralinojs` | 8.7k | Reference | Very light web-UI desktop shell. Desktop only, with a thin native API |
| `slint-ui/slint` | 24k | Reference | Native declarative UI for Rust/C++ with a very small footprint. ⚠ Multi-licence: check the terms before a commercial release |

### On-device AI runtimes and helpers

| Repo | Stars | Role | Why |
|---|---|---|---|
| `microsoft/onnxruntime` | 22k | Install | Base runtime for embeddings, OCR and ASR. v1.31.0 win-x64 CPU zip is 83 MB, so ship only the DLLs you need. The CUDA builds are 300-400 MB, so **never ship them** |
| `ggml-org/whisper.cpp` | 55k | Install | Speech to text with no Python and no ONNX. Base q5_1 model is 60 MB |
| `k2-fsa/sherpa-onnx` | 16k | Install | Offline ASR, TTS, VAD and diarization over ONNX Runtime. Has C# and Android bindings |
| `RapidAI/RapidOCR` | 8.3k | Install | Small ONNX OCR (any2md already uses it) |
| `asg017/sqlite-vec` | 8.2k | Install | Vector search inside SQLite, so semantic search needs no separate vector DB |
| `microsoft/Olive` | 2.4k | Install (build-time) | Quantize/convert models to fit the budget (e.g. bge-small 133 MB → int8). Runs at build time only, never shipped |
| `huggingface/smollm` | 3.9k | Reference | SmolLM2 135M/360M family: model cards, fine-tuning recipes |
| `Tencent/ncnn` | 24k | Reference | Very small mobile inference (Vulkan). Android vision models when ONNX Runtime is too big |
| `google-ai-edge/mediapipe` | 37k | Reference | Android vision/audio tasks (face, hands, text classification) with tiny models |
| `pytorch/executorch` | 5.1k | Reference | PyTorch on device. Only if a model has no GGUF/ONNX export |
| `mlc-ai/mlc-llm` | 23k | Reference | Compiled LLM runtime (Vulkan/Android GPU). Heavier toolchain; use only if llama.cpp is too slow on the target |
| `OHF-Voice/piper1-gpl` | 6.0k | ⚠ Reference | Fast local TTS. **GPL**: shipping it inside a closed app has licence consequences. Prefer sherpa-onnx TTS |

### Diagnostics

| Repo | Stars | Role | Why |
|---|---|---|---|
| `dotnet/diagnostics` | 1.3k | Install (tool) | `dotnet-counters` / `dotnet-gcdump` to investigate a breach of the RAM budget |

## Considered and left out

- `dotnet/maui`: one C# codebase for Windows + Android, but its WinUI layer adds a second abstraction to debug. Re-evaluate only if stage 2 scores "one C# codebase" above native quality.
- `mozilla-mobile/fenix`: archived (moved to firefox-android).
