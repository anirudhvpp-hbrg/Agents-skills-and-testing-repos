# Testing and gates

A gate passes only on attached evidence: the command, its output and the date. Each result is labelled with the level it was tested at:
`SIM` simulated · `SRC` source-tree tests · `ART` installed artifact on a clean machine · `REAL` Anirudh's own machine/device.
Stage 6 is not done until every R-ID is at `ART` and the main flows are at `REAL`.

## Gate table

| Gate | Stage | Pass condition | Evidence |
|---|---|---|---|
| G1 | Brief | Every R-ID has an acceptance check; day-one questions answered or defaulted | `docs/01-brief.md` |
| G2 | Framing | One stack, one distribution path, scored alternatives, trade-off named | `docs/02-framing.md` |
| G3 | Features | R-ID ↔ IN/OUT is a bijection; every INTRINSIC decided | `docs/03-features.md` |
| G4b | Implementability | Every element names control/API, response-time class and covering test; spikes resolved | implementability table in `04-screens.md` |
| G4 | Screens ⛔ | Every screen has all states; trace matrix has no orphan row or column; nav map complete | `docs/04-screens.md` + sign-off |
| G5 | Wireframe ⛔ | Every spec screen and state is clickable; PNG per screen | `wireframe/index.html`, `wireframe/png/` + sign-off |
| G6a | Skeleton | v0.0.1 installs, shows version, updates to v0.0.2, uninstalls clean | install/update/uninstall logs |
| G6b | Slice | Core tests green, then UI flow test green, then a mutation check fails a test | test output |
| G6c | Package | MSI ICE-clean / APK signed; size recorded | build log |
| G6d | Clean install | Sandbox/VM or device: install → `doctor` PASS → each flow → update → uninstall | screenshots + logs |
| G-FP | Footprint (every CI build from skeleton on) | Installed ≤ 500 MB, peak RAM ≤ 1.5 GB (target 1.0), idle ≤ 250 MB, growth > 10% explained | CI log (`footprint-budget.md` § 6) |
| G7 | SLM | Model passes the eval set on target hardware within its latency/RAM budget; fallback works with the model removed | eval table + ledger row |

## Test layers (smallest set that covers the risk)

Test counts follow from risk, not habit (MITS principle). More tests go on flows that touch user data, money, security or the model; fewer go on static screens.

1. **Core unit tests**: logic in a library outside the UI project. Windows: MSTest/xUnit, with the WinUI Unit Test App template and `[UITestMethod]` only for XAML-bound code. Android: JUnit on the JVM.
2. **Hostile inputs**: wrong file signature, truncated file, 260+ char paths, reserved names (CON, NUL), unicode, no disk space, no network, permission denied, model file missing or corrupt.
3. **UI flow tests**: one per stage-4 flow. Windows: FlaUI over UI Automation (not WinAppDriver, last released 2020). Android: Compose UI test / Espresso.
4. **Mutation check**: for each slice, break one thing on purpose (skip validation, invert a condition) and confirm a test fails. Automate it with Stryker.NET on the core library in CI (threshold ≥ 70%); on Android do it by hand per slice. A suite that passed on its first run proves little.
5. **Install tests** (most missed in the past):
   - Windows Sandbox (`WindowsSandbox.exe`, Win11 Pro) or a clean VM. `msiexec /i app.msi /l*v i.log`, then launch, `doctor`, upgrade from the previous MSI, then `msiexec /x … /l*v u.log`, and confirm no leftovers apart from the user data you said you keep.
   - Android: a cold emulator plus one real device. `adb install`, first launch, deny each permission, rotate, background/kill/resume, upgrade over the previous APK, uninstall.
6. **Performance on realistic data**: startup time, peak RAM, and model latency measured with real-size inputs against the stage-2 budgets, with machine load noted (any2md: short clips hid 1.4 GB growth). BenchmarkDotNet for hot paths in CI; WPR/WPA (XAML Frame Analysis) for slow frames; a 30-minute scripted soak where memory must plateau; a 100× data test.
7. **Static analysis**: nullable on, warnings as errors, vs-threading analyzers, `dotnet list package --vulnerable` / Gradle lint.
8. **Accessibility pass**: Accessibility Insights FastPass + keyboard-only walk-through + Narrator on main flows (Windows), TalkBack walk-through (Android), 200% text scale, high contrast.

## `doctor` self-test (intrinsic in every app)

The app checks itself and prints PASS/FAIL per item: version, data dir writable, each model loads and answers a fixed probe, each converter/feature runs on a generated fixture, network state (if used). Run it after every install and every update. Its output is the first thing to ask for when the user reports a fault.

## Report shape after each gate

```
G6b slice "Import" - PASS (ART, Windows Sandbox, 2026-10-26)
Tested: 14 core, 3 UI flow, 1 mutation caught. Not run: Android (slice is Windows-only).
Next: slice "Summarise" - appdeveloper, today.
```
