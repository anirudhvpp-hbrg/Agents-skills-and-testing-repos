# Runtime relocation checklist (HERMES_HOME, source, staging)

This is a cutover script he runs from a normal PowerShell window with every Mitra session closed. The stop step kills the gateway that a live chat depends on, so it can never run from inside a session. A working implementation with check/run/verify/rollback/retire modes is `C:\Users\aniru\Documents\Mitra Hermes\Ops Notes\Cutover\mh_cutover.py`, with INSTRUCTIONS.md beside it. Run its `check` mode first: it lists every reference it will edit and every process it will stop. Status: check mode and the rewrite, copy and link logic have been tested; `run` has not yet been run end to end, so treat its first run as the real test.

## What lives where on the reference host (re-inventory before trusting)
| Piece | Path | Wired by |
|---|---|---|
| HERMES_HOME | %USERPROFILE%\Documents\MitraData\MitraHermesAgent | HKCU\Environment\HERMES_HOME; Hermes_Gateway.vbs (HERMES_HOME, VIRTUAL_ENV, PYTHONPATH, CurrentDirectory, the unquoted python.exe in sh.Run); task \Hermes_Gateway (logon trigger) runs the .vbs |
| Gateway interpreter | HERMES_HOME\tools\python-3.14.7*\python.exe | the .vbs; every installs\*\environments\*\venv\pyvenv.cfg `home =` |
| CLI interpreter | C:\MITRA\venv314 (does not move) | bin\mitra.cmd / bin\mitra read python.selected.txt; the editable install's `__editable___*_finder.py` MAPPING and `direct_url.json` name the fork |
| Live source | C:\Users\aniru\Documents\MitraHermes\hermes-fork | PYTHONPATH in the .vbs; FORK= in bin\mitra(.cmd); venv314 editable finder |
| Staging venv | C:\Users\aniru\Documents\mitra-hermes-staging | venv_guard targets.json, guard.py and locks\*.json; python.blocked.txt plus icacls `(DENY)(RX)`; the Console Sentinel startup .lnk (whose target is the blocked pythonw) |
| User PATH | HERMES_HOME\bin, the staging .venv\Scripts, C:\Users\aniru\Documents\MitraHermes | HKCU\Environment Path (REG_SZ) |
| C:\MITRA\tools | run_hidden.py, gateway_supervisor.py, reload_supervisor.py, python_select.py, dominion.py, memstate.py, python.selected.json | literal defaults, plus `LOCALAPPDATA/"MitraHermesAgent"` joins |
| Links in the trees | 5 Dropbox junctions in HERMES_HOME; node_modules junctions in hermes-fork and hermes-agent; git-bash etc\mtab -> /proc/mounts | junctions, not symlinks |
| GitHub MCP | config.yaml mcp_servers.github.command | absolute exe path under HERMES_HOME\bin |
| Never moves | C:\MITRA\brain, C:\MITRA\tools, C:\MITRA\venv314 | — |

## Order
1. Disable the five MITRA/Hermes scheduled tasks *before* killing anything, or a task or a CLI auto-start revives the gateway mid-copy. Match processes on `hermes_cli` and `github-mcp-server` as well as the old paths: CLI sessions run from venv314, so their exe is not under any old path. Ask him to type STOP before killing them.
2. Copy, then rename the old trees to `*.pre-move-<id>`; the renamed tree is the rollback copy, so a separate zip snapshot is redundant. Do not use C:\Users\aniru\Pruning, which is closed. Hash every file as you copy and again from the destination.
3. Recreate links: `os.scandir` with `entry.is_junction()`. `os.readlink` returns a `\\?\` prefix; strip it. Recreate with `mklink /J`, re-pointing targets that lie inside a moved tree. Never descend into a link, or the Dropbox brain gets copied.
4. Rewrite path strings in the new copy only: the .vbs, config.yaml, bin launchers, top-level .cmd/.sh files, and every `pyvenv.cfg`, `*.pth`, `direct_url.json`, `__editable__*finder.py` and `.git` file found during the copy. This in-place rewrite is the scripted path. Rebuilding venvs is the fallback if the gate fails, because an editable rebuild needs a build backend and network.
5. Copy the icacls DENY onto the new copies of the blocked interpreters: parse `icacls <old>` for `(DENY)(..)` and replay it. A copy inherits the parent ACL, so the new exe is otherwise unblocked.
6. Gate before switching. Run the new gateway interpreter with HERMES_HOME, PYTHONPATH and VIRTUAL_ENV set to the new paths: `-c "import ctypes, sqlite3, ssl; import hermes_cli.main, hermes_constants as h; print(h.get_hermes_home())"`. It must print the new home. If it fails, abort: nothing outside the new copy has changed yet.
7. Switch, backing up each file first: the outside files, both registry values (keep the REG_SZ type, then broadcast WM_SETTINGCHANGE), the task action (Export-ScheduledTask to XML first, then Set-ScheduledTask), and the Sentinel .lnk. If any step throws, undo automatically from the journal.
8. Tell him to restart the PC. A running Windows Terminal hands its old environment to new tabs, so only a restart guarantees every process sees the new HERMES_HOME. Then verify: the gateway cmdline is under the new path, `gateway_state.json` names it, venv314 imports the fork from the new Source, and each old folder holds only POINTER.md. Anything else there means some process fell back to the default home.
9. After 48 h and a passing verify, retire through C:\MITRA\tools\to_delete.py. First remove only the link entries from the `.pre-move` trees (`os.rmdir` on a junction leaves its target alone). Otherwise the zip walks into Dropbox and the removal step can reach the brain.

## Path-rewrite rules
- One old path appears in five spellings: `C:\x`, `C:/x`, the doubled backslashes of JSON and Python literals, MSYS `/c/x`, and `file:///C:/x`. Match case-insensitively, with a lookahead so `MitraHermes` never matches `MitraHermesAgent`. Check idempotence: a second pass must change nothing.
- A target with a space breaks unquoted uses. Quote the interpreter inside VBS `sh.Run` as `"""<exe>"" -m ...`, write `%20` in file URLs, and keep a bash glob outside the quoted prefix (`"/c/.../Runtime"/installs/*`).
- Code that derives the default home (`os.path.join(LOCALAPPDATA, "MitraHermesAgent")`, `%USERPROFILE%\Documents\MitraData\MitraHermesAgent`, `"$HOME"/AppData/Local/MitraHermesAgent`) does not contain the literal path. Replace it with `HERMES_HOME or <new>`.

## Target vetting
- Refuse OneDrive and Dropbox for live state. Documents is often redirected to OneDrive\Documents, while the plain C:\Users\<u>\Documents can still be local. Check the Personal shell-folder value and run a reparse-point query.
- Controlled Folder Access protects Documents: `(Get-MpPreference).EnableControlledFolderAccess` must be 0. Otherwise python writes to state.db there get blocked.
- Downloads works but is fragile: Storage Sense can be set to purge unopened files, and people clear it by hand.
- A target that already holds an older product copy (e.g. a v4 repo) stays untouched. Use fresh subfolders (Runtime/Source/Staging) and say in the pointer that the old copy is not live code.
