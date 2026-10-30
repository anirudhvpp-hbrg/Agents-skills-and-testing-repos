---
name: home-network-diagnosis
description: Use when asked about router, LAN presence or internet-speed questions.
version: 1.1.0
author: MITRA
license: MIT
metadata:
  hermes:
    tags:
      - networking
      - diagnostics
      - throughput
      - router
    related_skills:
      - computer-use
---

# Home network diagnosis

Answer "am I getting the speed I pay for?" with measured facts and a named bottleneck,
not with a guess and a list of tips.

## When to Use

Load this when the user asks any of:

- "Am I getting the speed I pay for?" / "is my router running at full bandwidth?"
- "Why is my internet slow?" — especially when the ISP tier is known and disputed.
- A speed-test number they don't trust, or one that doesn't match their plan.
- Whether to buy a new router, or whether a router change will help.
- Wi-Fi that is fine on download but bad on upload, calls, or video.
- Presence or usage questions: "who else is on my network?", "which devices are connected?",
  "can I see what websites were visited?", "analyse the router's cache / ARP / DNS cache".
- A pasted generic network runbook plus "run this" — see *Running a pasted runbook* below.

Not for captive portals or ISP outage triage (connectivity, not throughput), and not for a
single unreachable host — that is a `ping`/`nslookup` one-liner. Router configuration
changes are in scope only one at a time with the user's approval.

Also load for: a pasted "network admin dashboard" / node-census prompt, "fix bufferbloat",
"where is the rest of my bandwidth going", and "what can you do with the router password".

## Support files

- `scripts/upnp_wan_probe.py` — read a router's WAN state with no login (SSDP + SOAP).
- `scripts/passive_listen.py SECONDS OUT.json [LOCAL_IP]` — no-admin, send-nothing LAN
  census over mDNS/SSDP/LLMNR/NetBIOS; also catches the router's IGD `LOCATION` URL.
- `references/measurement-and-interpretation.md` — raw SOAP envelopes, Ookla commands,
  and how to separate router from radio from ISP.
- `references/local-network-visibility.md` — what this box can and cannot see about the
  LAN: ARP's real meaning, the elevation wall on the Windows DNS cache, live-connection
  attribution (netstat → PID → process), PTR/ASN lookups, and consumer-router capability
  limits.
- `references/speedup-candidates.md` — how to judge a proposed speed-up (kernel packet
  stacks, repos that claim to be about "network speed"): what each actually does, and
  which layer of the measured bottleneck it could possibly move.
- `references/router-admin-ui.md` — reading and changing settings in the user's logged-in
  router tab via computer_use; TP-Link Archer C6 menu map (NAT Boost, QoS, firmware).
- `references/this-estate-baseline.md` — this estate's router, plan, PHY ceiling and every
  throughput measurement on record. Read it at step 1 instead of re-measuring the hardware.

## Always-on rules

- **Get the plan tier before judging anything.** "Full bandwidth" is undefined without a
  number. Ask once, offering the ISP's actual published tiers as choices. A measurement
  with no denominator is not a finding.
- **Never type a router password, in any form.** Check `browser_vault` (`action=list`)
  first; if empty, try `action=save_login` (masked prompt). In a CLI session that prompt is
  unavailable, so give the user the exact command to run in another terminal:
  `mitra vault add --kind login` for origin `http://192.168.0.1`, then they say "done" and
  you `fill`. Give the answer to every prompt in order (Label, Site origin exactly
  `http://192.168.0.1`, Identifier type `username`, Username, Password). A consumer router's
  local login has a password only, but the vault rejects a blank Username and re-asks
  forever, so tell them to enter `admin` as a placeholder. Then check the item exists with
  `mitra vault list` before calling `fill`. When the user says an interactive add "failed", reproduce it in
  a pty background process and step through the non-secret prompts with process submit,
  then kill it before the password prompt. That finds the blocking prompt without you
  touching the secret. Otherwise they log in themselves; do not assume a browser window you opened is
  visible to them. Router changes (QoS, DNS, blocking) need their approval one by one;
  what a login unlocks is listed in `references/local-network-visibility.md`.
