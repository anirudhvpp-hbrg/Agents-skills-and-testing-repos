# Displays: an external screen that is not detected

A user saying "the second screen is not being detected" is a question about what reached the GPU, not about a Windows setting. Read the PnP state first; it decides which of the four causes you are in before you touch anything.

## The decisive rule

A monitor that is plugged in but switched off in Display settings ("show only on 1", disabled adapter, duplicate/extend) **still enumerates in PnP**. So:

- Monitor present in `Get-PnpDevice -Class Monitor` but not on the desktop → a Windows/display-mode fault. Fix it in Display settings.
- Monitor shows `CM_PROB_PHANTOM` / Code 45 ("not connected to the computer") → the EDID never arrived. It is the cable, the monitor's input selection, the adapter/dock, the port, or the GPU that drives that port. Windows display settings cannot be the cause and are a waste of the user's time.

Say which of those two you are in before proposing a fix.

## Probe ladder (read-only, one batch)

Every PowerShell command runs through bash, so wrap it in **single** quotes — a double-quoted `$_` is expanded by bash into a path and PowerShell answers with a wall of cmdlet errors.

```bash
# 1. adapters actually on the bus
powershell -NoProfile -Command 'Get-CimInstance Win32_VideoController | Select-Object Name,Status,PNPDeviceID,DriverVersion | Format-List'

# 2. monitors with live EDID (Active=True is the ones Windows can drive now)
powershell -NoProfile -Command 'Get-CimInstance -Namespace root\wmi -ClassName WmiMonitorID | ForEach-Object { $n=($_.UserFriendlyName | Where-Object {$_ -ne 0} | ForEach-Object {[char]$_}) -join ""; "$n active=$($_.Active) $($_.InstanceName)" }'

# 3. every monitor node, including absent ones, with the problem code
powershell -NoProfile -Command 'Get-PnpDevice -Class Monitor | Select-Object Status,Problem,FriendlyName,InstanceId | Format-Table -AutoSize -Wrap'

# 4. when the machine last saw it — the single most useful timestamp
powershell -NoProfile -Command '$i="DISPLAY\ACR0E93\5&1F86A182&0&UID4354"; foreach($k in @("DEVPKEY_Device_LastArrivalDate","DEVPKEY_Device_LastRemovalDate","DEVPKEY_Device_InstallDate")){ "{0} = {1}" -f $k,(Get-PnpDeviceProperty -InstanceId $i -KeyName $k -ErrorAction SilentlyContinue).Data }'

# 5. the GPU class too — a phantom dGPU matters on Optimus laptops
powershell -NoProfile -Command 'Get-PnpDevice -Class Display | Select-Object Status,Problem,FriendlyName | Format-Table -AutoSize -Wrap'

# 6. crash or clean power-gate?
powershell -NoProfile -Command 'Get-WinEvent -FilterHashtable @{LogName="System"; StartTime=(Get-Date).AddDays(-3); Id=4101,4102,17,18,19,117,153} -ErrorAction SilentlyContinue | Select-Object -First 10 TimeCreated,ProviderName,Id'

# 7. the model, so port capability is not guessed
powershell -NoProfile -Command '(Get-CimInstance Win32_ComputerSystem).Model; (Get-CimInstance Win32_ComputerSystemProduct).Version'
```

The `InstanceId` for step 4 comes from step 3's output; keep the same node so arrival/removal refer to the one monitor the user means.

## Reading the result

| Evidence | Meaning |
|---|---|
| One monitor, Active=True, matching the internal panel | Only the laptop panel is on the bus. Nothing is presenting on any external port. |
| External monitor: `Unknown` / `CM_PROB_PHANTOM`, `Present=False` | Cached from a previous session. Last arrival timestamp is the real question: was that minutes ago or weeks ago? |
| A `Generic Monitor` sibling node with `DISPLAY\DEFAULT_MONITOR` | Placeholder node Windows keeps; not a device. Ignore it. |
| dGPU `CM_PROB_PHANTOM` | On an Advanced Optimus machine the dGPU can power-gate off when idle; **clean** removal right after boot with no 4101/WHEA in the log means power-gating, not a fault. It becomes the suspect only if it stays phantom after a cable is plugged. |
| 4101 / WHEA / `nvlddmkm` errors near the removal | A real display-driver reset or PCIe fault. Different repair path. |

