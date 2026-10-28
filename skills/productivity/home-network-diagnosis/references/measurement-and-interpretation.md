# Measurement and interpretation

Depth for the steps in SKILL.md that only come up sometimes: the raw UPnP SOAP
envelopes, the exact measurement commands, and how to read a result honestly.

## UPnP IGD SOAP, hand-rolled

Discovery: multicast an `M-SEARCH` to `239.255.255.250:1900` with
`ST: urn:schemas-upnp-org:device:InternetGatewayDevice:1`. The reply's `LOCATION`
header points at the device description (commonly `http://<router>:1900/igd.xml`), and
its `SERVER` header usually names the firmware and model — the cheapest model
identification there is, with no credentials.

The description lists `<service>` blocks. Take each `<serviceType>` and
`<controlURL>`, and post a SOAP body to `<base><controlURL>`:

```
<?xml version="1.0"?>
<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"
            s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">
  <s:Body>
    <u:GetCommonLinkProperties xmlns:u="urn:schemas-upnp-org:service:WANCommonInterfaceConfig:1">
    </u:GetCommonLinkProperties>
  </s:Body>
</s:Envelope>
```

Headers: `Content-Type: text/xml; charset="utf-8"` and
`SOAPAction: "urn:schemas-upnp-org:service:WANCommonInterfaceConfig:1#GetCommonLinkProperties"`.

Useful actions:

| Service | Action | Yields |
|---|---|---|
| WANCommonInterfaceConfig | GetCommonLinkProperties | access type, physical link status, nominal bitrates |
| WANIPConnection | GetStatusInfo | connection status, uptime, last error |
| WANIPConnection | GetExternalIPAddress | the router's WAN address |
| WANCommonInterfaceConfig | GetTotalBytesSent / Received | lifetime counters since reconnect |

The router's UPnP root often also answers on port 1900 for the description even when
it refuses other admin paths, so this works on devices whose web UI needs a password.

## Reading the results

**Nominal bitrates are not link speeds.** Firmware frequently hardcodes
`NewLayer1UpstreamMaxBitRate = 100000` and the same downstream for
`NewWANAccessType = Ethernet`, regardless of the actual port. Two independent checks:
if a measured download exceeds the figure, the figure is wrong; and if the router's
model class has gigabit ports, a 100 Mbps reading contradicts the hardware. Present it
as unreliable rather than as evidence of a 100 Mbps port.

**A private WAN address is a NAT statement, not a speed statement.** A `10.x` or
`100.64.x` first-hop address with a hop-2 private gateway means carrier NAT (or an
ONT doing the routing). It is the reason inbound port forwarding will not work; it
does not reduce throughput. Say it, but do not let it into the bandwidth verdict.

**Uptime plus byte counters bound the test.** Lifetime counters divided by uptime give
average utilization; a link that reconnected recently means the ISP's session, not the
router, may explain a bad result.

## Measuring with Ookla

```
curl -sSL -o ookla.zip https://install.speedtest.net/app/cli/ookla-speedtest-1.2.0-win64.zip
unzip -q ookla.zip -d ookla
./ookla/speedtest.exe --accept-license --accept-gdpr --format=json
```

Each run appends a JSON result line; take the last one. `download.bandwidth` and
`upload.bandwidth` are bytes/second — multiply by 8 and divide by 1e6 for Mbps.
`ping.latency` is idle latency; `download.latency.iqm` is latency under load, which is
the number that matters for calls and games. `packetLoss` and `interface.isVpn` are
worth printing: a VPN interface invalidates the whole measurement.

The CLI picks a nearby server automatically. Pin the ISP's own server where possible —
a same-city ISP server at single-digit milliseconds removes ISP peering from the
comparison, which is exactly what you want when the question is about the router.

If the CLI is unavailable, a one-shot rough number is
`https://speed.cloudflare.com/__down?bytes=100000000` written to a real file, with a
browser `User-Agent`. Do not build a multi-run comparison on it: it starts answering
`403` with a one-byte body under repeated or parallel load.

## Separating router from radio from ISP

Three numbers answer it:

1. **Plan** — what the user pays for.
2. **Best observed** over repeated runs to the ISP's own server.
3. **Router class ceiling** — from the model, via the table in SKILL.md.

