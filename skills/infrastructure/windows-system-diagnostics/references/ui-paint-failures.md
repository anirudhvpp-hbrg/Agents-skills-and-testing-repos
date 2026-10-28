# UI paint failures: black desktop, dead taskbar, unresponsive shell

## Symptom to cause

| What the user sees | Most likely cause | First check |
|---|---|---|
| Whole desktop one flat colour, no icons, no wallpaper | Shell failed to paint after a hang/restart | `Get-Process explorer` start time vs Application Hang 1002 |
| Desktop black, icons visible | Wallpaper path dead, or background colour set to black | `HKCU:\Control Panel\Desktop\Wallpaper` + `Test-Path`, `HKCU:\Control Panel\Colors\Background` |
| Taskbar black, no icons, in a capture | Capture artefact, not a fault | `PrintWindow` on `Shell_TrayWnd` |
| Windows paint black/blank, apps stop responding | Commit exhaustion | Resource-Exhaustion-Detector event 2004 |
| Start menu black | Dark theme over a black wallpaper | `AppsUseLightTheme` |

## Prove what is on screen

Full screen:

```powershell
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
$b=[System.Windows.Forms.SystemInformation]::VirtualScreen
$bmp=New-Object System.Drawing.Bitmap $b.Width,$b.Height
$g=[System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen($b.X,$b.Y,0,0,$bmp.Size)
$bmp.Save((Join-Path $env:TEMP 'screen.png'),[System.Drawing.Imaging.ImageFormat]::Png)
```

Desktop (windows minimised), then restore:

```powershell
Add-Type @'
using System; using System.Runtime.InteropServices;
public class K { [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint f, UIntPtr e);
 public static void WinD(){ keybd_event(0x5B,0,0,UIntPtr.Zero); keybd_event(0x44,0,0,UIntPtr.Zero);
   keybd_event(0x44,0,2,UIntPtr.Zero); keybd_event(0x5B,0,2,UIntPtr.Zero); } }
'@
[K]::WinD(); Start-Sleep -Seconds 2; # capture here
[K]::WinD(); Start-Sleep -Seconds 2; # capture again to confirm windows returned
```

Assert with a colour histogram rather than an impression: a desktop that is 100 percent one colour did not paint. A real wallpaper render shows black, white and antialiasing tones.

Taskbar truth check - what the bar itself renders, independent of the screen capture:

```powershell
Add-Type @'
using System; using System.Runtime.InteropServices;
public class PW { [DllImport("user32.dll")] public static extern IntPtr FindWindow(string c, string n);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
 public struct RECT { public int L,T,R,B; } }
'@
```

`PrintWindow(hwnd, hdc, 2)` on `Shell_TrayWnd` returns the Start button, pinned apps and tray. If they render there but not in the screen capture, the taskbar is fine.

## Repaint the shell

```powershell
Stop-Process -Name explorer -Force
Start-Sleep -Seconds 4
Start-Process explorer.exe
```

Confirm it came back (`Get-Process explorer`) and re-capture the desktop. Other applications are not children that die with explorer, and an open terminal session keeps running - tell the user that before you do it. Note the pid before and after in the report.

## Restore a wallpaper safely

1. Copy or composite the asset outside any synced folder, e.g. `%USERPROFILE%\Documents\MitraData\MitraHermesAgent\assets\<name>.png`, at the current screen resolution in plain RGB. Windows flattens transparency unpredictably (a white-on-transparent logo can come out as a blank white desktop), so composite onto the intended background yourself.
2. Apply:

```python
import ctypes
SPI_SETDESKWALLPAPER = 0x0014
ok = ctypes.windll.user32.SystemParametersInfoW(SPI_SETDESKWALLPAPER, 0, path, 0x01 | 0x02)
```

3. Verify: `HKCU:\Control Panel\Desktop\Wallpaper` equals the new path, and `%APPDATA%\Microsoft\Windows\Themes\TranscodedWallpaper` has a fresh mtime, the screen dimensions and a plausible size. Open the transcoded file - it is a plain image and is exactly what Windows will paint.
4. Setting the path does not force a repaint when the shell is wedged. Restart explorer, then capture the desktop again.
