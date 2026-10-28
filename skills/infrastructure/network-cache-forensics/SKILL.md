---
name: network-cache-forensics
description: Use when asked what was visited on the LAN or to log DNS.
---

# Network cache forensics (what was visited, by whom)

A router "cache" is rarely the answer. Order of work: Windows DNS cache, browser
history, live connections, then a real DNS sink if per-device history is the goal.

## 1. Router identity without credentials

`curl -s http://192.168.0.1/` returns the SPA shell. Read `<meta name="version">` and
`<meta name="ui-type">`. Brand and exact model come from the DOM of the login page after
JS renders (wait ~20 s, then read `document.body.innerText`); e.g. TP-Link Archer C6 v4.0
plus firmware and hardware version.

Do not attempt to log in. No credentials in chat. `browser_vault save_login` is refused in
CLI sessions (`prompt_unavailable`) - the user types the password into the open browser
window themselves, then you continue in that logged-in tab.

Home routers (TP-Link Archer C6 verified) have: a DHCP client list, a small System Log that
saves to file. They do NOT have a DNS cache viewer, per-client DNS log, syslog streaming,
NetFlow, or a mirror/SPAN port. Do not offer Kiwi/SolarWinds, NetFlow or Wireshark-on-a-switch
for home hardware - a normal switch delivers only the capturing host's own traffic.

## 2. Windows DNS cache: needs elevation, and fails silently without it

- `ipconfig /displaydns` -> "The requested operation requires elevation" (Win11 26300).
- `Get-DnsClientCache` -> returns **0 entries with no error**. Never read that as "empty cache".
- Elevated, windowless, to a file the normal session can read:

```
powershell -NoProfile -Command "Start-Process -FilePath powershell -Verb RunAs -WindowStyle Hidden -ArgumentList '-NoProfile','-Command','ipconfig /displaydns > \"C:\...\scratch\dnsdump.txt\"'"
```

The user must click UAC. Poll for the file; if it never appears, UAC was declined - say so.
`dnsdump.txt` is **UTF-16 LE**: `open(path, encoding='utf-16')`. Split records on `-{6,}` and
read `Record Name`, `A (Host) Record`, `CNAME Record`, `Time To Live`.

Expect a small cache: browsers keep their own in-process DNS cache, so a 5-10 record OS cache
is normal and is not proof of DoH. Check DoH in `User Data/Local State` (`dns_over_https`), not
in `Default/Preferences`.

## 3. Browser history (the honest answer to "visited websites")

Copy the DB first - it is locked while the browser runs - then query the copy.

- Chromium: `%LOCALAPPDATA%\<Vendor>\<Product>\User Data\<Profile>\History`
- **`visits.url` is an INTEGER id, not a URL.** Join: `SELECT u.url, v.visit_time FROM visits v JOIN urls u ON u.id = v.url`. Querying `visits` alone yields URLs that parse to nothing and a silent 0-result summary.
- Chromium timestamps: microseconds since 1601-01-01. Firefox `places.sqlite`:
  `moz_places.last_visit_date` is microseconds since the Unix epoch.
- Report per-window (7d / 30d / all time) top hosts plus per-day visit counts; a single
  "last 60 URLs" list is useless for a question about patterns.

## 4. Live connections as the snapshot

`netstat -ano` -> external peer per PID, then `Get-Process -Id` for the owner. Strip leading
spaces (`sed 's/^ *//'`) before `awk '{print $3}'` or every peer is missed. Cross-check peers
against the DNS cache: it confirms which process name belongs to which service (e.g. processes
named "Grok Bot" resolving `api2.cursor.sh`, `mc-fw-host` resolving `threat.api.mcafee.com`).
Name unknown peers with `curl http://ipinfo.io/<ip>/org` (AS number + owner); PTR records are
often absent for CDNs.

## 5. Per-device DNS logging (the only way on home hardware)

AdGuard Home on the always-on Windows box, then point router DHCP DNS at it.

- Windows amd64 zip from `api.github.com/repos/AdguardTeam/AdGuardHome/releases/latest`,
  extract to `C:\MITRA\tools\adguardhome\AdGuardHome`.
- **Run it from the real path, not the `C:\MITRA` junction** - starting with the junction as cwd
  fails with `failed to init working directory`.
- First-run wizard via API: `POST /control/install/configure` with
  `{web:{ip,port},dns:{ip,port},username,password}`; store the generated password in
  `Ops Notes\Config\` and never print it.
- `0.0.0.0:53` binds without admin; inbound firewall does not. Nested quotes break
  `netsh advfirewall ... name="..."` inside `Start-Process -ArgumentList` ("A specified value
  is not valid") - write a `.ps1` that uses `New-NetFirewallRule` and elevate
  `-ExecutionPolicy Bypass -File <script>`.
- Autostart: `schtasks /SC ONLOGON` fails with Access denied unelevated. Use a Startup-folder
  `.lnk` to `pythonw.exe <launcher>` created via `WScript.Shell` (WindowStyle 7).
- Launcher spawns with `CREATE_NO_WINDOW` per the no-console rule.
- Verify from the LAN address, not loopback: `nslookup example.com 192.168.0.224`.
- When the sink is a laptop, set the router's **secondary** DNS to 8.8.8.8, otherwise the whole
  house loses resolution the moment it sleeps or leaves. Flag that trade-off before flipping it.

## Reporting

State plainly which of the four sources ran, which were blocked and by what (elevation, missing
credentials), and never let an empty result stand as a finding without the reason. Quote exact
counts with the time window they cover.
