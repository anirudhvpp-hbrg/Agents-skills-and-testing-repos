"""Passive LAN listener: joins mDNS/SSDP/LLMNR multicast groups and NetBIOS broadcast,
sends NOTHING, records source IPs and any names/services seen.
Usage: passive_listen.py SECONDS OUTFILE [LOCAL_IP]"""
import json, re, select, socket, struct, sys, time

DUR = int(sys.argv[1]) if len(sys.argv) > 1 else 90
OUT = sys.argv[2] if len(sys.argv) > 2 else "passive.json"
LOCAL = sys.argv[3] if len(sys.argv) > 3 else socket.gethostbyname(socket.gethostname())
specs = [("mdns", "224.0.0.251", 5353), ("ssdp", "239.255.255.250", 1900),
         ("llmnr", "224.0.0.252", 5355), ("nbns", None, 137), ("nbdgm", None, 138)]
socks, status = {}, {}
for name, grp, port in specs:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("", port))
        if grp:
            s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                         struct.pack("4s4s", socket.inet_aton(grp), socket.inet_aton(LOCAL)))
        s.setblocking(False)
        socks[s] = name; status[name] = "listening"
    except OSError as e:
        status[name] = f"bind failed: {e}"

seen = {}
end = time.time() + DUR
while time.time() < end and socks:
    r, _, _ = select.select(list(socks), [], [], 1.0)
    for s in r:
        try:
            data, (ip, _) = s.recvfrom(9000)
        except OSError:
            continue
        proto = socks[s]
        e = seen.setdefault(ip, {"protos": {}, "names": set(), "ssdp": set()})
        e["protos"][proto] = e["protos"].get(proto, 0) + 1
        if proto in ("mdns", "llmnr"):
            e["names"].update(m.group(0) for m in re.finditer(r"[A-Za-z0-9_\-\.]{3,}", data.decode("latin1")))
        elif proto == "ssdp":
            for line in data.decode("latin1").split("\r\n"):
                if line.split(":", 1)[0].upper() in ("SERVER", "NT", "ST", "LOCATION", "USN", "USER-AGENT"):
                    e["ssdp"].add(line[:160])
        elif proto == "nbns" and len(data) > 45:
            raw = data[13:45]
            try:
                e["names"].add("NB:" + "".join(chr(((raw[i] - 65) << 4) | (raw[i + 1] - 65)) for i in range(0, 32, 2)).strip())
            except Exception:
                pass
res = {"duration_s": DUR, "bind_status": status,
       "hosts": {ip: {"protos": v["protos"], "names": sorted(v["names"])[:40], "ssdp": sorted(v["ssdp"])[:20]}
                 for ip, v in seen.items()}}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(res, indent=1)[:6000])