- **Write for a non-specialist first.** A formal multi-section dashboard read as "not easy to
  understand and not complete". Open every report with a numbered plain-language short
  version (verdict, cause, what you changed, what is healthy), explain each term in one
  clause where it first appears (CGNAT, bufferbloat, FUP, PHY), use simple tables, and keep a
  user-supplied template's sections only after that summary. Put corrections to an earlier
  entry in a named "Corrections" block.
- **"Complete" means every no-admin check ran before reporting.** Path + SSID (WinRT),
  repeated Ookla, own-host background rate, whole-house WAN rate from router IGD counters,
  router IGD identity/WAN IP/port maps, passive listen of 5 min, Windows Update queue
  (`Get-DeliveryOptimizationStatus`), process-to-ASN attribution, DNS timing router vs
  1.1.1.1, path MTU (`ping -f -l 1472`). List any that could not run and why.
- **Report a range from repeated runs, never a single number.** Throughput over Wi-Fi
  swings 50%+ between back-to-back runs. One run is an anecdote.
- **State plainly what you could not verify.** An unrun wired test and an unread QoS page
  are findings about the investigation, not omissions to paper over. Never present a
  wired result you did not measure.
- **A measured number beats a reported number.** When a device reports a link rate that a
  measurement exceeds, the report is wrong and the measurement wins.
- **Running a pasted runbook: map it to the hardware before executing.** When the user hands
  over generic instructions ("run this"), run the steps this box and this router actually
  support, and name the steps that do not apply together with the missing feature that
  rules them out. Do not silently skip them — an unexplained gap reads as an unfinished job —
  and do not echo the instructions back as if reciting them were the task.
- **Judge a proposed speed-up against the measured bottleneck before installing anything.**
  No client-side driver, tuner or repo raises an ISP shaper, and none of it helps when the
  upload is healthy and only the downstream is pinned. Put that verdict in the first line,
  then state the tool's own requirements and what it would risk on this machine — a kernel
  driver or a Secure Boot change is a hard no where app-control has to stay on. Detail in
  `references/speedup-candidates.md`.
- **A repo or archive's name is not evidence of its function.** "Network speed and
  compression" in a machine-learning bundle means neural-network compression. List the
  archive's files and read the README before promising anything from it.

## Procedure

1. **Fix the denominators.** Plan tier (Mbps), what the ISP actually advertises for
   upload, the path (fibre ONT → router → client), and **the last good measurement of this
   same line**. Search memory and session history for a previous run against the same
   router before measuring — a prior 349 Mbps turns "4 Mbps is slow" into "you lost 99% of
   your own baseline", which is the strongest sentence in the report. Ask the user for the
   tier; the rest are observable.
2. **Map the path.** Default gateway, public IP, first hops, whether the client is wired or
   on Wi-Fi, and the client's link rate:
   ```
   route print -4 | grep -E "^\s+0\.0\.0\.0"
   curl -s -m 10 https://api.ipify.org
   tracert -d -h 5 1.1.1.1
   powershell -NoProfile -Command "Get-NetAdapter | Select Name,Status,LinkSpeed"
   ```
   A private first-hop WAN address or a hop-2 private gateway means the ISP is running
   carrier NAT (or there is a device in front of the router). Record it — it kills inbound
   port forwarding and is worth saying out loud, but it is not a bandwidth cause.
3. **Identify the router model and its class.** The admin login page footer carries make,
   model and hardware version; the UPnP SSDP `SERVER` header carries them without a login.
   Model → spec ceiling (see the table below). This single step usually predicts the answer.
4. **Read WAN state without credentials.** Run `scripts/upnp_wan_probe.py` — SSDP
   discovery, then SOAP against the IGD's `WANCommonInterfaceConfig` and `WANIPConnection`
   services. Gives physical link status, connection status, uptime, external IP and byte
   counters with no login. See `references/measurement-and-interpretation.md` for the SOAP
   envelopes if you need to hand-roll a query.
