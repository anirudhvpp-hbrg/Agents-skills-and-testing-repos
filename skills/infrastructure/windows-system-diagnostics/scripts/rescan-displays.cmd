@echo off
rem ===========================================================================
rem  Repair: an external screen that Windows cannot see.
rem
rem  Re-reads the PCI bus so a display GPU that powered itself off the bus
rem  (Windows shows it as Code 45, "not connected") comes back, which is what
rem  re-enables the HDMI/DP/USB-C outputs and makes the monitor enumerate.
rem  Without the GPU on the bus, a plugged-in monitor is invisible: there is no
rem  hot-plug detect to see it.
rem
rem  Self-elevates through UAC; needs no arguments; safe to run repeatedly.
rem  Print the state it reports and quote those lines as the verification.
rem ===========================================================================
setlocal

net session >nul 2>&1
if %errorlevel% neq 0 (
    powershell -NoProfile -WindowStyle Hidden -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo Rescanning PCI bus and display outputs...
pnputil /scan-devices
timeout /t 4 /nobreak >nul

echo.
echo --- graphics adapters ---
powershell -NoProfile -Command "Get-PnpDevice -Class Display | Select-Object Status,Problem,FriendlyName | Format-Table -AutoSize"
echo --- monitors ---
powershell -NoProfile -Command "Get-PnpDevice -Class Monitor | Select-Object Status,FriendlyName | Format-Table -AutoSize"
echo --- monitors with live EDID ---
powershell -NoProfile -Command "Get-CimInstance -Namespace root\wmi -ClassName WmiMonitorID -ErrorAction SilentlyContinue | ForEach-Object { $n = ($_.UserFriendlyName | Where-Object { $_ -ne 0 } | ForEach-Object { [char]$_ }) -join ''; Write-Output ($n + ' active=' + $_.Active) }"
echo --- desktops ---
powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Screen]::AllScreens | ForEach-Object { Write-Output ($_.DeviceName + '  primary=' + $_.Primary + '  ' + $_.Bounds) }"

echo.
echo Done. If an adapter still shows Unknown / Code 45, power-cycle instead:
echo   shut down, unplug the charger, hold the power button 30 seconds, boot.
echo.
pause
