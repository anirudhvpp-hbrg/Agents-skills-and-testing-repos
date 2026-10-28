# This estate's network baseline

Measured on Anirudh's Windows laptop. Load this instead of re-discovering the hardware;
treat every number as a dated observation, not a constant — the ISP side moves with FUP and
plan changes.

## Known hardware and plan

- Gateway `192.168.0.1`; client on Wi-Fi, IP in `192.168.0.0/24`
- Router: TP-Link Archer C6 v4.0, AC1200 (5 GHz 2x2 80 MHz), firmware 1.14.30 Build 250729
  (login page footer); the admin root is a JS shell titled `Opening...`; local login is a
  password field only. UPnP is ON and answers on `http://192.168.0.1:1900/igd.xml`
  (controlURLs `/ifc`, `/ipc`) even when a bare M-SEARCH finds no IGD; one port map exists
  (Tailscale). WAN address 10.43.x.x = ACT CGNAT, confirmed via IGD `GetExternalIPAddress`
- Laptop SSID is `Connected` (WPA3/WPA2), not the TP-Link default name; set metered
  (`cost=Fixed`) on this profile while the line is capped. Undo with `cost=Unrestricted`
- LAN peers heard passively: an Android phone announcing `Android_*.local` and a host
  browsing for `_googlecast._tcp`; identities unconfirmed without the router client list
- Plan: 500 Mbps (stated by the owner, 2026-10)
- Wi-Fi PHY: 866.7 Mbps idle — the router's own maximum; drops to ~780 under load. Real TCP
  ceiling on this class is 350–450 Mbps, so the plan cannot be delivered in full over Wi-Fi
- Ethernet port on the laptop: disconnected in every session; no wired test has ever run
- ISP: ACT Fibernet, Bangalore; Ookla server `speedtestblr.actcorp.in` (id 7379)
- Upstream is pinned ~43–58 Mbps across sessions while download varies freely — expect that
  asymmetry and do not read it as a fault on its own

## Measurement history

| Date | Down | Up | Ping / loss | Reading |
|---|---|---|---|---|
| earlier session | 219 / 277 / 349 Mbps | 43 / 58 / 43 | 2.8–12 ms, ~0% | at the Wi-Fi ceiling, router outclassed, not misconfigured |
| 2026-10-23 | 4.04 / 4.70 Mbps | 49 / 43 | 3.8–4.0 ms, 0% | downstream-only shaper; 6 parallel streams summed to 4.19 Mbps; PHY held 780–866 Mbps; 0 RX errors |
| 2026-10-23 | 3.58 Mbps | — | — | OVH single stream, same band; 6-stream aggregate 4.19 Mbps |
| 2026-10-24 | 0.40 / 0.38 Mbps | 0.32 / 0.30 | 47–59 ms, loaded 1.4–4.5 s | laptop's own background pull (3.8–5.0 Mbps) was filling the cap; not the line rate |
| 2026-10-24 (later) | 4.3 / 4.8 Mbps | 33 / 73 | ~4 ms | I-ON and ACT servers. The laptop is clean: no VPN exit node, no QoS policy, no filter driver bound to Wi-Fi. ACT-side cap confirmed; the owner was sent to the ACT app (Usage, top-up) or a complaint |
| 2026-10-24 | 4.53 / 4.64 Mbps | 62 / 44 | 3–5 ms, 0%, loaded 0.6–2.8 s | true capped rate with house idle (router WAN counter 0.15 Mbps); router DNS 239 ms vs 1.1.1.1 23 ms |

Reading of the 2026-10-23 row: a flat 4 Mbps downstream across ACT-Bangalore, OVH-France, one
stream and six, on a clean radio with zero loss, is a cap and not congestion. ACT's published
post-FUP speeds sit in exactly that band (3–5 Mbps) and reset on the billing-cycle date.

## Router configuration state (read from the admin UI)

- NAT Boost: ON (verified). It was briefly switched off for QoS, then turned back on once the owner
  asked for full speed instead of a cap-level limit
- QoS: OFF. The owner rejected a ~4 Mbps limit, and any limit at or below the cap would hold the
  line back once ACT restores it
- Firmware: 1.14.30 Build 250729, "up to date" per online check; Auto Update ON 03:00-05:00
- WAN: Dynamic IP 10.43.52.x/18, gateway 10.43.0.1, ACT DNS 49.205.72.130 / 183.82.243.66;
  DoH off; port negotiation Auto; EasyMesh on, Main Router mode
- Clients: all on 5 GHz `Connected`; 2.4 GHz SSID `AniP`; Wi-Fi passwords are weak but the
  owner declined a change

## What has never been verified here

- A wired throughput number (no cable has been plugged in)
- The FUP balance in the ACT account — the owner-side check that resolves the 4 Mbps case
- Whether the ~50 Mbps upstream pin is the C6's NAT ceiling or ACT's own asymmetric limit