Also rule out a software second screen before claiming hardware: `Get-AppxPackage | Where-Object { $_.Name -match 'spacedesk|Duet|Deskreen|SuperDisplay|Twomon|Splashtop' }`, because a tablet-as-monitor setup fails in exactly the same way and is fixed elsewhere.

## Pitfalls

- **Do not report a missing NVIDIA driver from `System32\drivers`.** On current packages the display INF is `nvlt.inf` (catalog `nvlt.CAT`) and the driver runs in place from `DriverStore` under `PnpLockdown`, so `nvlddmkm.sys` is legitimately absent from `C:\Windows\System32\drivers`. Prove the driver's real state from the device (`DEVPKEY_Device_DriverInfPath`, `DEVPKEY_Device_DriverVersion`) and `C:\Windows\System32\DriverStore\FileRepository\nvlt.inf_amd64_*`. Grepping or `Test-Path`-ing for `nvlddmkm.inf` is a false negative.
- **`HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers\Configuration` is access-denied to an unelevated session** (`ERROR: Access is denied`), so do not build the diagnosis on the topology keys. The PnP arrival/removal timestamps give the same answer without elevation.
- **A truncated directory listing manufactures findings.** A vendor-prefix listing cut at 20 lines stops alphabetically before `nvlt`, which is how a present driver looks missing. Query the exact pattern (`nvlddmkm.sys`, `nvlt.inf_amd64_*`) under `DriverStore\FileRepository` instead of the vendor prefix.
- **Do not assert which GPU drives HDMI on a model you have not checked.** On Optimus laptops it is commonly the dGPU, but label it inference unless the vendor spec or the machine's own output mapping proves it; the user acts on that claim when deciding whether to reseat a cable or reinstall a driver.
- **Plugging is the user's job; re-enumerating is yours.** Poll for arrival while they plug, then run the rescan below rather than handing back a menu of physical tests. A reply that ends with "now try the other port / try a TV" after the user has already plugged everything in reads as work not done, and is the correction you will get.
- **A phantom dGPU stops being "expected idle behaviour" the moment a cable is in and it stays phantom.** Power-gating is normal only while nothing is attached; if the GPU is still Code 45 with a monitor plugged into its port, that port is dead to Windows until something re-reads the bus. Do not close the diagnosis on "power-gating, therefore fine".

## Repair: elevated PCI rescan

When the dGPU has power-gated off the bus, `pnputil /scan-devices` is the repair, not a read-only probe: it re-reads PCI, the GPU re-arrives, and the monitor enumerates a few seconds behind it. It needs elevation and without it answers `Failed to scan for devices. Access is denied.` Run it through a hidden elevated helper - the estate's no-console rule applies, so nothing may paint but the UAC prompt - and read the outcome from a log the helper owns:

```bash
powershell -NoProfile -Command 'Start-Process -FilePath powershell.exe -Verb RunAs -WindowStyle Hidden -ArgumentList @("-NoProfile","-ExecutionPolicy","Bypass","-WindowStyle","Hidden","-File","C:\Users\<user>\Documents\MitraData\MitraHermesAgent\cache\scratch\display_fix.ps1"); "launch attempted"'
```

The helper writes `pnputil` output, the adapter and monitor tables, monitor IDs and the GPU arrival/removal stamps into one log at an absolute path; poll that log (it appears within ~15 s of the user accepting UAC) instead of re-running the launch. `scripts/rescan-displays.cmd` is the same pass packaged for a human to double-click.

Success looks like all of:

- both adapters `OK` / `CM_PROB_NONE` in `Get-PnpDevice -Class Display`;
- the monitor's `DEVPKEY_Device_LastArrivalDate` a few seconds AFTER the GPU's own arrival stamp - that ordering is the proof the outputs are wired to that adapter, so it replaces any inference from the vendor spec;
- `nvidia-smi --query-gpu=name,driver_version,pstate,temperature.gpu,memory.used --format=csv` returning the GPU (it answers "insufficient permissions" unelevated, so run it from the same helper);
- `DEVPKEY_Device_Parent` on each external monitor resolving to the GPU instance.

## Prove the topology with DisplayConfig, not device status

