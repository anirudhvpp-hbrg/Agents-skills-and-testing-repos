---
name: windows-system-diagnostics
description: Use when Windows looks broken or lags, or consoles pop up.
version: 1.3.0
author: Mitra Hermes
license: Proprietary
metadata:
  hermes:
    tags: [windows, diagnostics, ui, memory-pressure, troubleshooting]
    related_skills: [dropbox-maintenance, computer-use]
---

# Windows system diagnostics

Triage a Windows machine that "looks broken" from the CLI, using evidence instead of guesses, and separate the cosmetic fault the user sees from the cause the machine produced.

## When to Use

- The desktop, Start menu or taskbar is black, blank or missing icons.
- The shell froze, restarted itself, or lost its wallpaper.
- Applications hang, window contents go black, or the machine "dies" for no stated reason.
- A second screen or external monitor is not detected, or a display the machine used to see has vanished from the desktop (see `references/display-and-monitors.md`).
- Blank/black console windows keep flashing open on a schedule and the user wants them stopped (see `references/rogue-console-windows.md`).
- A Linux subsystem app (Kali, Ubuntu, Debian) installs but will not run, or closes within seconds of launching, or `wsl -l -v` reports no installed distributions - split registration from runtime before touching the app (see `references/wsl-distro-startup.md`).
- A scheduled task or login item that must keep running unattended - including "keep the bot/gateway always up" - and the wrapper or interpreter behind it needs checking or replacing (see `references/windows-tasks-and-autostart.md`).
- The machine "feels slow" or "has a lag", or one app's windows answer late - run the responsiveness ladder in `## Lag and responsiveness` before proposing any cause (`scripts/lag_probe.ps1` collects it in one pass).
- The user asks what happened to their machine and wants it checked, not theorised about.
- Not for display faults that persist into BIOS/POST (no splash, no BIOS screen on the external panel) or a machine that will not boot - those are hardware, not Windows. A monitor Windows cannot see while the panel still works is in scope.

## Always-on rules

- Answer first: what happened, what you changed, what is still blocked. Conclusion, then the evidence, then the open risks.
- A successful API call is not a fixed screen. Anything that changes the rendered UI is fixed only when you have captured the screen again and looked at it. `SystemParametersInfoW` returning 1 means Windows accepted the path, not that the desktop repainted.
- Never diagnose a UI fault from a GDI screen capture alone. `CopyFromScreen` misses hardware-composited surfaces - taskbar icons, tray, clock - and renders them as black. Confirm with `PrintWindow` on the target window before telling the user something is broken (see `references/ui-paint-failures.md`).
- Check elevation early: `([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrator')`. Services, BitLocker and SYSTEM processes refuse a non-elevated session; offer the elevated one-liner rather than looping on access-denied.
- Separate the two answers: the cosmetic fault (what the user sees) and the underlying cause (why the machine did it). Fix both, report both.
- Never store a machine-referenced path inside a synced folder. Anything Windows holds by absolute path - wallpaper, shortcuts, IDE config - breaks silently when Dropbox or OneDrive reorganises a folder. Copy the asset to `%USERPROFILE%\Documents\MitraData\MitraHermesAgent\assets\` and point at the copy.
- Read-only probes first, repairs second, and state which repairs you ran and what they touched.
- A recurring stray window is a spawner, not a symptom: find the process that creates it and the mechanism it was launched by, then stop it at the mechanism. Killing the window or the process leaves it recurring.
- Check the estate's own scheduled tasks first for stray windows. Tasks created for the user's own maintenance are the usual source, and a task whose command no longer exists still flashes a console every time it fires.
- Report what you did not check. An unverified subsystem (BitLocker, disk health) is listed as open, never quietly dropped.
- Infrastructure work is closed only when a command's output proves it, not when the change is made. "It should now start at login" is not a result; "fired the login shortcut cold, a new supervisor came up at 20:39:37 and found the live gateway" is.
- Never end a fix by queueing an offer for the thing you were asked to fix ("say the word and I'll remove it / migrate it / test it"). Either close it in this pass, or name the single blocking step and why it cannot be closed yet. A reply that lists finished work next to open offers reads as "nothing is resolved" even when half of it landed.
- When part of a task must destroy the session you are replying from (killing the gateway that routes your own chat, restarting the shell), do everything else first, prove the part that can be proven with a sandboxed stand-in, and state the one live step as the single remaining action.
- A slowness complaint is a measurement request, not a verdict on the machine. Establish which layer is late before naming a cause: the shell answering a window message, one application's own thread, the network, the disk, or the agent's turn latency. These need different instruments, and answering with the one you happened to have produces a confident wrong answer. Default order is machine-interactive first, agent-turn last, because the machine's numbers either exonerate it or point at the guilty process.
- Never present a single sample as the cause. Load spikes on this class of fault are episodic - two readings five minutes apart can read 150% of a core and 0%. Sample twice, at least 30 s apart, and report the range and the interval it held. On a loaded desktop that is not enough for an episodic lag: take about twenty samples on a 4 s interval, because a probe that lands between bursts reports a healthy machine (0.1-7 ms window latency, idle disk) and that single reading becomes the wrong answer confidently delivered. Quote min, median and max, and say plainly that the lag is bursty when that is what the spread shows.

## Procedure

1. Snapshot the machine (one call): time, boot time, shell processes alive and responding.

```powershell
(Get-CimInstance Win32_OperatingSystem).LastBootUpTime
Get-Process explorer,dwm,winlogon,csrss,ShellExperienceHost,StartMenuExperienceHost,SearchHost,TextInputHost |
  Select-Object Name,Id,Responding | Format-Table -AutoSize
