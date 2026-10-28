# Watch for VISIBLE console windows across scheduled-task boundaries.
#
# Usage:  powershell -NoProfile -ExecutionPolicy Bypass -File watch-console-spawns.ps1 -Minutes 16 -TaskName "MITRA Brain MD Mirror"
#
# Prints one line per visible console window found among console-class processes. The user's own
# terminal (Windows Terminal / OpenConsole) will appear - that is the control, not a finding.
# Ends with the task's Last Run / Last Result / Next Run so the firing can be confirmed.

param(
    [int]$Minutes = 16,
    [string]$TaskName = 'MITRA Brain MD Mirror'
)

Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);'

$end = (Get-Date).AddMinutes($Minutes)
Get-Date -Format 'watch start HH:mm:ss'

while ((Get-Date) -lt $end) {
    Get-Process | Where-Object {
        $_.MainWindowHandle -ne 0 -and $_.ProcessName -match 'cmd|conhost|wscript|cscript|python|WindowsTerminal|OpenConsole'
    } | ForEach-Object {
        if ([W.U]::IsWindowVisible($_.MainWindowHandle)) {
            '{0} VISIBLE CONSOLE {1} pid={2} title=[{3}]' -f (Get-Date -Format 'HH:mm:ss'), $_.ProcessName, $_.Id, $_.MainWindowTitle
        }
    }
    # Process creation at the boundary: what fired, and whether it owned a console.
    # A fixed task shows a wscript.exe that owns no window; the broken shape shows cmd.exe plus a
    # conhost.exe born in the same second.
    Get-CimInstance Win32_Process -Filter "name='cmd.exe' or name='conhost.exe' or name='wscript.exe' or name='cscript.exe'" |
        Where-Object { $_.CreationDate -gt (Get-Date).AddSeconds(-6) } |
        ForEach-Object { '{0} SPAWN {1} pid={2} ppid={3} {4}' -f (Get-Date -Format 'HH:mm:ss'), $_.Name, $_.ProcessId, $_.ParentProcessId, $_.CommandLine }

    Start-Sleep -Seconds 3
}

'watch end'
if ($TaskName) {
    schtasks /query /tn $TaskName /fo LIST /v | Select-String -Pattern 'Last Run|Last Result|Next Run|Scheduled Task State'
    'Expect Last Result 0 plus a new line in the job log at the boundary. A Last Run still showing the previous firing a few seconds past the boundary is a query racing the engine - wait for the next boundary before declaring failure.'
}