Device nodes say a sink exists; they say nothing about whether it is on the desktop, at what size or refresh. `QueryDisplayConfig` is ground truth and needs no elevation:

```powershell
powershell -NoProfile -Command '$q=@"
using System; using System.Runtime.InteropServices;
public class CCD {
 [DllImport("user32.dll")] public static extern int GetDisplayConfigBufferSizes(int f, out int np, out int nm);
 [DllImport("user32.dll")] public static extern int QueryDisplayConfig(int f, ref int np, [Out] P[] p, ref int nm, [Out] M[] m, IntPtr t);
 [StructLayout(LayoutKind.Sequential)] public struct LUID { public uint Low; public int High; }
 [StructLayout(LayoutKind.Sequential)] public struct SRC { public LUID adapterId; public uint id; public uint modeIdx; public uint statusFlags; }
 [StructLayout(LayoutKind.Sequential)] public struct TGT { public LUID adapterId; public uint id; public uint modeIdx; public uint outputTechnology; public uint rotation; public uint scaling; public uint hzNum; public uint hzDen; public uint scanLineOrdering; public int targetAvailable; public uint statusFlags; }
 [StructLayout(LayoutKind.Sequential)] public struct P { public SRC sourceInfo; public TGT targetInfo; public uint flags; }
 [StructLayout(LayoutKind.Sequential)] public struct PT { public int x; public int y; }
 [StructLayout(LayoutKind.Sequential)] public struct SM { public uint width; public uint height; public uint pixelFormat; public PT position; }
 [StructLayout(LayoutKind.Explicit, Size=64)] public struct M { [FieldOffset(0)] public int infoType; [FieldOffset(4)] public uint id; [FieldOffset(8)] public LUID adapterId; [FieldOffset(16)] public SM sourceMode; }
 public static string Dump() {
  int np, nm; GetDisplayConfigBufferSizes(2, out np, out nm);
  var p = new P[np]; var m = new M[nm];
  int r = QueryDisplayConfig(2, ref np, p, ref nm, m, IntPtr.Zero);
  var sb = new System.Text.StringBuilder();
  for (int i=0;i<np;i++) {
   var t = p[i].targetInfo; var s = m[p[i].sourceInfo.modeIdx].sourceMode;
   string tech = t.outputTechnology==0?"VGA":t.outputTechnology==5?"HDMI":t.outputTechnology==10?"DP_EXTERNAL":t.outputTechnology==11?"DP_EMBEDDED":t.outputTechnology==2147483648?"INTERNAL":("tech"+t.outputTechnology);
   sb.AppendLine("target="+t.id+" tech="+tech+" active="+(p[i].flags!=0)+" pos="+s.position.x+","+s.position.y+" size="+s.width+"x"+s.height+" hz="+(t.hzDen==0?0:t.hzNum/t.hzDen));
  }
  return r+"\n"+sb;
 }
}
"@; Add-Type -TypeDefinition $q -Language CSharp; [CCD]::Dump()'
```

Read it as one line per path: non-overlapping `pos=` means extended (mirrored paths share a position), `tech=` identifies the port family, and `size`/`hz` are the real mode. This is also how you prove "three active desktops" without a screenshot.

## Making it survive a reboot

A rescan repairs the current session; the same power-gate returns on the next boot. Offer these in order, and say which you ran:

1. **Full power cycle** - shut down, unplug the charger, hold power ~30 s, boot. Resets the EC state that is dropping the GPU. Free, no config change, and it is the one to try before anything heavier.
2. **NVIDIA display mode "NVIDIA GPU only"** (Advanced Optimus) keeps the GPU and its ports live permanently, at the cost of battery.
3. **A logon scheduled task** running `pnputil /scan-devices` so the machine repairs itself hands-off.

Before blaming hardware, compare the vendor "Platform Controllers and Framework" component version against the display driver version: that component drives Advanced Optimus power gating, and a version skew between them is a plausible mechanism for a GPU that drops right after boot. Leave the user a one-click repair (a self-elevating `.cmd` beside the diagnosis) rather than a paragraph of instructions.

## Answer shape for an "it is not detected" question

Verdict in sentence one ("Windows is not seeing a second display at all — nothing is reaching the port"), then the evidence as timestamps and problem codes, then the single physical step that discriminates, then coverage: what was read live, and what was not physically tested.
