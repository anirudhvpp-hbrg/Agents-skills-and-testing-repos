# Engineering practices: reliable, stable, scalable, fast

Each practice is written as **rule → how to do it → the check that proves it**. A practice with no check is a wish, so every one of these maps to a gate in `testing-and-gates.md`.
Sources: windows-dev-docs (`hub/apps/develop/performance/*`, `develop/files/best-practices-writing-files.md`, `develop/testing/`, `design/accessibility/accessibility-testing.md`, `package-and-deploy/ci-for-winui3.md`), the repo catalog (`repo-catalog.md`), and the any2md / OMP Android lessons.

## 0. Design must be implementable (closes the spec → build gap)

The previous builds lost most of their rounds here: a screen was drawn that could not be built as drawn, or was built differently from the drawing. Three rules prevent it:

1. **Every element in the screen spec names its implementation**: the control (e.g. `ItemsRepeater` with virtualization, `NavigationView`, Compose `LazyColumn`), the API or library, and the data source. If it can't be named, it is a spike, not a feature (see 2).
2. **Every interaction gets a response-time class** (from Microsoft's responsiveness guide):
   Fast 100-200 ms (menus) · Interactive 300-500 ms · Pause 0.5-1 s (page navigation) · Wait 1-3 s (app launch) · Long wait 2-5 s (show loading UI + Cancel) · Long-running 10 s+ (background with progress, user can leave).
   The class decides the UI: spinner, skeleton, progress bar or background job. The wireframe shows that UI, and the build is measured against the class.
3. **Unknowns become spikes before sign-off 1.** Any element marked "unsure" (a new API, an SLM task, a hardware feature) gets a throwaway proof (skill `spike`) of at most half a day, run *before* the spec is approved. The spec then records the result: feasible as drawn / feasible with change / cut.

Check: G4b, the implementability table in `templates/02-screen-spec.md`, has no blank cell.

## 1. Reliability (it does the right thing, every time)

| Rule | How | Check |
|---|---|---|
| Never lose user data | Atomic save: write temp → flush → `File.Replace`/`os.replace`; keep the previous file as `.bak`. Autosave for anything typed for more than ~30 s | Kill the process mid-save in a test; file is old or new, never half |
| Expect file errors | Retry on `ERROR_SHARING_VIOLATION`/`ACCESS_DENIED`, report `DISK_FULL` clearly, serialise writes to one file (docs: best-practices-writing-files) | Hostile-input test: locked file, full disk (small VHD), read-only folder |
| Validate at every boundary | File signatures (magic bytes), size limits, path sanitising (reserved names, `..`, 260+ chars), schema-check settings on load and fall back to defaults if corrupt | Corrupt settings file → app starts with defaults and tells the user |
| Idempotent and resumable work | Batches skip completed items, can be cancelled at any time, and resume after a crash | Cancel at 50% → rerun → only the remaining items are processed |
| Degrade, don't die | Each optional subsystem (model, network, OS feature) has an "unavailable" state and the rest of the app keeps working | Run with the model folder deleted, offline, and with the permission denied |
| One owner per resource | One writer for the database/settings; SQLite in WAL mode with `busy_timeout` if used | Two instances started at once: second one focuses the first (single-instance via AppLifecycle) |

## 2. Stability (no crashes, no hangs, no leaks)

- **Never block the UI thread.** All I/O, model inference and network calls are `async` and run off-thread, with `CancellationToken` everywhere. Add the `Microsoft.VisualStudio.Threading.Analyzers` NuGet (vs-threading) and treat its warnings as errors. It catches `async void`, `.Result`/`.Wait()` deadlocks and missing `ConfigureAwait`.
- **Global crash net**: `Application.UnhandledException`, `AppDomain.UnhandledException` and `TaskScheduler.UnobservedTaskException` log a crash record (time, version, stack, last 200 log lines) to `%LOCALAPPDATA%\<App>\crashes\`. Next launch offers "Send report / Open folder". Android: `Thread.setDefaultUncaughtExceptionHandler` does the same.
- **Structured logs, local and rotated**: `Microsoft.Extensions.Logging` to a rolling file (size-capped, e.g. 5 × 5 MB). Log every user action as an event name with timings and no personal content. `doctor` and the crash dialog both point at the log.
- **Leaks**: unsubscribe events and dispose timers and native handles (models!) on page unload. Run a long-running memory test: a scripted loop through the main flow for 30 minutes, where working set must plateau. Docs method: `wpr -start VirtualAllocation -filemode`, then `wpa`. Android: LeakCanary in debug builds.
- **Nullable reference types on, warnings as errors** (`<Nullable>enable</Nullable>`, `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>`). Kotlin: no `!!` in production code.
- **Pin dependencies** (central package management `Directory.Packages.props` / Gradle version catalog), with every pin's reason written next to it.

## 3. Performance (fast on the slowest machine in scope)

Budgets are set in stage 2 and measured on the target hardware (not the dev box), on a quiet machine with the load noted:

| Metric | Default budget | Tool |
|---|---|---|
| Cold start to first usable frame | ≤ 2 s (Wait class) | Startup stopwatch in `doctor`; WPR + WPA "XAML Frame Analysis" plugin |
| UI frame on main flows | no frame > 100 ms | WPA XAML frames / Android Macrobenchmark `FrameTimingMetric` |
| Idle memory | ≤ 150 MB target, 250 MB ceiling | Task Manager working set, VS memory profiler, PerfView |
| **Peak memory (model loaded, heaviest flow)** | **≤ 1.0 GB target, 1.5 GB hard ceiling** | `Process.PeakWorkingSet64` in a FlaUI-scripted run; Android `dumpsys meminfo` PSS |
| **Installed size (app + runtimes + models)** | **300 MB target, 500 MB hard ceiling**; code ≤ 80 MB, models ≤ 300 MB | build log; see `footprint-budget.md` |
| Hot paths (parsing, search, model pre/post-processing) | regression ≤ 10% between versions | BenchmarkDotNet in CI |

Practices (from the WinUI performance docs):
- **Startup does the minimum**: show the first frame, then load the rest. Defer non-visible UI (`x:Load`), delay-load assemblies and DLLs not needed for frame 1, never parse big config or load a model at startup (load the model lazily, after the first frame, with a "warming up" state).
- **Virtualize every list** (`ListView`/`ItemsRepeater`, Compose `LazyColumn`). Keep item templates shallow, because their element count multiplies.
- **Cache pages deliberately** (`NavigationCacheMode`) and cap the back stack.
- **ReadyToRun / trimming** for .NET publish where startup matters. **Baseline Profiles** for Android (nowinandroid shows the setup).
- **Measure before optimising**: profiler first (VS Profiler for one process, WPT for system-wide, PerfView for .NET GC/allocations). Record before/after numbers in the build log.

## 4. Scalability (more data, more users, more features, without a rewrite)

For a desktop or phone app, scalability means data volume, feature count and team or agent count. It does not mean servers.

- **Data volume**: design for 100× the sample data. Page or stream anything that can grow (lists, files, logs), and index what you search (SQLite FTS5). Add a test with a generated large dataset (e.g. 100k rows / 5 GB folder) and assert the response-time class still holds.
- **Feature count**: architecture is UI → ViewModel (CommunityToolkit.Mvvm source generators, no hand-written INotifyPropertyChanged) → services in a **core library** with no UI references. One project per real boundary. Do not split speculatively; nowinandroid's modules are the upper bound, not the start.
- **Contracts at boundaries**: model runtime, storage and OS integration each sit behind the smallest interface the tests need (only where a test or second implementation actually needs it, never "for later").
- **Settings and data versioning**: every persisted file has a `schemaVersion` and a migration step, tested by loading a v1 file in v2.

## 5. Security and privacy (never simplified away)

- Least privilege: per-user install, no admin, no unnecessary capabilities or permissions (Android: request at use, design the denied state).
- Secrets via DPAPI / Credential Locker (Windows) or Android Keystore, never in plain files or logs.
- Any local server binds `127.0.0.1` only and refuses non-local clients (any2md lesson 2.5).
- Updates: downloaded packages are verified (signature or SHA-256) before running; never install by piping a remote script.
- Sign every binary; tell the user about SmartScreen in advance for new certificates.
- Dependency audit in CI (`dotnet list package --vulnerable`, Gradle dependency-check).

## 6. Lifecycle: the loop that removes rounds

```
spec ⇄ spike (unknowns)  →  wireframe  →  skeleton (install/update/doctor/uninstall)
   →  slice: test-first core → UI → flow test → mutation check → perf check → version bump
   →  CI: build + all tests + analyzers + package + install test in Windows Sandbox/emulator
   →  clean-machine run (ART)  →  real device (REAL)  →  release notes from CHANGELOG
```

- **CI from day one** (GitHub Actions `windows-latest`, as in `ci-for-winui3.md`): restore → build (warnings as errors) → unit tests → Stryker.NET on the core library (score threshold, e.g. ≥ 70%) → package MSI/MSIX → silent install, `doctor` → uninstall. Android: `./gradlew lint test` + an emulator job for `connectedAndroidTest`.
- **One command per stage**, written in the project README (`build.ps1 test`, `build.ps1 package`, `build.ps1 sandbox`), so neither Anirudh nor an agent has to remember the steps.
- **Definition of Done per slice**: acceptance checks green on the artifact, no new analyzer warnings, perf budgets held, accessibility FastPass clean (Accessibility Insights for Windows), CHANGELOG and version updated, docs re-grepped for stale facts.
- **Bug fixes start with a failing test** that reproduces the bug (skill `systematic-debugging`). The fix ships through the update path the same day.
