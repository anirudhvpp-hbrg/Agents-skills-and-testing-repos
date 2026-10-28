# Recurring blank console windows

A blank terminal that appears on a schedule is a scheduled task holding a console open for a few
seconds. It is not the terminal, not a virus, and not a symptom of anything else. Find the task,
change how it is launched, and leave its work running.

## 1. Find the spawner

List every non-Microsoft task with its hidden flag, repetition and action. A window that *recurs*
has a repeating trigger, so look at the repetition column first.

```powershell
Get-ScheduledTask | Where-Object { $_.TaskPath -notlike '*Microsoft*' } | ForEach-Object {
  $t = $_
  $r = ($t.Triggers | Where-Object { $_.Repetition.Interval }).Repetition.Interval
  '{0}{1} | repeat={2} | hidden={3} | {4}' -f $t.TaskPath, $t.TaskName, $r, $t.Settings.Hidden,
    (($t.Actions | ForEach-Object { $_.Execute + ' ' + $_.Arguments }) -join ' ;; ')
}
```

Then read the suspect's XML — the settings you are looking for do not appear in `/fo LIST /v`:

```bash
schtasks /query /tn "<task name>" /xml
```

A console window is guaranteed by this combination: `<LogonType>InteractiveToken</LogonType>`,
**no** `<Hidden>true</Hidden>`, and an `<Exec>` whose command is `cmd.exe`, a `.cmd`/`.bat`, or any
console program.

## 2. Prove it fires at the boundary

Sample process creation across the trigger time rather than watching the screen:

```powershell
Get-CimInstance Win32_Process -Filter "name='cmd.exe' or name='conhost.exe' or name='wscript.exe'" |
  Where-Object { $_.CreationDate -gt (Get-Date).AddSeconds(-25) } |
  ForEach-Object { '{0} {1} pid={2} ppid={3} {4}' -f (Get-Date -Format 'HH:mm:ss'), $_.Name, $_.ProcessId, $_.ParentProcessId, $_.CommandLine }
```

A `cmd.exe /c "<script>"` with its own `conhost.exe` appearing at `:00` of the minute is the
window. The parent `ppid` is the Task Scheduler engine, not the script.

Two corroborating signals:

- **The job's own log.** A maintenance task usually logs its start; `^C` or a missing exit line in
  that log is the user killing the popup by hand.
- **The task's `Last Result`.** `-1073741510` (`0xC000013A`) is the console being closed mid-run —
  human intervention, which confirms the window was visible.

Check the action still exists before calling the task legitimate: a task pointing at a deleted
script flashes a window on every firing and fails silently.

## 3. Fix the launch, not the schedule

There are two independent decisions: whether the task is marked hidden, and how its child is
started. Set both — `Hidden` alone is not reliably enough for a `cmd.exe` action.

Route the action through a GUI-subsystem interpreter, not a script host. `pythonw.exe <dispatcher>.py
--task <name>` creates no console at all, and — unlike `wscript.exe` plus a `.vbs` — it does not trip
Windows 11's `VBScriptDeprecationAlert`, which turns the wrapper itself into the thing the user
complains about. Copy `templates/run_hidden.py` and give the task that action:

```bash
schtasks /create /tn "<task name>" /tr "\"<abs pythonw.exe>\" \"C:\MITRA\tools\run_hidden.py\" --task <name>" /sc minute /mo 15 /f
```

`Hidden` and the launch method are two separate decisions — set both:

```bash
schtasks /create /tn "<task name>" /xml <new.xml> /f
```

Write `<new.xml>` **from scratch** — keep the trigger and settings you read, change the action, add
Hidden. Do not build it by redirecting `schtasks /query /xml` to a file and string-replacing: the
redirect writes UTF-16 and the round trip doubles the backslashes in paths, so the replace silently
finds nothing. A short Python writer with `encoding='utf-16'` is reliable.

Point the launcher at an **absolute interpreter path**. Task Scheduler does not hand the child the
interactive shell's PATH: a bare `python` can resolve to a different install than the one the script
was written for (a Store build versus a newer managed build) and die on an old CLI's argument parser.

## 4. Verify, and beware the boundary race

- Run once on demand (`schtasks /run /tn "<task name>"`), then require `Last Result: 0` **and** a new
  line in the job's own log.
- Then watch two real boundaries with `scripts/watch-console-spawns.ps1`. The only visible console
  should be the user's own terminal; a hidden job creates a `wscript.exe` that owns no window.
- `Last Run Time` advances only when the task actually starts. A query issued seconds after the
  boundary can still show the *previous* run and an unchanged `Next Run Time` — wait for the next
  boundary, and trust the job's log line over the schedule query.

## 5. Consoles that come from the agent's own children

