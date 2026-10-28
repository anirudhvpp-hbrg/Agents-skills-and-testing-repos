# <App name> - Screen-by-screen specification (Stage 4)

**Status:** awaiting sign-off · version 0.1 · <date>
**Read this as:** what the user sees, what they can do, what happens next, and why.

## Navigation map

```mermaid
flowchart LR
  FirstRun[S0 First run] --> Home[S1 Home]
  Home --> Detail[S2 Detail]
  Home --> Settings[S9 Settings]
  Settings --> Doctor[S10 Self-test]
```

---

## S1 - <Screen name>

**Purpose:** <one line>
**Serves:** R-01, R-04 **Entry from:** S0 (after setup), app launch **Exits to:** S2 (open item), S9 (gear)

**Layout (top to bottom)**
1. Title bar / app bar - "<App>" · version in About only
2. <Element> - <real sample content> - <behaviour>
3. Primary action: **<Button label>** → <result> → S2

**States**

| State | What the user sees | Trigger |
|---|---|---|
| First run | | no data yet |
| Empty | "<real empty-state copy>" + primary action | |
| Loading | skeleton / progress with count "3 of 12" | |
| Success | | |
| Error | "<exact message>" + what to do next | |
| Offline | | |
| Permission denied | | Android: storage/mic/camera |
| Model not ready / unsure | | only if an SLM is on this screen |

**Inputs and validation**

| Field | Rule | Error text |
|---|---|---|

**Implementability (G4b)**

| Element | Control / API / library | Data source | Response class | Covered by test | Unknown → spike result |
|---|---|---|---|---|---|
| <list of items> | WinUI `ItemsRepeater` (virtualized) / Compose `LazyColumn` | SQLite FTS5 | Interactive | `FlowTests.Search` | - |

**Why this way:** <decision and alternatives rejected, tied to R-IDs>
**Platform notes:** Windows - <keyboard shortcuts, window size> · Android - <back behaviour, bottom nav>
**What could go wrong:** <risk → how this screen handles it>

---

<repeat per screen>

## Trace matrix

| | S0 | S1 | S2 | S9 | S10 |
|---|---|---|---|---|---|
| R-01 | | ● | ● | | |
| R-02 | | | | ● | |

Rule: every row has at least one ●, every column has at least one ● (INTRINSIC screens count against the intrinsic list in stage 3).

## Sign-off

- [ ] Anirudh approved on <date>. Changes after this point go to `docs/CHANGELOG.md`.