If best observed ≈ router class ceiling < plan, the Wi-Fi radio is binding and the
answer is hardware. If best observed is well under both, something else is limiting:
look at the client adapter's power-save and multi-channel settings, at other active
clients, and at the channel width. If a wired run through the same router reaches the
plan, the router's ports and NAT are fine and only the radio is the problem.

Variable results between runs indicate contention and rate adaptation. A result pinned
to the same ceiling every time indicates a configured cap. Check both against any QoS /
Bandwidth Control page before concluding.

## Client-side settings that cripple upload specifically

On Realtek wireless adapters, `Leisure Power Save = Auto` and
`Multi-Channel Concurrent = Enabled` keep the radio servicing both bands and produce
exactly the pattern of healthy-or-variable download with a pinned low upload. Windows'
`Balanced` power plan is where the aggressive power saving hides. Both need
administrator rights to change, and both are worth flagging before anyone blames the ISP.

## Deciding line cap vs per-connection throttle vs radio

Use this when download collapses while upload stays healthy at low latency and zero loss.
Probe in this order; each one removes causes rather than adding them.

**1. Parallel-stream aggregate.** If six concurrent streams deliver the same total as one
stream, the ceiling is on the line (or the router's WAN), not per-flow shaping. Per-flow
shaping multiplies with stream count.

```python
import threading, time, urllib.request
URL = "https://proof.ovh.net/files/100Mb.dat"   # replace with the target under test
N, SECS = 6, 12
tot = [0] * N
stop = False
def worker(i):
    try:
        r = urllib.request.urlopen(URL, timeout=10)
        t0 = time.time()
        while time.time() - t0 < SECS:
            b = r.read(65536)
            if not b: break
            tot[i] += len(b)
    except Exception:
        pass
ts = [threading.Thread(target=worker, args=(i,)) for i in range(N)]
[t.start() for t in ts]
[t.join() for t in ts]
print("%.2f Mbps aggregate" % (sum(tot) * 8 / SECS / 1e6))
```

**2. PHY rate sampled during the transfer.** `(Get-NetAdapter -Name 'Wi-Fi').LinkSpeed`
read once a second while the transfer runs. Holding 780–866 Mbps while throughput sits at
4 Mbps means the radio is not the limit and the cap is beyond the AP. Falling to 78–144
Mbps means rate adaptation and retries — then the radio *is* the story.

**3. Adapter error counters.** `Get-NetAdapterStatistics -Name 'Wi-Fi'`: zero
`ReceivedPacketErrors`, zero `ReceivedDiscardedPackets`, and roughly 900 bytes per
received unicast packet across gigabytes is a clean-radio finding worth stating, not an
omission.

**4. Do not read router-facing ping as evidence.** Pings to the AP can inflate to 100 ms+
at 3 Mbps because ISP firmware deprioritises control-plane ICMP; the AP can be idle while
its ping looks saturated. Report internet-hop loaded latency (`download.latency.iqm`),
never AP ping, as the congestion finding.

Reading the combination:

| Download | Upload | PHY under load | Reading |
|---|---|---|---|
| flat and low | healthy | at adapter max | Downstream cap upstream of the AP — ISP throttle class, provisioning, or router Bandwidth Control |
| flat and low | flat and low | collapses to 78–144 Mbps | Radio: interference, retries, channel width, distance |
| multiplies with streams | healthy | at max | Per-flow shaping — QoS rule or ISP per-session shaper |
| variable | variable | varies | Airtime contention or rate adaptation |

**Post-FUP throttle classes (India, ACT as the reference).** Published post-FUP speeds sit
at 512 Kbps on the 40–75 Mbps tiers, ~1 Mbps on 150 Mbps, and 3–5 Mbps on the faster tiers,
resetting on the 1st of the billing cycle. A downstream pinned in the 1–5 Mbps band with an
untouched upload is that signature, and the check is the ISP's own usage page — not the
router, which cannot see FUP state. When the user has no cable and you have no login, this
is the one fix they can act on themselves, so name it first and say when it resets.

**One-direction faults are diagnosed by the healthy direction.** An upload that reaches
43–58 Mbps through the same radio, router and NAT proves the radio, the NAT and the local
stack are all capable, and shrinks the suspect list to whatever sits in the download path
only. Say that explicitly — it is the sentence that rules out four causes at once.
