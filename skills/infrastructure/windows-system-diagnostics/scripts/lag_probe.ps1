<#
  lag_probe.ps1 - read-only "why is this machine slow" probe.

  Prints six sections that map to the ladder in SKILL.md > Lag and responsiveness:
  pressure, throttle, queues, CPU attribution, UI-thread latency, shell churn.

  Run:  powershell -NoProfile -ExecutionPolicy Bypass -File lag_probe.ps1
  Nothing is written, stopped or reconfigured. Take it twice, 30 s or more apart.
#>
$ErrorActionPreference = 'SilentlyContinue'

Add-Type @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class LagProbe {
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Auto)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Auto)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr h, uint msg, IntPtr w, IntPtr l, uint flags, uint timeout, out IntPtr res);
  [DllImport("user32.dll")] public static extern uint GetGuiResources(IntPtr proc, uint flags);
  [DllImport("kernel32.dll")] public static extern IntPtr OpenProcess(uint access, bool inherit, int pid);
  [DllImport("kernel32.dll")] public static extern bool CloseHandle(IntPtr h);
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  public static List<IntPtr> Wins = new List<IntPtr>();
  public static bool Collect(IntPtr h, IntPtr l) { if (IsWindowVisible(h)) Wins.Add(h); return true; }
}
"@

function Section($t) { ""; "=== $t ===" }
$cores = [Environment]::ProcessorCount

Section "PRESSURE (commit is the number, not free RAM)"
$os = Get-CimInstance Win32_OperatingSystem
$phys = [math]::Round($os.TotalVisibleMemorySize / 1KB, 0)
$limit = [math]::Round($os.TotalVirtualMemorySize / 1KB, 0)
$used = $limit - [math]::Round($os.FreeVirtualMemory / 1KB, 0)
"physical MB      : {0:N0}" -f $phys
"commit used MB   : {0:N0} of {1:N0} ({2:N0}%)" -f $used, $limit, (100 * $used / $limit)
"commit > physical: {0}   (true = paging under new allocations)" -f ($used -gt $phys)
"available MB     : {0:N0}" -f [math]::Round($os.FreePhysicalMemory / 1KB, 0)
$pool = Get-Counter '\Memory\Pool Paged Bytes', '\Memory\Pool Nonpaged Bytes', '\Memory\Standby Cache Normal Priority Bytes' -ErrorAction SilentlyContinue
$pool.CounterSamples | ForEach-Object { "{0,-34} {1,8:N0} MB" -f (($_.Path -split '\\')[-1]), ($_.CookedValue / 1MB) }
"(paged and nonpaged pool near 1 GB each = kernel leak signature)"

Section "THROTTLE (above 100 = turbo, sustained below 100 = power/thermal limit)"
$s = Get-Counter '\Processor Information(_Total)\% Processor Performance', '\Processor Information(_Total)\% Processor Time', '\Processor Information(_Total)\% DPC Time', '\Processor Information(_Total)\% Interrupt Time' -SampleInterval 1 -MaxSamples 4 -ErrorAction SilentlyContinue
foreach ($x in $s) {
  "{0}  {1}" -f $x.Timestamp.ToString('HH:mm:ss'), (($x.CounterSamples | ForEach-Object { '{0}={1:N1}' -f (($_.Path -split '\\')[-1]), $_.CookedValue }) -join '  ')
}

Section "QUEUES (0 with slow progress = waiting on something that is not the disk)"
$s = Get-Counter '\System\Processor Queue Length', '\PhysicalDisk(_Total)\Current Disk Queue Length', '\PhysicalDisk(_Total)\Avg. Disk sec/Transfer' -SampleInterval 1 -MaxSamples 3 -ErrorAction SilentlyContinue
foreach ($x in $s) {
  "{0}  {1}" -f $x.Timestamp.ToString('HH:mm:ss'), (($x.CounterSamples | ForEach-Object { '{0}={1:N2}' -f (($_.Path -split '\\')[-1]), $_.CookedValue }) -join '  ')
}