### 5a. The default-terminal handoff (DefTerm) - what DETACHED_PROCESS does not stop

On Windows 11 with Windows Terminal as the default terminal application, a console-subsystem child
started by a **console-less** parent is handed to Windows Terminal, which paints a terminal tab that
opens and closes. The window class is `PseudoConsoleWindow` / `CASCADIA_HOSTING_WINDOW_CLASS`, **not**
`ConsoleWindowClass` - a watcher that only matches `ConsoleWindowClass` reports "nothing" while the
user watches tabs strobe.

`DETACHED_PROCESS` (0x8) does **not** prevent this. `CREATE_NO_WINDOW` (0x08000000) does. Proven with
an A/B spawn from one `pythonw.exe` parent: no flag -> 1 new pseudo-console window, 0x08000000 -> 0.
Sample it by polling `EnumWindows` every 400-500 ms for those three classes, then resolving the
owning pid to `Win32_Process` and walking `ParentProcessId` twice to read the grandparent command
line - that chain is what names the culprit (`pythonw.exe supervisor.py -> python.exe <job>`).
`MainWindowHandle` on `conhost` reads 0 either way, so it proves nothing.

### 5b. A supervisor that restarts faster than its child boots

A child needing 40-60 s to publish its pid file, polled every 20 s by a keep-alive loop, is spawned
again and again: four starts, a storm cooldown, then four more, indefinitely. Each start is one
visible window, so the symptom reads as "terminals keep popping up" with no clock schedule to match.
Fix both ends: `CREATE_NO_WINDOW` on the spawn, and make the loop **wait for the child to publish a
live pid** (roughly 3x its real boot time) before the next check. Check the health signal too: a pid
file written only by the *supervised* instance reads as "missing" whenever a different instance (a
CLI start) is the one serving, which is exactly what drives the loop.

### 5c. Stdio MCP servers and other agent children

A flash that follows the agent starting work — not the clock — is a child spawned without
`CREATE_NO_WINDOW`. On Windows every console-subsystem child gets its own window unless the parent
passes the flag. Stdio MCP servers are the usual offenders (`github-mcp-server.exe`,
`cmd /d /s /c npx …`, `cmd /c <server> --stdio`).

Tell them apart by age and parent, not by task schedule:

```powershell
Get-CimInstance Win32_Process |
  Where-Object { $_.Name -in @('conhost.exe','cmd.exe','wscript.exe') } |
  Select-Object Name, ProcessId, ParentProcessId, CreationDate |
  Sort-Object CreationDate -Descending | Select-Object -First 15
```

Fix it once in the spawn helper rather than per server: wrap `anyio.open_process` before the first
server starts. The `mcp` SDK's `stdio_client` calls it by module attribute, so one wrap covers every
stdio server.

```python
CREATE_NO_WINDOW = 0x08000000

def install() -> bool:
    if sys.platform != "win32":
        return False
    import anyio
    original = anyio.open_process
    if getattr(original, "_hidden", False):
        return False

    async def open_process_no_console(*args, **kwargs):
        kwargs.setdefault("creationflags", CREATE_NO_WINDOW)
        return await original(*args, **kwargs)

    open_process_no_console._hidden = True
    anyio.open_process = open_process_no_console
    return True
```

Call it at import time of the module that owns the spawn (for the agent tool registry,
`tools/mcp_tool.py`), and prove the wrap with a one-liner that imports that module and reads
`anyio.open_process._hidden`.

The wrapper binds when the module loads, so it only affects processes started **after** it is in
place — the running gateway keeps its loaded copy. Report it as "applies at the next start", never as
"the flashes have stopped".

## Pitfalls

- **The window lasts two to four seconds.** A human glance misses it and a screenshot usually does
  too; the process-creation probe is what makes this diagnosable.
- **Keep the work.** Silencing a maintenance job by disabling or deleting it removes the function the
  user asked for. Only retire a task when its command is also broken, and say which of the two you did.
- **A `__pycache__`-era task may run two processes.** A `.cmd` that calls an interpreter spawns
  `cmd.exe` and the interpreter, each with a `conhost.exe`. Fix the mechanism, do not chase the second
  window.
- **Vendor tasks are not the culprit.** NVIDIA, OneDrive, OEM launchers and updaters are GUI
  programs; they are `Hidden=False` and still never paint a console. Only console-class actions matter.
- **Elevation.** A task in the root folder that runs as the current user re-registers without admin;
  a task running as SYSTEM or living in a protected folder needs an elevated shell — hand the user
  the one-liner rather than looping on access-denied.
- **Re-registering can change behaviour you did not intend.** Copy the settings block verbatim
  (battery rules, multiple-instance policy, execution limit, start-when-available). A task that stops
  running on battery or starts overlapping copies is a new bug wearing a fixed popup.