5. **Measure.** Use the Ookla CLI, 2–3 sequential runs, to the **same-city ISP server** so
   peering is not part of the answer:
   ```
   curl -sSL -o ookla.zip https://install.speedtest.net/app/cli/ookla-speedtest-1.2.0-win64.zip
   unzip -q ookla.zip -d ookla
   ./ookla/speedtest.exe --accept-license --accept-gdpr --format=json
   ```
   Parse the last JSON line; `bandwidth` is bytes/s, so `*8/1e6` for Mbps. Report ping,
   jitter and packet loss alongside — a clean-loss, 2–3 ms result to the ISP's own server
   means the bottleneck is on the subscriber side.
6. **Decide what the number means before explaining it.** A low download with a healthy
   upload, at low latency and zero loss, is a *downstream-only restriction*, not congestion
   and not the radio. Two measurements separate a line cap from a per-connection throttle,
   and one shows whether the radio is even involved:
   ```
   # 6 parallel streams: if the aggregate equals the single-stream number, it is a line cap
   #   (per-connection shaping would multiply); Python threads, one real file per stream.
   # PHY rate sampled during the transfer: if it holds at the adapter maximum while
   #   throughput collapses, the radio is not the limit and the cap is beyond the AP.
   powershell -NoProfile -Command "(Get-NetAdapter -Name 'Wi-Fi').LinkSpeed"
   ```
   Recipes and how to read them: `references/measurement-and-interpretation.md`. Read
   `Get-NetAdapterStatistics` too — zero `ReceivedPacketErrors` and zero
   `ReceivedDiscardedPackets` across gigabytes is a clean-radio finding worth stating.
7. **Suspect the client before the ISP.** Read the wireless adapter's advanced properties —
   power-save and multi-channel-concurrent settings routinely cripple *upload* while
   leaving download healthy:
   ```
   powershell -NoProfile -Command "Get-NetAdapterAdvancedProperty -Name 'Wi-Fi' | Select DisplayName,DisplayValue,RegistryKeyword"
   ```
   Flag `Leisure Power Save = Auto`, any `Multi-Channel Concurrent = Enabled`, and a
   non-`80MHz` bandwidth setting. Recommend, do not silently change — these need admin.
8. **Isolate with a wired baseline.** The Ethernet adapter's `Status` tells you whether this
   is even possible. If it is disconnected, say so and ask for a cable rather than
   extrapolating. Wired through the same router separates the router's NAT/port capability
   from the radio.
9. **Write the answer** in the shape below.

## Router changes — approved one at a time

