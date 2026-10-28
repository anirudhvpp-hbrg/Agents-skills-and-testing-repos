# A WSL distro installs but will not run

A Store Linux distro (Kali, Ubuntu, Debian) that installs, launches for a couple of
seconds and closes, or a bare `wsl -l -v` answering "Windows Subsystem for Linux has
no installed distributions", is almost never a broken app. Split the question first:
**registration** (the distro was never unpacked into a filesystem) versus **runtime**
(it registered once and now fails to boot). Registration faults are the common case
and every probe below is read-only and non-elevated.

## 1. Is the app installed, and is a distro registered?

```bash
powershell.exe -NoProfile -Command "Get-AppxPackage *Kali* | fl Name,Version,Status,InstallLocation"
cd /c/Windows/System32 && ./wsl.exe -l -v | iconv -f UTF-16LE -t UTF-8 | tr -d '\r'
powershell.exe -NoProfile -Command "Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss' | % { $_.Name }"
```

- `wsl.exe` writes UTF-16. Piping it into `iconv -f UTF-16LE -t UTF-8` is required from
  git-bash; without it the output is spaced-out mojibake and reads like garbage rather
  than an answer. `wsl --version` answering with an empty string means you are talking
  to the inbox stub, not the Store WSL.
- One registry subkey per registered distro under `...\Lxss`. A single `InstallStatus`
  value and no distro key means **zero distros**; the value names the Windows feature
  WSL believes is still missing (`VirtualMachinePlatform` is the usual one).
- Store WSL 3.x lives at `C:\Program Files\WSL\wsl.exe` and reports a kernel version;
  `C:\Windows\System32\wsl.exe` is the inbox stub. Use the Store binary when you need
  authoritative version/kernel facts.

App installed plus no distro key means the launcher's registration step is failing and
nothing is there to boot. Confirm the rootfs never landed:

```bash
ls "/c/Users/<user>/AppData/Local/Packages/<DistroPkg>/LocalState"   # absent = never unpacked
find /c/Users/<user> -maxdepth 6 -iname 'ext4.vhdx'                    # absent = no disk
```

## 2. Get the real error out of the launcher

A distro app is an AppX execution alias: called from bash its stdout is dropped, so it
looks like it exits 0 silently. Redirect through cmd to a file and read that.

```bash
cd /c/Windows/System32 && cmd.exe /c "kali.exe install --root > C:\Users\<user>\Documents\MitraData\MitraHermesAgent\cache\scratch\kali.log 2>&1"
tr -d '\000' < "$HOME/Documents/MitraData/MitraHermesAgent/cache/scratch/kali.log"
```

Kali accepts `install --root` (registers as root, non-interactive) and
`config --default-user <user>` afterwards. Other distros register by launching the app
once and answering the username prompt.

Error codes and what they actually mean:

| Code | Meaning | Usual cause |
|---|---|---|
| `0x80370114` | required feature is not installed | VirtualMachinePlatform enabled but not applied (reboot pending), or the HCS binaries are missing |
| `0x80370102` | the virtual machine could not be started, hypervisor not installed | virtualization off in firmware, or the platform feature is off |
| `0x8007019e` | WSL optional component not enabled | Store WSL present, the subsystem handoff is not |

## 3. Feature and reboot state, without elevation

`Get-WindowsOptionalFeature` requires admin and fails with "the requested operation
requires elevation" - an empty result from it reads like "feature absent" and sends you
the wrong way. Use WMI instead:

```powershell
Get-CimInstance Win32_OptionalFeature -Filter "Name='VirtualMachinePlatform' OR Name='Microsoft-Windows-Subsystem-Linux'" |
  Select-Object Name,InstallState      # 1 = enabled, 2 = disabled, 3 = absent
Get-Service WslService,HvHost,vmcompute -ErrorAction SilentlyContinue
'CBS RebootPending: ' + (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending')
```

- `InstallState=1` **plus** `vmcompute` absent (no service, no
  `C:\Windows\System32\vmcompute.exe`) **plus** `RebootPending=True` is one state, not
  three faults: the feature is staged and waiting for a reboot to lay down the HCS
  binaries. WSL cannot start a VM until that reboot happens.
- CBS package `CurrentState` reads `0x60`/96 = Install Pending, `0x70`/112 = Installed.
  Check the versioned `*VirtualMachinePlatform*` package, not the FOD wrapper.
- `Win32_ComputerSystem.HypervisorPresent = True` proves a hypervisor is live.
  `Win32_Processor.VirtualizationFirmwareEnabled = False` beside it is normal when
  Hyper-V or VBS already owns the CPU - it is not evidence that virtualization is off.

## 4. Repair order

1. Reboot. A pending feature apply finishes on boot; nothing else helps until it does.
2. Only if it still fails: elevated once,
   `Enable-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform -All -NoRestart`,
   then reboot again.
3. Register: launch the distro app once, or `kali.exe install --root` from cmd.
4. Verify with `wsl -l -v` showing the distro (Running/Stopped) **and** a real command:
   `wsl -d kali-linux -- uname -r`. A distro app that opens a window is not proof.

## Pitfalls

- Do not reinstall the distro appx or the WSL MSI to fix a pending-feature failure. It
  re-earns the same error and leaves the machine with two pending installs.
- Do not judge by process lifetime. A packaged app creates an AppX container, then the
  container is destroyed about three seconds later - that is the launcher's failed
  registration, not a crash. The `Microsoft-Windows-AppModel-Runtime/Admin` log tells you
  it started and stopped; `LocalState` and `Lxss` tell you whether it registered.
- `\\wsl.localhost\<distro>` paths and the distro filesystem do not exist until
  registration completes, so path-routing probes cannot diagnose this. The fault is one
  layer earlier.
- Report the reboot as the blocker plainly. Registration cannot be closed from the
  session that a reboot will kill; finish every other probe first and name the single
  remaining step.
