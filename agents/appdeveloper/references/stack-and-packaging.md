# Stack and packaging

## 1. Stack decision (score at stage 2, do not assume)

Score each option 1-5 per row for the specific brief. These defaults are a starting point, not a verdict.

| Criterion | .NET + WinUI 3 (Win) | .NET + WPF (Win) | Kotlin + Compose (Android) | React Native + RN-Windows (both) | Local web app + Python (both via browser) |
|---|---|---|---|---|---|
| Native look and feel | 5 | 4 | 5 | 3 | 2 |
| On-device SLM support | 5 (Windows ML / ONNX Runtime NuGet) | 4 (ONNX Runtime NuGet) | 5 (ONNX Runtime / llama.cpp via JNI / LiteRT) | 3 (native module per platform) | 4 (Python runtimes) |
| Windows + Android from one codebase | 1 | 1 | 1 | 4 | 3 |
| MSI install | 4 (unpackaged + WiX) | 5 (WiX) | n/a | 2 (MSIX is the default path) | 3 (WiX around a frozen app) |
| Testability (unit + UI) | 4 (WinUI unit test template, FlaUI/UIA) | 4 | 5 (JUnit, Compose UI test, Espresso) | 3 | 4 |
| Size / startup | 4 | 4 | 5 | 3 | 2 |

Add a **Footprint** row for every brief: the stage-2 spike's measured installer size and peak RAM against ≤ 500 MB / ≤ 1.5 GB. An option that fails it is out, whatever its other scores. Tauri 2, Avalonia and Flutter are also candidates; see `footprint-budget.md` § 5.

Default rule, which can be overridden in stage 2 with a reason:
- **Windows only → C# .NET (LTS) + WinUI 3.** Use WPF when the target includes older Windows 10 builds or the app is forms-heavy.
- **Android only → Kotlin + Jetpack Compose.**
- **Both platforms, one codebase, MSI required, smallest footprint → Tauri 2** (built-in MSI bundler, Android target, OS WebView). Check the WebView RAM in the spike.
- **Both, UI-light, logic-heavy → two thin native UIs over one shared spec and the same model files.** ONNX and GGUF files run on both, so the intelligence is shared even when the UI is not.
- **Both, UI-heavy, small team → React Native + react-native-windows.** Accept MSIX on Windows (an MSI needs extra work).

## 2. Windows installer: MSI vs MSIX vs Setup.exe

| Form | Tool | Admin? | Updates | Use when |
|---|---|---|---|---|
| **MSI** | WiX Toolset (v7.0.0 as of 2026-04; `wix build`, `wix msi validate`; ⚠ OSMF EULA on binaries, check terms for commercial use) | Per-machine yes; per-user (`Scope="perUser"`) no | Your own (MajorUpgrade + update check) | Enterprise/Intune/GPO deployment, explicit "MSI" ask, Win32 Store submission |
| **MSIX** | Visual Studio / `winapp` / MSIX Packaging Tool | No | Built-in via `.appinstaller` or Store | New WinUI 3 apps, clean install/uninstall, Store |
| **Setup.exe (Velopack)** | velopack/velopack (active successor to Squirrel) | No | Built-in delta updates, cross-platform | Self-updating app where MSI is not required |
| **Setup.exe (Squirrel)** | Squirrel.Windows / electron-winstaller (in the folder) | No | Built-in delta updates | Electron apps; **not an MSI** - Squirrel's "MSI" is only a machine-wide bootstrapper |

