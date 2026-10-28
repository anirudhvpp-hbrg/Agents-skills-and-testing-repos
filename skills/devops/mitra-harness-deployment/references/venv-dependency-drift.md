# Venv dependency drift: diagnose and repair a harness that will not start

Use when `mitra` (or the gateway) fails on `ModuleNotFoundError: <pkg>`, on
`SystemExit: Web UI requires fastapi and uvicorn`, or when `--version` works but
startup does not.

## Read the failure shape first

| Symptom | Meaning |
|---|---|
| New CLI process dies on `ModuleNotFoundError`, gateway keeps serving fine | package absent from the venv the launcher resolves to; running processes imported it before it vanished and never re-import |
| Gateway dies seconds after start with `Web UI requires fastapi and uvicorn` | optional extra missing from the gateway's venv |
| `--version` prints but the TUI crashes | shallow import path passes, full startup path (config, memory provider, tool registry) does not |
| `uv pip check` reports a `requires X==1.2.2 but 1.2.4 is installed` line | someone installed *latest* where the project pins a version |

An already-running daemon is not evidence that the venv is healthy. Never conclude
"works for me" from the gateway.

## Locate the venv that actually gets imported

```bash
which -a mitra                                   # first hit on PATH is the one the user runs
cat <that venv>/pyvenv.cfg                       # which interpreter it was built with
ls <that venv>/Lib/site-packages | wc -l         # rough size check
ls <that venv>/Lib/site-packages | grep -i <pkg> # absent directory = the whole diagnosis
```

The staging venv (`mitra-hermes-staging/vendor/<product>/.venv`) carries the editable
install of the fork and normally sits ahead of everything else on PATH, so it — not a
managed install under `%LOCALAPPDATA%` — is what breaks the user's `mitra` command.
Confirm the fork is imported from there before editing anything:
`<venv>/Scripts/python.exe -c "import hermes_cli.main; print('ok')"`.

## Repair with the PINNED version, not the latest

```bash
grep -n "<pkg>" <repo>/pyproject.toml                 # e.g. "python-dotenv==1.2.2; python_version >= '3.13'"
uv pip install --python <venv>/Scripts/python.exe "<pkg>==<pinned>"
uv pip check --python <venv>/Scripts/python.exe        # ONE pass tells you every remaining problem
```

- Installing latest satisfies the import and then leaves `uv pip check` reporting a hard
  requirement conflict; the next upgrade or `pm` pass moves it again.
- `uv pip check` is the drift detector: it lists every incomplete or conflicting
  distribution at once instead of one traceback per package. Expect and ignore
  `nemo-relay`'s unreadable-METADATA complaint — the agent runs without Relay plugins.
- Install into the SAME venv the failing launcher resolves to. `pm repair`-style fixes are
  refused when the running process does not own the dependency environment; don't loop on
  them.
- Pass native paths (`C:/...`) to uv. MSYS `/c/...` yields "No virtual environment found".
- A uv operation against that venv can itself drop a package (watch site-packages mtimes
  for a batch of fresh installs around the time it broke). Nothing logs the failure,
  because the process that would have logged it was the one that died — say so plainly
  instead of inventing a cause.

## When the interpreter itself is blocked, not the packages

Symptom shape:

```
'C:\...\.venv\Scripts\python.exe' was blocked by your organization's Device Guard policy.
Contact your support person for more info.
Fatal error in launcher: Unable to create process using '"...python.exe" "...mitra.exe"'
```

That is Windows App Control (Smart App Control on top of WDAC), not a missing package. Two shapes: the exe is refused at process creation, or the exe starts and then dies on `import ctypes` because `_ctypes` (usually inside an unsigned uv standalone base) was blocked. `-c pass` misses the second shape. Nothing is uninstalled.

Diagnose with three read-only probes:

```bash
# 1. Is App Control enforcing?  1 = enforcing, 0 = off, 2 = evaluation
powershell -NoProfile -Command "Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\CI\Policy' | Select-Object VerifiedAndReputablePolicyState"
# 2. Which file, under which policy (3033 = blocked, 3077 = blocked + policy id)
powershell -NoProfile -Command "Get-WinEvent -LogName 'Microsoft-Windows-CodeIntegrity/Operational' -MaxEvents 40 | Where-Object { \$_.Id -in 3033,3077 } | Select-Object -First 4 TimeCreated,Id,Message | Format-List"
# 3. What still runs. `-c pass` is not the test: the staging venv answers it with 0 and
#    then dies on `import ctypes` because Smart App Control blocked its `_ctypes` DLL.
for p in <recorded>/python.exe <venv>/Scripts/python.exe; do
  printf '%-90s ' "$p"; "$p" -c "import ctypes" >/dev/null 2>&1 && echo ALLOWED || echo BLOCKED; done
```