Section "CPU ATTRIBUTION (delta over 8 s, logical processors = $cores)"
$before = @{}
Get-Process | ForEach-Object { $before[$_.Id] = $_.TotalProcessorTime.TotalMilliseconds }
Start-Sleep -Seconds 8
$rows = foreach ($p in Get-Process) {
  if ($before.ContainsKey($p.Id)) {
    $ms = $p.TotalProcessorTime.TotalMilliseconds - $before[$p.Id]
    if ($ms -gt 40) {
      [pscustomobject]@{
        pct_all_cores = [math]::Round(($ms / 10000.0) / $cores * 100, 2)
        pct_one_core = [math]::Round($ms / 10000.0, 1)
        pid = $p.Id
        proc = $p.ProcessName
      }
    }
  }
}
"sum of % of all cores: {0:N1}" -f (($rows | Measure-Object -Property pct_all_cores -Sum).Sum)
$rows | Sort-Object -Descending pct_all_cores | Select-Object -First 12 | Format-Table -AutoSize | Out-String -Width 120

Section "UI THREAD LATENCY (time to answer WM_NULL; healthy <1 ms)"
[LagProbe]::Wins.Clear()
[void][LagProbe]::EnumWindows([LagProbe+EnumProc] { param($h, $l) [LagProbe]::Collect($h, $l) }, [IntPtr]::Zero)
$probes = foreach ($h in [LagProbe]::Wins) {
  $owner = 0
  [void][LagProbe]::GetWindowThreadProcessId($h, [ref]$owner)
  $proc = Get-Process -Id $owner -ErrorAction SilentlyContinue
  if (-not $proc) { continue }
  $cls = New-Object System.Text.StringBuilder 128
  [void][LagProbe]::GetClassName($h, $cls, 128)
  $txt = New-Object System.Text.StringBuilder 160
  [void][LagProbe]::GetWindowText($h, $txt, 160)
  $times = @()
  for ($i = 0; $i -lt 3; $i++) {
    $res = [IntPtr]::Zero
    $sw = [Diagnostics.Stopwatch]::StartNew()
    [void][LagProbe]::SendMessageTimeout($h, 0x0000, [IntPtr]::Zero, [IntPtr]::Zero, 2, 5000, [ref]$res)
    $sw.Stop()
    $times += $sw.Elapsed.TotalMilliseconds
  }
  [pscustomobject]@{
    avg_ms = [math]::Round(($times | Measure-Object -Average).Average, 1)
    max_ms = [math]::Round(($times | Measure-Object -Maximum).Maximum, 1)
    proc = $proc.ProcessName
    pid = $owner
    winclass = $cls.ToString()
    title = $txt.ToString()
  }
}
$probes | Sort-Object -Descending avg_ms | Select-Object -First 12 | Format-Table -AutoSize | Out-String -Width 160

Section "SHELL CHURN (baseline: a few thousand handles, ~120 threads)"
$e = Get-Process explorer -ErrorAction SilentlyContinue
if ($e) {
  $h1 = $e.HandleCount
  $c1 = $e.TotalProcessorTime.TotalMilliseconds
  $io = Get-Counter '\Process(explorer)\IO Read Operations/sec' -SampleInterval 1 -MaxSamples 2 -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 3
  $e.Refresh()
  "handles {0} (delta {1} in 3 s)" -f $e.HandleCount, ($e.HandleCount - $h1)
  "threads {0}" -f $e.Threads.Count
  "cpu     {0:N0} ms in 3 s = {1:N0}% of one core" -f ($e.TotalProcessorTime.TotalMilliseconds - $c1), (($e.TotalProcessorTime.TotalMilliseconds - $c1) / 30)
  $io.CounterSamples | ForEach-Object { "io read ops/sec {0:N0}" -f $_.CookedValue }
  $hp = [LagProbe]::OpenProcess(0x0400, $false, $e.Id)
  if ($hp -ne [IntPtr]::Zero) {
    "GDI objects  {0}" -f [LagProbe]::GetGuiResources($hp, 0)
    "USER objects {0}" -f [LagProbe]::GetGuiResources($hp, 1)
    [void][LagProbe]::CloseHandle($hp)
  }
} else {
  "explorer.exe not running - the shell is down, not slow."
}
""
"Take this twice, 30 s or more apart: load spikes in this class are episodic."