1. **Map option letters to actions in the entry file.** The user replies by letter ("A, D,
   skip B C"), often turns later; write the lettered list into the dashboard entry so the
   mapping survives and can be quoted back exactly.
2. **Check the user's parameter against the measurement before applying.** If an approved
   change carries a value that defeats its purpose (QoS limit above the measured cap does
   nothing; a low limit cripples the line after the cap lifts), apply only the safe
   prerequisite parts, hold that setting, and return 2 numbered choices: yours first with
   the reason, theirs second with what it will and won't do. Say whether you agree before
   applying anything conditional.
3. **Read-only parts of an approved item run immediately.** A firmware "check for updates"
   or a log read needs no second confirmation; an install does.
4. **Verify every save by reloading the page and reading the control back**, then record the
   undo path (menu, box, Save) in the entry. Report each change as done / held / skipped.
5. **Undo a prerequisite whose dependent change was never applied.** Example: NAT Boost was
   switched off only so QoS could go on. If QoS is held or rejected, turn NAT Boost back on.
   Otherwise the router stays slower and nothing is gained from it. Tell the user the router is
   back to its original state.

## "I pay for N, get me to N" when the ISP is the cap

The user will push for a router or laptop setting that hits the plan speed. Don't offer a
setting that can't work, and don't keep proposing limits they rejected. In one pass:
1. Re-run 2 Ookla tests to confirm the cap is still there.
2. Rule out the laptop:
   - `Get-NetQosPolicy`
   - VPN or filter processes
   - `tailscale exit-node list`
   - `Get-NetAdapterBinding -Name Wi-Fi` for extra filter drivers
3. Put the router back to full-speed defaults: QoS off, NAT Boost on.
4. Answer in this order:
   - Verdict in line one: no setting can do it, and the ISP must lift the cap.
   - The evidence as bullets.
   - Owner actions: ISP app Usage, then a top-up or waiting for the reset; if usage is under the
     limit, a complaint script to read out.
   - Final best settings.
   - Expected speeds after the fix: wired, laptop Wi-Fi, phones.

## Presence and usage questions — devices, ARP, DNS cache, "what was visited"

A different investigation from throughput, with one hard limit to state up front: **a home
network keeps no browsable history.** Say that in the first sentence, then deliver what does
exist and what it proves.

1. **Fix the vantage point.** You are inspecting from one host. That host can see the
   gateway, its own live traffic, and (with elevation) its own DNS lookups. It cannot see
   other devices' traffic. Name the vantage before any finding.
2. **Router identity.** Gateway from `ipconfig`, gateway MAC from `arp -a`, then model from
   the rendered admin login page in a real browser: its footer carries make, model, hardware
   version and firmware build. The root document is a JS shell titled `Opening...` — give the
   app 6–10 s, poll the body length, then read it.
3. **ARP.** `arp -a` lists peers this host recently spoke to, plus broadcast/multicast
   statics. On a machine that only talks to the router it is the router and nothing else. It
   is not a device inventory; the router's DHCP client list is.
4. **DNS cache.** Read it only from an elevated shell. Otherwise say it needs elevation and
   offer the elevated dump — never imply you looked.
5. **Live connections with attribution.** `netstat -ano`, drop loopback, then map each PID to
   a process name and each remote address to a service. Exact pipeline in
   `references/local-network-visibility.md`. This is the honest substitute for history, and
   say so: it is a snapshot of who is connected now.
6. **Audit the runbook against the hardware.** Consumer firmware has no DNS-cache viewer, no
   per-client DNS log, no NetFlow/IPFIX export and no monitor/SPAN port, and its system log
   saves to a file rather than streaming to syslog. Check the model before repeating advice
   that assumes enterprise gear.
7. **Close with options, not with the runbook.** What survives on a home router is: the
   elevated DNS cache; the router's DHCP client list (their login); a local resolver
   (Pi-hole / AdGuard Home) set as the DHCP-advertised DNS so every device's lookups are
   logged centrally; and per-browser history. Offer these as choices, run the one chosen.

## Spec ceilings — what a class of hardware can actually carry

| Router class | 5 GHz PHY (2x2/3x3) | Real TCP over Wi-Fi |
|---|---|---|
| AC1200 (Wi-Fi 5, 2x2 80 MHz) | 867 Mbps | ~350–450 Mbps |
| AC1750/1900 (Wi-Fi 5, 3x3) | 1300 Mbps | ~600–700 Mbps |
| AX1500/AX1800 (Wi-Fi 6, 2x2) | 1201 Mbps | ~600–800 Mbps |
| AX3000 (Wi-Fi 6, 2x2 160 MHz) | 2402 Mbps | ~900–1400 Mbps |

Wired, a gigabit-port router with hardware NAT usually routes 700–940 Mbps; entry-level
units land 300–600. As a rule of thumb, real Wi-Fi TCP throughput is at best about half
the negotiated PHY rate.

**Consequence worth stating to the user directly:** a plan faster than the router's class
ceiling cannot be delivered over Wi-Fi by that router, whatever its settings. That is a
hardware answer, not a configuration answer, and no menu option fixes it.

## Pitfalls

- **UPnP `NewLayer1DownstreamMaxBitRate` / `UpstreamMaxBitRate` are often static
  placeholders** (commonly `100000`, i.e. 100 Mbps for `NewWANAccessType = Ethernet`).
  Never present them as the WAN link rate. If a measured download exceeds the reported
  figure, the figure is wrong — say so preemptively, because the user may see it elsewhere.
- **Variability across runs diagnoses itself.** A throughput that swings (219 → 277 → 349)
  is airtime contention or rate adaptation. A flat ceiling pinned at the same value every
  run is a configured cap (QoS / Bandwidth Control). Do not blame a config cap for a
  variable result.
- **Router admin SPAs return 403/404 to raw curl.** Paths like `/cgi-bin/luci/...` and
  `/webpages/login.html` refuse plain fetches. Do not conclude the router is unreachable or
  the endpoint wrong — load the root URL in a real browser and read the rendered login page.
- **`speed.cloudflare.com/__down` is not a repeatable test target.** It serves once or twice
  and then answers 403 with a 1-byte body, including to parallel requests. Fine for a rough
  one-shot, useless for the 2–3 runs this task requires. Use Ookla.
- **Windows-native curl cannot write `/dev/null`** — `-o /dev/null` yields a 0- or 1-byte
  result that reads as a failed download. Always write to a real file and check its size.
- **The `terminal` tool rejects bare `&` backgrounding.** For parallel connections use
  `seq 1 8 | xargs -P 8 -I{} curl ... -o "out{}.bin"`, or Python threads with a real
  output file per stream.
- **A flat low download with a healthy upload is the ISP's throttle class until proven
  otherwise.** Indian ISPs publish post-FUP speeds of 512 Kbps to 5 Mbps and reset on the
  billing-cycle date; a downstream pinned near 4 Mbps while upload runs 10x higher is that
  pattern, not a Wi-Fi fault. Name the FUP check as fix #1 and say when it resets, because
  it is the only check the user can do without a cable or a login.
- **Ping inflation toward the router under load is not evidence about the router.** Cheap
  ISP-firmware units deprioritise control-plane ICMP: a 122 ms ping to the AP while the
  radio held 866.7 Mbps PHY and throughput was 3.4 Mbps says nothing about the bottleneck.
  Only a PHY collapse, RX errors, or loaded latency at the *internet* hop discriminate.
- **The Ookla CLI can emit an error object instead of a result.** A run can return
  `{"error":"Cannot open socket"}` (a 32-byte file). Check for the `download` key before
  parsing, retry once, and never count the failed run in the reported range.
- **Half the classic 100 MB test files are dead or redirect-served.** `thinkbroadband`
  returns a few hundred bytes and `tele2` refuses connections from some regions. Use
  `https://proof.ovh.net/files/100Mb.dat` or `https://cachefly.cachefly.net/100mb.test`,
  and assert `size_download` is tens of MB before believing `speed_download`.
- **`netsh wlan show interfaces` fails without Location permission or elevation.** Use
  `Get-NetAdapter ... LinkSpeed` for the current rate and `Get-NetAdapterAdvancedProperty`
  for band/width instead of chasing elevation.
- **A PHY rate is not throughput.** 866.7 Mbps negotiated is a fully healthy 2x2 80 MHz
  link that will still deliver ~350 Mbps. Do not report a low PHY rate as the problem when
  it is at the hardware maximum.
- **The Windows DNS cache is unreadable without elevation.** `ipconfig /displaydns` answers
  "The requested operation requires elevation" and `Get-DnsClientCache` returns 0 entries even
  seconds after a successful resolve. Zero entries means *not permitted*, not *empty cache* —
  never report an empty DNS history on that evidence.
- **`netstat -an` output is indented**, so a bare `awk '{print $3}'` lands on the state column
  or nothing at all. `sed 's/^ *//'` first. And `tasklist //FI "PID eq N" //NH //FO CSV` comes
  back empty under git-bash; resolve PIDs with
  `powershell -NoProfile -Command "Get-Process -Id N,N | Select Id,ProcessName"`.
- **Cloud endpoints have no PTR but they do have an ASN.** `nslookup <ip>` returns `<no PTR>`
  for most CDN and API front ends; `curl -s http://ipinfo.io/<ip>/org` returns
  `AS16509 Amazon.com, Inc.` So attribute with `ipinfo.io`, and use PTR only as a bonus.
- **Windows `ping` counts "Destination host unreachable" as Received.** `Received = 1` with
  66% loss is not proof a LAN host is alive; confirm with `Get-NetNeighbor` (still
  `Unreachable` = no host). Also: an ICMP echo to a LAN client is an active probe — if the
  user gated active probing, do not send it.
- **Passive LAN discovery works without admin.** `scripts/passive_listen.py SECONDS OUT.json`
  joins mDNS/SSDP/LLMNR groups and NetBIOS broadcast, sends nothing, and still received
  traffic on a Windows "Public" profile. Android phones self-publish `Android_XXXXXXXX.local`.
  It yields IPs and names but no MACs.
- **Before blaming the ISP, sample this host's own background rate** (adapter byte delta over
  10-15 s). On a capped line the laptop's own syncs can eat the whole cap and make Ookla read
  0.4 Mbps with 2-4 s loaded latency.
