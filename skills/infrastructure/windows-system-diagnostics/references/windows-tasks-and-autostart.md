# Windows scheduled tasks, login items and always-on processes

Depth for the case "this thing must run on a schedule / at login / always, without a console window, and it silently stopped".

## 1. Audit what actually runs, before changing anything

t```
schtasks /query /fo table | grep -iE "mitra|hermes|guard"          # owned tasks
schtasks /query /tn "<name>" /fo list /v | grep -iE "Task To Run|Repeat|Run As User|Schedule Type"
schtasks /query /fo table /v | grep -i "wscript"                     # any script-host wrappers left
```

Read the action string, not the task name. A task called "X Mirror" with action `wscript.exe C:\...\x_hidden.vbs` is really "a script host that runs a wrapper that runs the job" - three things that can each break, only one of which reports anything.

## 2. Why VBScript wrappers are now the wrong answer

Windows 11 logs `VBScriptDeprecationAlert` (Application log, provider `VBScriptDeprecationAlert`) every time `wscript.exe`/`cscript.exe` runs a script. To the user that is an error popup on a 15-minute cadence, and it looks exactly like the console flash the wrapper was installed to prevent.

Check it, do not assume:

```
Get-WinEvent -FilterHashtable @{LogName='Application'; ProviderName='VBScriptDeprecationAlert'; StartTime=(Get-Date).AddMinutes(-45)}
```

Correlate the count with the task cadence: several alerts spaced by the task's repeat interval means the wrapper is the popup.

Also treat the `.vbs` as a failure surface in its own right - it typically hardcodes an interpreter path, and a path that exists but lacks the job's packages fails silently at 03:00 with no log.

## 3. The replacement: pythonw + one dispatcher

`pythonw.exe` is the GUI-subsystem build of CPython: the process starts with no console window, no `conhost.exe`, no flash. Run a small dispatcher script under it:

```
<...>\pythonw.exe C:\path\tools\run_hidden.py --task <short-name>
```

Rules that make this work:

- **Keep argv in the script, not in the task action.** `schtasks /change /tr` rejects anything over 261 characters. A short `--task name` is the only form that survives a long interpreter path plus arguments.
- **Give each task a log.** The dispatcher appends `start:` / child output / `exit=N` to a per-task log. This replaces what the `.cmd` + `.vbs` pair used to provide and is what makes an unattended job diagnosable after the fact.
- **Check every executable path before spawning.** A `MISSING:` line plus `exit=127` in the log beats a silent no-op.
- **Cap the run.** A 30-minute timeout plus `exit=124` stops one wedged run from wedging the schedule.

Copy `templates/run_hidden.py` and edit its `TASKS` map. Migrate a task in place:

```
schtasks /change /tn "<task>" /tr "\"<pythonw.exe>\" \"C:\path\tools\run_hidden.py\" --task <name>"
```

Changing the action of a task you own does not need elevation. Creating a new task as the logged-in user usually does not either; a task that needs `RunLevel=Highest` does, and `hermes gateway install` on this machine falls back to a Startup-folder item when UAC is declined.

Then delete the `.vbs` files. Leaving them implies a fallback path that no task uses.

## 4. Login autostart: a shortcut, not a script

The Startup folder (`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup`) runs whatever is in it. A `.vbs` there hits the deprecation alert at every login. A `.lnk` to a GUI-subsystem binary does not need any script host at all:

```powershell
$s = (New-Object -ComObject WScript.Shell).CreateShortcut("$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Startup\<Name>.lnk")
$s.TargetPath = "C:\...\Scripts\pythonw.exe"
$s.Arguments = '"C:\path\tools\supervisor.py"'
$s.WorkingDirectory = "C:\path"
$s.WindowStyle = 7   # minimised
$s.Save()
$s.TargetPath; $s.Arguments; Test-Path $s.TargetPath
```

Verify by firing it the way Explorer does - `Start-Process <path>.lnk` - not with `cmd /c start`, which opens an interactive `cmd` instead. Then check the process appeared under the name you launched it as.

## 5. External supervision for an always-on process

A login item starts a process once; it does not bring it back. When the platform has no service manager (Windows without an elevated scheduled task), the external supervisor is the mechanism:

- Loop every 20-30s, read the pidfile, and ask the kernel whether that PID is alive. On Windows: `ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)` then `GetExitCodeProcess` == `259` (STILL_ACTIVE). `os.kill(pid, 0)` is not a reliable liveness probe here.
- Spawn with `DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP` and redirect the child's stdout/stderr to a service log, so the supervisor can die without taking the process with it.
- Single instance via a supervisor pidfile; a second copy must exit silently rather than double-start.
- Restart-storm guard: n starts inside a window, then a cooldown. A broken install otherwise spins forever and the log becomes unreadable.
- Disable any idle-exit on the supervised process itself (`gateway.unmanaged_idle_exit_seconds: 0` and no `--idle-exit`), or it will exit for being idle and look like a crash loop.

## 6. Proving the restart path without killing the live process

You cannot test "kill it and watch it come back" on the process that routes your own session. Prove the chain on a sandbox instead:

1. Make a temp home with a `gateway.pid` (or equivalent) containing a dead PID.
2. Point the supervisor's env at it: `HERMES_HOME=<temp>`, a decoy `MITRA_GATEWAY_PYTHON`, a decoy profile.
3. Run the supervisor for one cycle and read its log: it must print `pid <n> gone - restarting`, spawn detached, and log the child PID.
4. The child's failure under the decoy interpreter is fine - what is being proven is detect → spawn → log, not the payload.

Then state plainly that the live kill is the one step left, and treat it as the last action of a turn.

## 7. Verification block to close on

```
schtasks /query /tn "<task>" /fo list /v | grep -i "Task To Run"   # no wscript in any action
schtasks /run  /tn "<task>"                                       # fire through the scheduler
tail -3 <task log>                                               # start: ... exit=0
Get-Process wscript -ErrorAction SilentlyContinue                # 0 processes
Get-WinEvent ... ProviderName='VBScriptDeprecationAlert' ...      # 0 new events
```

Report the exit codes you actually read, per task. "Migrated" without an exit code is a claim, not a result.