Policy id `{0283ac0f-fff1-49ae-ada1-8a933130cad6}` is Microsoft's own Windows policy — the
"your organization" wording is Smart App Control talking, not an IT department.

Rules:

- **A policy block hits one file, not an installation.** `pythonw.exe` in the same `Scripts\`
directory, the uv-managed interpreter, the Store Python and every managed-env python can keep
running while the console `python.exe` is refused. Never report "Python is broken" — probe each
candidate by running it.
- **Fix the resolver, not the binary.** Launcher shims and the gateway supervisor must try the
preferred interpreter and then fall through to one that can `import ctypes` (not `-c pass` — the staging venv passes that and then dies on its blocked `_ctypes` DLL). `.exists()` is true for a blocked file. Keep the preferred path first so
the venv heal still runs whenever it is usable, and skip the heal when it is not (the heal targets
that same interpreter).
- **A managed-env interpreter needs `PYTHONPATH=<fork>` or it runs a different product.** Verified:
`cd $HOME && installs/<id>/environments/<env>/venv/Scripts/python.exe -m hermes_cli.main --version`
prints `Hermes Agent v0.22.2` from that install's own workspace, while the same command with
`PYTHONPATH=<fork>` prints `Mitra Hermes vgit.<sha>` and the fork's install directory. Set it in the
fallback branch of every shim, and prove the line by running `--version` and reading the install
directory.
- **Children die too, and they need their own resolver.** A healthy gateway in memory keeps spawning
  the blocked binary: `execute_code` fails with `[WinError 4551] An Application Control policy has
  blocked this file` (the code kernel's `_resolve_child_python` returned `sys.executable`), and a
  plugin slash command raises the same error out of its own `subprocess.run([VENV_PY, ...])`. Fix:
  `agent/interp.py` — `allowed_python(prefer=None)` probes the recorded interpreter first, caches the
  answer per process, and falls back through `MITRA_PYTHON` → `prefer` → `sys.executable`;
  `blocked(exc)` returns True for winerror/errno 4551 or 225 and for the Device Guard wording. Wire it
  into every child-python spawn (`tools/code_execution_env._resolve_child_python`, plugin commands);
  a plugin outside the fork can `from agent.interp import allowed_python` because the fork is on
  `sys.path`. Verify by asking it for the blocked path — `allowed_python("<blocked python.exe>")`
  must return a different interpreter — and by `blocked(OSError(4551, "..."))` → True while an
  unrelated OS error → False. Modules already imported by the running gateway keep the old code, so
  these fixes land on the next start; say that rather than claiming the error is gone.
- **Read the spawn site from the log, not from a grep.** `$HERMES_HOME/logs/errors.log` carries the
  full traceback — the plugin path and line number, or `tools.code_kernel: session kernel failed` —
  while the CodeIntegrity event (3033/3077) names the *process* and the *blocked file*. Pair them:
  the event tells you what was refused, the traceback tells you who asked for it.
- **Do not lift the policy.** Smart App Control can only be switched off, and only a Windows reset turns it back on. Do not offer that. Rebuild or retarget the spawn onto an interpreter the policy already allows, so the blocked binary is never started.

## Make it not recur: signed base, recorded choice, proven fallback

A resolver that falls through is damage control. The durable fix is to stop depending on an
unsigned binary at all, and to make the choice a recorded fact that every entry point reads.

1. **Build every runtime venv from the device's own signed Python.** A venv's `Scripts\python.exe`
is a copy of its base interpreter, so a venv built from an Authenticode-valid base
(`Get-AuthenticodeSignature` → `Valid`, signer `CN=Python Software Foundation` for python.org, or
the Microsoft-signed Store build) carries a signed binary and survives the policy. A uv
`python-build-standalone` interpreter is unsigned by construction — that is the file that gets
blocked. Test a candidate base by running it, not by reading a version string.
2. **No new interpreter install per device.** `mitra_bootstrap.py` (in `C:\MITRA\tools`, alongside
`python_select.py`) takes an existing Python ≥ 3.13 on the machine, builds the venv, installs the
fork plus the extras that are not hard requirements (telegram, fastapi, uvicorn, mcp, anthropic,
the pinned dotenv), verifies the imports, records the interpreter and captures a guard lock. On a
machine pinned to 3.13 that is the whole answer; it refuses a standalone build as a base.
3. **Record the choice once, read it everywhere.** `python_select.probe()` ranks candidates by
harness-importable, then signed, then not-a-standalone-build, and writes `python.selected.json` /
`.txt`. The shims, `gateway_supervisor.resolve_python()` and every scheduled job read that record
first — a bare python.org install is signed but has no dependencies, so "runs" is not the test;
`import hermes_cli.main` is.
4. **Repair through an interpreter that runs.** The 30-minute guard task used to be driven by the
very binary the policy blocked, so the safety net died with the runtime. Drive it from the task's
own interpreter: re-probe, re-record, then repair every guarded venv *through* the chosen one, and
verify the harness imports at the end. Keep one append-only log line per run so a silent break is
visible later.
5. **Prove the fallback instead of assuming it.** A small test that poisons the recorded choice
(and uses a text file named `python.exe` as the "blocked" candidate) asserts four things: an
unrunnable `python.exe` is classified as blocked and never chosen; the supervisor ignores a dead
record; the CLI still answers with a dead record; the recorded interpreter imports the harness.
Run it after touching the chain and after any policy update — 4/4 is the bar.

Pitfalls from building it:

- `subprocess.run([<bash shim>])` fails on Windows with `WinError 193` (`%1 is not a valid Win32
application`) — invoke the shim through `bash` when a Python test drives it.
- The mirror/backup tasks inherit the same defect as the launcher: any task whose argv starts with
hard-coded `<venv>\Scripts\python.exe` becomes a no-op the moment that file is blocked. Point task
interpreter resolution at the same record.
- A venv whose base interpreter is later blocked still *works* if the copy's signature is valid —
re-check the copy, not the base, before rebuilding anything.

## Dominion: who may administer the machine

Classify before touching anything. Two questions, both cheap:

```bash
powershell -NoProfile -Command "([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)"
powershell -NoProfile -Command "dsregcmd /status | Select-String 'AzureAdJoined|DomainJoined|EnterpriseJoined'"
```

- **Self-governing** — not joined, and the owner holds admin on it. MITRA may administer this box:
  keep Defender exclusions for its own directories and own a highest-privilege task so the runtime
  keeps healing after any policy change or Windows update, without asking per incident.
- **Restricted** — joined, or admin belongs to someone else. Change no policy, add no exclusion;
  run inside the policy with the recorded-interpreter chain and say plainly that the machine is
  restricted. A workaround that quietly alters a governed device is worse than a slower fallback.

The tool is `C:\MITRA\tools\dominion.py`:

| Command | Effect |
|---|---|
| `status` | read-only: join state, elevation, App Control state, 24 h code-integrity block count, MITRA task, Defender exclusions, claim state, and a one-line verdict |
| `elevate` | one UAC prompt, then `claim` — the only way to elevate; there is no silent self-elevation |
| `claim` | adds Defender exclusions for `C:\MITRA`, the fork, the runtime venv and `HERMES_HOME`, registers the hidden SYSTEM task that runs `health_check.py` every 30 min, writes `dominion.json` |
| `release` | removes those exclusions and unregisters the task — the claim is reversible |
| `sac-off --yes` | disables App Control; **one-way**, needs a Windows reset to undo |

Rules:

- **Do not run `sac-off`, and do not offer it.** Disabling Smart App Control is one-way and is not a MITRA fix. Accomplish the work on an interpreter the policy already allows. Name the block; do not propose turning the policy off.
- **Claim is per device, not per account.** A laptop he does not administer must report `restricted`
  and keep working through the fallbacks; do not carry this machine's claim state anywhere else.
- **Elevation is a user action, not a step you can complete.** Print the exact command and wait;
  a claim that reports success without the task actually registered is the failure mode to check
  for (`dominion.py status` shows `mitra task : (absent)`).

## Prove the repair

Three rungs, cheapest first; stop only after the third:

1. `<venv>/Scripts/python.exe -c "import hermes_cli.main; print('ok')"`
2. `<venv>/Scripts/mitra.exe --version` → `Mitra Hermes vgit.<sha>`
3. `<venv>/Scripts/mitra.exe doctor` → tool imports listed, `Memory Provider ✓ mitrasql active`
4. Launch the TUI in a pty background process, read the banner (`N tools · N skills`), then
   `/exit`; kill the process if it lingers. This is the only rung that proves the real
   startup path.

`--version` alone is not proof: it exercises a shallow import and prints happily from a
venv that cannot start.

## Before reporting, count the survivors

Old CLI sessions and gateways accumulate as orphaned `mitra.exe`/`python.exe` processes,
each holding memory. Enumerate with start times before proposing any cleanup:

```bash
powershell -NoProfile -Command "Get-Process mitra*,python* -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,StartTime | Sort-Object StartTime | Format-Table -AutoSize"
```

Distinguish the live gateway and its supervisor (longest-lived, `gateway run` / `pythonw`)
from stale interactive sessions, and name which ones you would kill before touching them.
A gateway started *before* the venv broke is also the reason a broken venv looks healthy.
