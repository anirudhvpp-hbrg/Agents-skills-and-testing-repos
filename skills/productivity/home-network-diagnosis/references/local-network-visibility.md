# Local network visibility

What one host on a home network can prove, and how to squeeze all of it out without a
router login. Companion to the *Presence and usage questions* procedure in SKILL.md.

## What the vantage can see

| Artifact | Proves | Does not prove |
|---|---|---|
| Default gateway + gateway MAC | The router's identity and that L2 reaches it | Anything about other devices |
| `arp -a` | Peers this host recently exchanged L2 frames with | The set of devices on the LAN — entries expire |
| Windows DNS cache | Domains this host resolved, with TTLs (elevated only) | Other devices' lookups |
| `netstat -ano` | Live sockets now, attributable to a process | Anything historical |
| Router DHCP client list | Every device that held a lease (needs login) | What those devices did |
| Router system log | Firmware events, link flaps, sometimes blocked flows | Per-domain browsing history |

Say the vantage out loud in the report. "From this host" is the sentence that keeps a thin
result honest.

## Router identity from the login page

The root document is a JavaScript shell — `Content-Length` in the low KB, `<title>Opening...`,
and no readable body until the app boots. Poll instead of screenshotting once:

```
new_tab("http://192.168.0.1/")
wait_for_load()
# then loop: sleep 2, check len(document.body.innerText), break when > 20
# title becomes "login"; body then reads e.g.
#   tp-link | Archer C6
#   Firmware Version: 1.14.30 Build 250729 Rel.74228n(5553)
#   Hardware Version: Archer C6 4.0
```

Grep the rendered `outerHTML` for brand tokens (`tp-link`, `archer`, `deco`, `mercusys`) as a
cross-check. The `meta name="version"` tag carries the UI build (`c80_1.14.0_...`), which is
not the firmware version — quote the footer, not the meta tag.

## Live connections, attributed to processes

```
# 1. drop the indentation, then column 3 is the foreign address
netstat -ano | grep -i established | sed 's/^ *//' | awk '{print $3, $5}' \
  | grep -Ev '^127\.0\.0\.1|^\[::1\]' | sort -u > /tmp/conns.txt

# 2. PID -> process name (tasklist //FI ... is unreliable under git-bash)
powershell -NoProfile -Command "Get-Process -Id 4936,30272 -ErrorAction SilentlyContinue | Select Id,ProcessName"

# 3. IP -> owner: PTR first, ASN second (ASN is the one that answers)
nslookup 3.92.129.183 | grep -i 'Name:'
curl -s http://ipinfo.io/3.92.129.183/org      # -> AS16509 Amazon.com, Inc.
```

Group the report by owning process, not by IP: "chrome holds GitHub, Dropbox, Anthropic,
Notion, Google" is a finding; a list of thirteen bare addresses is not.

Counts worth stating: total established sockets, how many are loopback, how many external.
A loopback-heavy table means the interesting traffic is local (an agent gateway, a bot), which
is itself the answer to "what is this box doing".

## Consumer-router capability limits

Check the model before repeating a runbook written for enterprise gear.

| Feature | Consumer (Archer C6-class) | Enterprise / OpenWrt |
|---|---|---|
| DNS cache viewer | none | `show hosts`, `/etc/hosts`, dnsmasq leases |
| Per-client DNS log | none | query logging to file/syslog |
| Syslog streaming | save log to file only | full remote syslog |
| NetFlow / IPFIX | none | often present |
| Monitor / SPAN port | none | mirror port |
| CLI | none exposed | SSH / Telnet |

Consequence: on consumer firmware the only way to log every device's lookups is to point
DHCP-advertised DNS at a host running Pi-hole or AdGuard Home. That is a router config change
— propose it, get approval, then do it.

## What a router admin login adds (Archer C6-class)

When the user asks "what more can you do with the router password", answer with this split.

Read-only, do at once: DHCP client list (name, IP, MAC, band, connected time) to settle
every unknown node; WAN status (WAN IP, ISP-assigned DNS, uptime, connection log); wireless
settings (channel, width, Smart Connect, SSID per band); current QoS / Bandwidth Control,
parental controls, access control, guest network, IPv6; system log (reboots, drops, failed
joins); security posture (remote management, WPS, UPnP mappings, Wi-Fi auth); firmware vs
latest.

Changes, one at a time and only after approval: QoS with bandwidth set just under the
measured cap and priority for named work devices; block/limit an unknown or heavy device;
DHCP-advertised DNS to a faster resolver (fixes every device without per-device admin);
channel/width fix; WPS and remote management off; firmware update.

Still out of reach with the login: ISP data-cap balance and shaper (ISP app/support only);
ONT optical levels (separate ISP box); per-site browsing history (no DNS log on this
firmware); per-device monthly totals (verify per firmware before promising).

## Per-app data history without admin

Windows keeps 30 days of per-app network totals (SRUM). The database needs admin, but the
user can read it in Settings > Network & internet > Wi-Fi (or Ethernet) > Data usage. Point
there for "what used my data"; for the whole house, the ISP app's usage page.

## The honest close

Four options, in order of effort: elevated DNS cache of this host; the router's DHCP client
list (their login, their screen); a local resolver as DHCP DNS for whole-LAN logging; browser
history. Ask which one, run that one, and report the unrun three as scope you did not cover.
