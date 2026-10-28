# Cross-device install and update (MITRA Hermes, the hermes fork)

The installer lives in `Dropbox/1. My Applicaitons/0. Development Phase/My Mitra Harness/`
(`mitra-device.sh`, `mitra-device.ps1`, `mitra-serve.ps1`). This file is the per-device procedure around it.

## Decide the role before touching a device

| Role | Devices | Brain root | May write memory? |
|---|---|---|---|
| **Writer** | exactly one (the reference host) | local, e.g. `C:\MITRA\brain` | yes |
| **Reader** | every other machine | `<home>/MitraHermes/brain`, local copy | no |
| **Client** | phone / tablet | none — talks to a gateway | no |

Two devices pointed at one `.db` is what produces conflicted `-wal` files and a torn transaction. A reader gets its
own directory, seeded from the published Markdown plus the cold shards; it never opens a `.db` inside the sync root.

## What the installer does (so nothing is a surprise)

1. Requires `git`; installs `uv` from astral.sh when missing.
2. Clones `origin/main`, or on an existing clone does `fetch` + `merge --ff-only` (a diverged tree is warned about
   and left alone).
3. Creates the venv at **Python 3.13** (refuses a venv older than 3.13 — 3.12 installs with missing packages and
   memory dies silently).
4. `uv pip install -e <src> --reinstall-package mitra-hermes`, skipped unless `pyproject.toml` changed (`--force`
   overrides).
5. Writes the launcher (`bin/mitra`, `mitra.cmd` on Windows) and `env.sh` / `env.ps1`, exporting `HERMES_HOME`
   and `MITRA_BRAIN_ROOT`.
6. **Proves memory**: imports `plugins.memory.mitrasql.MitraSQLProvider` against the brain root and dies if that
   fails. This is the gate that catches a wrong venv.
7. Never restarts a gateway — new code loads on the next start.

## Commands per OS

macOS / Linux:

```sh
xcode-select --install                                   # git
curl -LsSf https://astral.sh/uv/install.sh | sh          # uv
gh auth login                                            # repo is private; or MITRA_REPO_URL="https://<token>@github.com/..."
sh mitra-device.sh --brain "$HOME/MitraHermes/brain"
"$HOME/MitraHermes/bin/mitra" setup                      # model + provider, then keys in hermes-home/.env
echo '. "$HOME/MitraHermes/env.sh"' >> ~/.zshrc
```

Windows, native PowerShell:

```powershell
winget install --id Git.Git -e
winget install --id=astral-sh.uv -e
.\mitra-device.ps1 -Brain "$env:USERPROFILE\MitraHermes\brain"
& "$env:USERPROFILE\MitraHermes\bin\mitra.cmd" setup
```

Windows, served from a machine that already has the folder (`mitra-serve.ps1` prints these lines):

```powershell
& ([scriptblock]::Create((irm 'http://<host>:8099/mitra-device.ps1'))) -Brain "$env:USERPROFILE\MitraHermes\brain"
```

Use the scriptblock form whenever flags are needed; a bare `iex (irm url)` cannot pass them because the remote text
carries its own `param()` block.

## Seed a reader's brain (the installer does not do this)

1. **Cold corpus** — copy `chunks/`, `graph/`, `enterprise/` `.db` files from the writer's brain (or its archived
   tree) into `<home>/MitraHermes/brain/`. These are read-mostly; refresh only when the writer re-ingests.
2. **Markdown truth** — copy `<writer brain>/sessions/md` (about 32 MB, 1,500 rows per part) into
   `<home>/MitraHermes/brain/sessions/md`, then `python brain_md.py rebuild --out-root <home>/MitraHermes/brain`.
   `brain_md.py` is not in the repository — it lives beside the writer's brain, so a seeding run needs that one file
   copied by hand until it is moved into `scripts/`.
3. **Register the shards.** The registry, not the directory, is what recall reads: insert a row per copied `.db` into
   `index.db`.`shards(path, table_name, rows, updated, note)` with the root-relative path and the table name
   (`chunks`, `entities`, `relations`, `enterprise`, `memories`, `decisions`, `sessions`). A copy without a registry
   row is invisible while it sits on disk looking healthy.

## Verification gates — one per claim

| Gate | Command | Expected |
|---|---|---|
| starts | `mitra --version` | a version line, exit 0 |
| memory wired | installer step 6 or `mitra doctor` | `memory provider mitrasql: OK` |
| brain real | `ls <brain>/index.db` | exists, non-zero |
| shards reachable | `sqlite3 <brain>/index.db 'select count(*) from shards'` | > 1 |
| gateway serves | `mitra gateway status`, then `curl -s http://127.0.0.1:<port>/health` | 200 |
| recall end-to-end | one search that needs a transcript | a corpus hit, not "no results" |
| Windows console fix | `python -c "import anyio,tools.mcp_tool;print(anyio.open_process._mitra_console_hidden)"` | `True`, and no black windows on gateway start |

## Rollback

- Bad commit: `git -C <src> reset --hard <previous-sha>`, then re-run the installer with `--force` / `-Force`.
- Corrupt venv on the reference host: `mitra-guard repair --deep --all` (offline, from the uv cache).
- Bad `mitra setup`: restore `HERMES_HOME` from a copy first — it holds `state.db` and sessions, and deleting it
  loses every conversation.

## Traps

- Two products, two launchers: `~/MitraHermes` is MITRA Hermes 5.x; `~/mitra-app` /
  `%LOCALAPPDATA%\mitra-app` is the older `mitra-harness` v4; `%USERPROFILE%\Documents\MitraData\MitraHermesAgent` is the reference
  host's shape. Two on one machine is the failure the first fleet install hit — check `command -v mitra`.
- The repo is private: a clone without GitHub auth fails, and the error names the token-URL workaround.
- The brain default is stale (see SKILL.md): pass `--brain` / `-Brain` every time.
- A running gateway keeps the old code; a commit is not live until a restart.
- Devices that read the archived `.db` tree need the Dropbox client running, or files fail with Windows error 22 /
  "cloud provider not running".