- **`upnp_wan_probe.py` can return 0 IGDs while UPnP is ON.** The passive listener heard the
  Archer C6 NOTIFY `LOCATION: http://192.168.0.1:1900/igd.xml`; fetch that XML directly
  (exact model + controlURLs /ifc /ipc) and SOAP it. Never report "UPnP off" from one
  failed M-SEARCH.
- **No-admin client-side levers on a capped line:** `Get-DeliveryOptimizationStatus` shows
  queued Windows Update GB; `netsh wlan set profileparameter name="<SSID>" cost=Fixed`
  (metered) works unelevated. Get the real SSID first from WinRT
  `GetInternetConnectionProfile().WlanConnectionProfileDetails.GetConnectedSsid()` — the
  Windows profile name ("Connected 2") and netsh's truncated profile list mislead.
- **"Where is the rest of my bandwidth going?" is answered by the router's WAN counter.**
  Delta `GetTotalBytesReceived` on the IGD `/ifc` over 30 s with the house idle: if the
  whole house uses ~0.1 Mbps while a clean speed test still tops at the cap, nothing local
  consumes it — the ISP is not delivering it. Lead with that verdict; then point to who used
  the monthly quota (Settings Data usage, ISP app).
- **Bufferbloat on a capped line cannot be fixed or "downloaded" on the client.** The queue
  is at the ISP shaper; say so first. Client levers: stop filling the cap (metered
  connection, pause updates/sync). Router lever: QoS at ~90% of the measured cap. Re-test
  after the background flow stops — the true line rate and loaded latency differ sharply.