```

A dead shell is `explorer` absent or `Responding=False`. A live-but-broken shell is `Responding=True` with nothing painting - the harder case, and it needs a repaint, not a diagnosis of the process.

2. Capture what the screen actually shows, then the desktop itself, then put the windows back. Recipes and the colour-histogram assertion are in `references/ui-paint-failures.md`.

3. Read personalisation state: wallpaper path and whether the file still exists, wallpaper style, background colour, theme keys. A missing wallpaper file plus `Background = 0 0 0` produces a flat black desktop by design.

4. Read pressure: free physical memory, commit used versus limit, pagefile, top processes by commit. Low free RAM is laggy; commit near the limit is *broken*. See `references/memory-and-hang-triage.md`.

5. Read the OS's own verdict: System log for Resource-Exhaustion-Detector (event 2004), Kernel-Power, BitLocker-Driver; Application log for Hang (1002) and Error (1000) with process names. Correlate the timestamps with when the user says it went black.

6. Repaint before reconfiguring. A shell that hung and restarted leaves the desktop painting one flat colour with no icons; restarting `explorer.exe` rebuilds it. Other applications and an existing terminal session survive an explorer restart - say so when you do it.

7. Repair paths and config, then verify by re-reading the rendered artefact: the transcoded wallpaper file, a `PrintWindow` capture, a fresh screenshot.

8. For stray windows: enumerate tasks with their hidden flag and action, correlate the task's next-run boundary with a live process-creation observation, then re-point the task's action at a no-console launcher (`pythonw.exe` + dispatcher) and run it through Task Scheduler to confirm no console and a real exit code. Full procedure, migration steps, the autostart shortcut recipe and the verification queries are in `references/windows-tasks-and-autostart.md`; the dispatcher to copy is `templates/run_hidden.py`; the spawn watcher is `scripts/watch-console-spawns.ps1`.

9. Report: what happened, what changed (old value to new value), what you verified and with which artefact, what still needs the user's hand.

## WSL distros that will not start

A distro that never registered is the common case, and it is invisible from the app: the Store package is installed, the launcher exits in about three seconds, and `wsl -l -v` has nothing to list. Decide with two read-only probes - the `Lxss` registry key (one subkey per registered distro; `InstallStatus` alone means zero) and the package's `LocalState`/`ext4.vhdx` (absent means the rootfs was never unpacked) - then get the launcher's own error by redirecting it through cmd to a file, because an AppX alias drops stdout when called from bash. `0x80370114` with `VirtualMachinePlatform` reading enabled, no `vmcompute` service and `RebootPending` true is one condition: the feature is staged for a reboot. Reboot, then register and verify with `wsl -d <distro> -- uname -r` rather than by the app drawing a window. Full probe ladder, error-code table, non-elevated feature query and repair order: `references/wsl-distro-startup.md`.

## Displays and monitors

A monitor the user cannot see is a question about what reached the GPU, not about a Windows setting, and one probe decides the branch: `Get-PnpDevice -Class Monitor`. Present-but-not-in-the-desktop is a display-mode fault (fix in Settings); `CM_PROB_PHANTOM` / Code 45 means the EDID never arrived, so the cause is the cable, the monitor's input selection, an adapter, the port, or the GPU driving that port. A monitor that is plugged in but switched off in Display settings still enumerates in PnP, which is what makes Code 45 decisive. Read last arrival/removal timestamps for the monitor *and* the dGPU node, and check for 4101/WHEA before calling a phantom dGPU a fault - on an Optimus laptop it power-gates off while idle and arrives/removes around boot. Once a cable is in and nothing has enumerated, the repair is an elevated `pnputil /scan-devices` through a hidden helper - the dGPU re-arrives and the monitor follows it - not another round of physical tests for the user to run; prove the result with a DisplayConfig dump, because device status is not desktop topology. `scripts/rescan-displays.cmd` is that repair pass, packaged for the user to re-run. Probe ladder, repair steps, interpretation table and pitfalls: `references/display-and-monitors.md`.

## Lag and responsiveness

Six probes, cheapest and most decisive first. `scripts/lag_probe.ps1` runs all of them read-only and prints them as sections; read the ladder below to interpret.

1. **Does the UI answer?** Send `WM_NULL` with `SendMessageTimeout(..., SMTO_ABORTIFHUNG, 5000)` to every visible top-level window and time it. This measures the latency the user actually feels; utilisation cannot see a blocked thread. Healthy is <1 ms; an average above ~50 ms or a max above ~400 ms on one window means that window's thread is the stall. Compare across apps before blaming the desktop - if every app answers in 0.1 ms, the compositor is fine and the lateness is inside the app the user is typing into.
2. **Who burns the CPU?** Take `TotalProcessorTime` deltas per process over ~10 s and divide by `[Environment]::ProcessorCount` (logical processors: 20 on a 14-core/20-thread laptop, not 14). Per-process counters from `Get-Counter` are averaged and hide bursts; deltas do not.
3. **Stall or loop?** `\PhysicalDisk(*)\Current Disk Queue Length`, `Avg. Disk sec/Transfer`, `\System\Processor Queue Length`, `% DPC Time`, `% Interrupt Time`. Queue length 0 with slow progress means the work is waiting on something that is not the disk - a remote fetch or per-file overhead - so more threads or a disk swap will not help.
4. **Pressure.** Commit used against commit limit from `Win32_OperatingSystem` (`TotalVirtualMemorySize - FreeVirtualMemory`), not free RAM alone. Commit above physical RAM means paging under every new allocation. `Pool Paged Bytes` and `Pool Nonpaged Bytes` around 1 GB each is a kernel-side leak signature; a few hundred MB is normal. Pair that with `\Memory\Page Reads/sec`, `\Memory\Page Writes/sec` and `\Memory\Standby Cache Normal Priority Bytes` before naming a cause: **reads high with writes at zero means the file cache is being refilled, not that anonymous memory is being swapped out.** The resident working sets have eaten the cache, so every DLL, config and log read goes to disk, and standby cache sitting at a few hundred MB on a 16 GB box (it normally holds several GB) is the same finding seen from the other side. Writes above zero is the different fault — real swapping — and it needs a different answer.
5. **Throttling.** `\Processor Information(_Total)\% Processor Performance`: above 100 is turbo in use, sustained below 100 is a power or thermal limit. `Win32_Processor.CurrentClockSpeed` reports the base clock and proves nothing either way.
6. **Is anything actually scanning?** If Defender reports `AMRunningMode = SxS Passive Mode`, a third-party AV is the registered engine - list `root/SecurityCenter2` `AntiVirusProduct` and its processes before concluding nothing is inspecting files or filtering the network.

Depth, baselines and the shell-churn signature: `references/lag-and-responsiveness.md`.

## Pitfalls

- Do not report a missing NVIDIA display driver because `nvlddmkm.sys` is absent from `C:\Windows\System32\drivers`. Current packages name the display INF `nvlt.inf` (catalog `nvlt.CAT`) and run in place from `DriverStore` under `PnpLockdown`. Prove the driver from the device's `DEVPKEY_Device_DriverInfPath` / `DEVPKEY_Device_DriverVersion` and the `nvlt.inf_amd64_*` folder. Likewise, never let a truncated vendor-prefix directory listing become a finding: `nvlt` sorts after `nvdimm`/`nvhda`, so a 20-line cut hides a present driver. Query the exact pattern you need.
- `HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Configuration` returns access-denied to an unelevated session; use PnP arrival/removal timestamps instead of the topology keys rather than escalating for a read-only question.
- A black band at the bottom of a capture is not a broken taskbar. Windows 11 draws the taskbar's icon surface in a composition layer GDI BitBlt does not see, while the bar's own background does get captured - so it reads as an empty strip. Capture the bar with `PrintWindow(hShellTrayWnd, hdc, 2)` before concluding anything.
- Window rects read from a DPI-unaware PowerShell process do not match capture pixel coordinates. Use rects for existence and relative size, never to compute where to crop an image. The same virtualization hits `[System.Windows.Forms.Screen]::AllScreens`, which reports 1536x864 for a 1920x1080 panel at 125% scaling - never quote its sizes as a display mode; read size and refresh from `QueryDisplayConfig`.
- Verify window classes before trusting them: `Progman` is the desktop, `WorkerW` is usually invisible, `Shell_TrayWnd` is the taskbar. Enumerate the parent's children instead of assuming a bar is empty.
- Desktop icons live at the redirected shell-folder path - `HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders\Desktop` - not `%USERPROFILE%\Desktop`. Check the registry value before reporting icons as deleted or missing.
- Dark mode (`AppsUseLightTheme = 0`) is a setting, not a fault. Do not change it while repairing a black screen; state that it was already set.
- `Win+D` toggles show-desktop; send it twice and capture after each send, otherwise you leave the user's windows minimised.
- Task Scheduler's `Hidden` setting is separate from the task's action: `InteractiveToken` plus a `.cmd`/`.exe` action with `Hidden=False` creates a real console window on the desktop, and a `cmd.exe`-hosted `.cmd` also spawns its own `conhost.exe`. Route the action through a GUI-subsystem interpreter instead - `pythonw.exe <dispatcher>.py --task <name>` - so no console is ever created. Do **not** reach for `wscript.exe` + a `.vbs` to hide a window: Windows 11 now logs `VBScriptDeprecationAlert` every time a script host runs, so the wrapper becomes the thing the user complains about, and the `.vbs` adds a second file that can silently point at a dead interpreter.
- A console-class child of a **console-less** parent is handed to Windows Terminal by DefTerm and paints a tab, even with `DETACHED_PROCESS`. Only `CREATE_NO_WINDOW` (0x08000000) stops it, and the window class is `PseudoConsoleWindow`, not `ConsoleWindowClass` - see `references/rogue-console-windows.md` §5a.
- `schtasks /change /tr` is capped at 261 characters and rejects longer actions outright. Put the argv inside a dispatcher script keyed by a short task name (`--task mirror`) instead of packing the full command line into the task action.
- A launcher and its child can look like two processes: a uv-venv `python.exe` re-execs the real interpreter with the same command line, and a `.lnk` to `pythonw.exe` stays `pythonw.exe`. When stopping one, match the process name you actually started (`pythonw.exe` for a login shortcut, not `python.exe`) and expect a pair - filtering on the wrong name matches nothing and the old instance keeps running, which silently defeats a restart-and-verify.
- A popup is a launch-mechanism fault, not a reason to stop the job. Fix the launch and leave the work running on its original schedule; disabling or deleting a maintenance task to silence its window removes the function the user asked for. Only disable a task when its command is also broken, and say so explicitly.
- A login item that launches a `.vbs`, `.cmd` or a bare interpreter is a single point of silent failure: it can point at an interpreter that exists but has none of the packages the job needs, and nothing reports it until someone runs the job by hand. Verify the login path by resolving its target and importing the job's real dependencies with that exact interpreter, then fire it cold.
- Before editing a component you believe you own, check its mtime and running command line. On a machine with more than one agent session, another session may have already extended that file (a supervisor, a guard, a scheduled task) - read the current content first and merge, never overwrite from memory.
- Fixing the spawn you know about is not fixing the rule. A hidden task that was already routed through a console-free launcher still pops windows the day a new script it calls spawns a child with a bare `subprocess.run` - that is exactly how `health_check.py` and `python_select.py` opened 31 Windows Terminal tabs in 90 s on 2026-10-21, from a task whose own launch was correct. Enforce the policy once, per process, instead of per call site: `C:\MITRA\tools\no_console.py` `harden()` patches `subprocess.Popen` so every spawn from a console-less process gets `CREATE_NO_WINDOW` (and is a no-op in an interactive console, so pty use is unaffected). Every script a task runs imports it, `zz_mitra_no_console.pth` in each guarded venv installs it even for `python -c`, and `tests/console_policy_test.py` (static scan + live probe) is run by the 30-minute health task so a new unflagged spawner is named within half an hour.
- Verify a no-popup fix by firing the real thing and watching the counter, not by reading the code: note `wc -l console_sentinel\violations.jsonl`, `schtasks /run /tn "<task>"`, wait for the task's own exit line in its log, then confirm the count is unchanged. A run that took 87 s and produced 31 violations before the fix produced 0 after it, on the same task, same interpreter.
- Owner rule: no program MITRA starts may open a terminal window. Prevention is in code (fork `agent/win_console_hide.install_subprocess_guard`, CREATE_NO_WINDOW in every spawn helper); detection is `C:\MITRA\tools\console_sentinel.py report` (violations = new console/PseudoConsole window whose owner's parent is not WindowsTerminal/explorer). Check the sentinel report before and after any Windows spawn change.
- A supervisor's liveness check must ask the gateway (`gateway.status.live_gateway_pid_for_home`), not read `gateway.pid`: a booting launcher overwrites the record with its own pid and exits, so a pid-file check restarts a healthy gateway every poll and each restart is a window.
- A PseudoConsoleWindow owned by a background process with a separate WT window titled with its interpreter path means a DefTerm handoff already happened; `ShowWindow(hwnd, SW_HIDE)` on that WT window removes it without killing the process.
- If the shell repaints but the wallpaper is still missing, the wallpaper was never the main fault - check whether the desktop was painting at all before you rebuilt the path.
- A probe that was interrupted may still be running. After a tool call is cut off mid-flight, look for its orphaned child (`Get-CimInstance Win32_Process` filtered on your own command line) and stop it before taking the next measurement: a recursive scan of a large or synced tree keeps the disk and the shell busy and quietly poisons the very numbers you are about to read. Say plainly that the call was interrupted and what you confirmed about its effects, instead of continuing as if it had completed.
- A busy `explorer.exe` is a suspect, not a finding. Baseline on this class of laptop is a few thousand handles and roughly 120 threads; 14k handles, 400+ threads, thousands of `IO Read Operations/sec` and 1-2 cores of CPU on an idle desktop is the shell churning, and it is worth chasing - but confirm it holds twice before naming it, and check what its tabs point at (large trees, and folders inside a sync root being written to, are the usual feeders).
- **An app that hangs on a file may be waiting on a cloud provider that has exited.** With Dropbox or OneDrive gone, every online-only file answers `WinError 404, the cloud file provider exited unexpectedly` on open, and the application in front of it looks frozen while CPU, disk and memory all read normal. Check `Get-Process Dropbox` before diagnosing memory: zero processes plus a dump under `%LOCALAPPDATA%\Dropbox\Crashpad\reports` is a crash, and restarting the client makes reads work again within about ninety seconds. A lag complaint that lands in the same evening as a sync-client crash has two candidate causes, and this one leaves no trace in the counters - say which one you tested.
- An app-launch timeout is not evidence of lag on Windows 11: `notepad.exe` and friends are packaged-app stubs that can run without ever exposing a window to a `Start-Process` handle, so a naive wait reads as a 10 s hang. Probe a classic Win32 window class, or wait on a window owned by the process tree rather than on `MainWindowHandle`.
- Inline PowerShell handed to bash gets mangled: `$_`, `$env:` and backslash regexes are eaten before the shell sees them, which turns a probe into screens of parser errors. Write the probe to a `.ps1` under the scratch dir and run it with `-File`; a literal `&` anywhere in a foreground command - even inside a quoted path - is refused as backgrounding, so it belongs in that file too.
- A single 16 GB DIMM (`Win32_PhysicalMemory` showing one `BANK` at 4800 MT/s) is single-channel: half the memory bandwidth of a dual-channel pair on a 20-thread CPU. With several agent sessions resident that is felt as general heaviness. Report it as a hardware ceiling and a possible upgrade, not as a fault to chase.
