# Memory pressure and hang triage

Near commit exhaustion Windows does not merely slow down: it fails to allocate drawing surfaces, so windows paint black or blank, applications hang, and the shell can die. Treat commit, not free RAM, as the signal that separates "laggy" from "broken".

## Numbers, in this order

```powershell
$os = Get-CimInstance Win32_OperatingSystem
'free physical {0:N0} MB / {1:N0} MB' -f ($os.FreePhysicalMemory/1KB), ($os.TotalVisibleMemorySize/1KB)
'commit {0:N0} MB / {1:N0} MB' -f (($os.TotalVirtualMemorySize-$os.FreeVirtualMemory)/1KB), ($os.TotalVirtualMemorySize/1KB)
Get-CimInstance Win32_PageFileUsage | Select-Object Name,AllocatedBaseSize,CurrentUsage,PeakUsage
```

Then rank by **commit**, not working set - a leak shows huge commit with a small resident set:

```powershell
Get-Process | Sort-Object PrivateMemorySize64 -Descending |
  Select-Object -First 12 Name,Id,@{n='CommitMB';e={[int]($_.PrivateMemorySize64/1MB)}},@{n='WS_MB';e={[int]($_.WorkingSet64/1MB)}}
```

Group multi-process apps before blaming a tab:

```powershell
Get-Process | Group-Object Name | ForEach-Object {
  [pscustomobject]@{Name=$_.Name; Count=$_.Count; MB=[int]((($_.Group | Measure-Object WorkingSet64 -Sum).Sum)/1MB)}
} | Sort-Object MB -Descending | Select-Object -First 15
```

Many chrome / msedgewebview2 / python / node instances are normal; the sum is what counts.

## Quote the OS's verdict

```powershell
Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2; StartTime=(Get-Date).AddHours(-48)} -MaxEvents 40 |
  ForEach-Object { '{0} | {1} | {2} | {3}' -f $_.TimeCreated,$_.Id,$_.ProviderName,(($_.Message -split [Environment]::NewLine)[0]) }
```

Provider `Microsoft-Windows-Resource-Exhaustion-Detector`, event 2004, "low virtual memory condition", names the top consumers in bytes. That line is the strongest evidence available for why a machine went black - put the numbers and timestamps in the report, tied to when the user says it broke. Its cadence (every few minutes, or once) also says whether the condition is ongoing.

Also worth reading in the same window: Application Hang 1002 (shell or browser), Application Error 1000 (which module faulted, and whether the faulting binary is a third-party app), Kernel-Power 109/577 (unexpected shutdown), BitLocker-Driver 24641 (key retrieval at boot - an open risk for the next reboot).

## Remediation ladder

1. Close or restart the largest consumer that can be safely restarted from the session.
2. Services that leak need elevation - `Restart-Service WSearch -Force` clears a runaway Windows Search indexer. Offer the command with an explicit "you will get a UAC prompt" note; do not attempt to bypass.
3. A pending reboot (updates installed but boot time older) explains residual paging backlog - recommend it after the service restart, not instead of it.
4. Report the numbers after the fix. "Freed X GB of commit" is verifiable; "should be faster now" is not.

## Elevation boundary

Non-elevated sessions get `Access is denied` for: stopping SYSTEM processes (`SearchIndexer`), `Restart-Service`, `Get-BitLockerVolume`, `manage-bde`. Probe once, then say plainly what needs admin and stop retrying.