- **On Windows "Public" networks tracert shows every hop as `*`** (inbound ICMP blocked);
  read the CGNAT WAN address from the router's IGD `GetExternalIPAddress` instead.
- **Router admin in the user's own Chrome: drive it with `computer_use`, re-capture before
  each index click, and reload to verify every save** — a stray click on the Save button
  that appears after ticking a box commits the change. Recipe, pitfalls and the Archer C6
  menu map: `references/router-admin-ui.md`.
- **OUI/MAC-vendor lookups are rate-limited and can return an empty body.** Treat the MAC
  prefix as a hint; identify the router from its login page, never from a vendor API.

## Output shape

1. **Plain-language short version first** (numbered, 3-5 lines): verdict with the percentage
   against the plan, the cause in everyday words, anything you changed plus its undo command.
2. **The measured facts as a compact table**: router model and class, client link rate, plan,
   then each run's down/up/ping/loss.
3. **The one-line diagnosis**: which element is binding (Wi-Fi ceiling, router NAT, ISP,
   client power-save), and the evidence that rules out the others.
4. **What you could not verify**, listed honestly — unread QoS page, unrun wired test.
5. **Fixes ranked by return on effort**, cheapest first (cable, router checkbox, adapter
   setting), hardware last with the reason it is the real answer.

Plain text, no decorative formatting. The user reads this to make a purchase or a support
call, so numbers and their denominators must be exact.

For presence/usage answers, the same shape with the substitutions: the hard limit in line
one (no history exists), then the vantage, then the measured findings grouped by owning
process, then the hardware capability gaps, then the options with the one you recommend
first. Close with what was not verified — the unopened DHCP list, the unelevated cache, any
device outside the ARP table.