MSI rules that prevent repeat rounds:
- Fix the `UpgradeCode` at project creation and **never change it**. Change `ProductCode` on every version (WiX `*`) and use `<MajorUpgrade>` so a new version replaces the old one.
- Bump the version on every build you hand over. MSI compares only the first three fields.
- Don't suppress ICE validation errors. Fix them.
- Keep user data out of `INSTALLFOLDER`: put it in `%LOCALAPPDATA%\<App>` so uninstall and upgrade never touch it. Uninstall states what it leaves behind.
- Put models in their own feature/component (or a separate download) so a code fix does not re-ship hundreds of MB.
- Silent paths must work: `msiexec /i app.msi /qn /l*v install.log`, `msiexec /x {ProductCode} /qn`.
- Signing: sign every PE file and the MSI. A Store MSI/EXE submission needs a cert that chains to the Microsoft Trusted Root Program (self-signed is rejected). Sideload/internal can use Azure Artifact Signing or a self-signed cert plus an Intune cert profile (`windows-dev-docs: package-and-deploy/choose-distribution-path.md`, `code-signing-options.md`).
- An unsigned or new installer triggers SmartScreen. See `smartscreen-reputation.md` and tell the user before they see the warning.

## 3. Android packaging

- Debug: `./gradlew assembleDebug`, then `adb install -r app-debug.apk`.
- Release: `./gradlew bundleRelease` (Play, AAB) or `assembleRelease` (sideload APK), signed with a release keystore. Keep the keystore out of Dropbox and the repo, and back it up: losing it means you can never update the app.
- R8/minify on for release, with a smoke test of the minified build (R8 breaks reflection/JNI model loaders).
- `versionCode` goes up on every build you hand over. Sideloaded APKs update only when the signature matches and versionCode increases.
- Permissions: ask at the moment of use, and design the denied state (stage 4).
- A model above ~150 MB does not go in the base APK. Use Play Asset Delivery (install-time or on-demand pack) for Play, or a first-run download with a hash check for sideload.

## 4. Source repos in `Dropbox\Skills and Repo\Windows App Development Skills`

| Zip | What it is | Use it for | Ignore unless |
|---|---|---|---|
| `windows-dev-docs-docs` | Microsoft Learn Windows docs (9,976 files) | **Primary reference**: `hub/apps/package-and-deploy/*` (distribution, signing, MSIX, SmartScreen, CI), `hub/apps/publish/publish-your-app/msi/*` (Store MSI rules), `hub/apps/develop/testing/` (WinUI unit tests), `hub/apps/develop/ai-powered/` (Phi Silica, Windows ML, text recognition) | - |
| `WindowsAppSDK-main` | Windows App SDK source + `specs/` | Feature specs: AppLifecycle, AppNotifications, Deployment, Storage.Pickers, Windowing, themes | You need SDK internals |
| `react-native-windows-main` | RN for Windows | Single-codebase path (stage 2) | Native path chosen |
| `fluentui-react-native-main` | Fluent controls for RN | Fluent look in RN apps | Native path chosen |
| `v8-jsi-main` | V8 engine for RN-Windows | - | Debugging the JS engine |
| `Squirrel.Windows-develop` | Setup.exe installer + delta updater | Electron/Win32 apps that want Chrome-style updates | MSI is required (it is not MSI) |
| `windows-installer-main` | `electron-winstaller` (Squirrel for Electron) | Electron builds | Not Electron |
| `agent-framework-main`, `agent-framework-go-main`, `Agents-for-python-main` | Microsoft Agent Framework / M365 Agents SDK | An app that must orchestrate agents/tools or ship as a Teams/M365 agent | Plain app with a local SLM |
| `aspire-main` | .NET Aspire (distributed app orchestration) | App has a backend service fleet | Desktop/mobile-only app |
| `typespec-main` | API definition language | App calls or exposes an HTTP API you design | No API |
| `roosterjs-master` | Browser rich-text editor | Rich text inside a WebView/web UI | Native text controls suffice |

**Gaps in the folder that the agent fills from the vendor's current docs (checked at stage 2):** WiX Toolset (the actual MSI authoring tool), native Android (Kotlin/Compose/Gradle), and on-device model runtimes (ONNX Runtime GenAI, llama.cpp, LiteRT). Treat every version number as unverified until checked on the day.
