# <App name> - Requirements brief (Stage 1)

**One line:** <who> uses it to <do what> so that <what changes for them>.
**Version of this brief:** 0.1 · <date> · status: draft / agreed

## Requirements

| ID | Requirement (user's words) | Interpreted as | Acceptance check | Priority |
|---|---|---|---|---|
| R-01 | | | "Given …, when …, then …" | Must |
| R-02 | | | | Should |

## Day-one questions

| Question | Answer | Default if unanswered |
|---|---|---|
| Platforms | | Windows 11 x64 |
| Install form (MSI / MSIX / Store / APK / Play) | | Per-user MSI |
| Admin rights allowed? | | No |
| Online, offline, or both | | Offline-first |
| Where user data lives | | `%LOCALAPPDATA%\<App>` / Android app-private storage |
| How updates reach users | | In-app update check + `--update` |
| Who signs the binaries | | Self-signed for internal; flagged for Store |
| Delivery form (folder / zip / installer) | | Installer in a normal folder |
| Minimum hardware (RAM, NPU/GPU, Android API) | | 8 GB RAM, no NPU; Android 10 (API 29) |
| Data sensitivity / what may leave the device | | Nothing |
| On-device AI needed for which requirement? | | None until an R-ID needs it |

## Constraints that decide the design
- <e.g. "models < 1 B params" → generative output is short and templated, stated as a limit>

## Open questions (only those that change direction)
1.
