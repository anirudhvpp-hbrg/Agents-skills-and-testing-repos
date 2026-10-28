#!/usr/bin/env python3
"""Read a router's WAN state over UPnP IGD without any admin login.

Discovers the Internet Gateway Device by SSDP, parses its device description,
then queries the WAN services by SOAP. Stdlib only; works on Windows/macOS/Linux.

Usage:
    python3 upnp_wan_probe.py [--bind 192.168.0.224] [--host 192.168.0.1]

The SSDP SERVER header usually carries make/model (e.g. "TPOS/V1.0.0 UPnP/1.0
Archer C6/4.0"), which identifies the router with no credentials.

Read the output with care: NewLayer1Up/DownstreamMaxBitRate is frequently a static
placeholder (100000 for Ethernet access type) and must never be reported as the
WAN link rate unless a measured download agrees with it.
"""
import argparse
import re
import socket
import sys
import urllib.request

IGD_ST = "urn:schemas-upnp-org:device:InternetGatewayDevice:1"


def ssdp_discover(bind_ip=None, timeout=2.0, attempts=3):
    msg = (
        "M-SEARCH * HTTP/1.1\r\n"
        "HOST: 239.255.255.250:1900\r\n"
        'MAN: "ssdp:discover"\r\n'
        "MX: 3\r\n"
        f"ST: {IGD_ST}\r\n\r\n"
    )
    found = {}
    for _ in range(attempts):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((bind_ip or "", 0))
        except OSError:
            s.bind(("", 0))
        s.settimeout(timeout)
        for _ in range(2):
            s.sendto(msg.encode(), ("239.255.255.250", 1900))
        try:
            while True:
                data, addr = s.recvfrom(4096)
                text = data.decode("utf8", "ignore")
                loc = re.search(r"(?im)^LOCATION:\s*(\S+)", text)
                srv = re.search(r"(?im)^SERVER:\s*(.+)$", text)
                if loc:
                    found[loc.group(1)] = (
                        addr[0],
                        srv.group(1).strip() if srv else "",
                    )
        except socket.timeout:
            pass
        finally:
            s.close()
        if found:
            break
    return found


def fetch(url, data=None, headers=None, timeout=8):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    return urllib.request.urlopen(req, timeout=timeout).read().decode("utf8", "ignore")


def soap(ctrl_url, service, action, args=""):
    body = (
        '<?xml version="1.0"?>'
        '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
        's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
        f"<s:Body><u:{action} xmlns:u=\"urn:schemas-upnp-org:service:{service}:1\">"
        f"{args}</u:{action}></s:Body></s:Envelope>"
    )
    return fetch(
        ctrl_url,
        body.encode(),
        {
            "Content-Type": 'text/xml; charset="utf-8"',
            "SOAPAction": f'"urn:schemas-upnp-org:service:{service}:1#{action}"',
        },
    )


QUERIES = [
    ("WANCommonInterfaceConfig", "GetCommonLinkProperties", ""),
    ("WANIPConnection", "GetStatusInfo", ""),
    ("WANIPConnection", "GetExternalIPAddress", ""),
    ("WANCommonInterfaceConfig", "GetTotalBytesSent", ""),
    ("WANCommonInterfaceConfig", "GetTotalBytesReceived", ""),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bind", default=None, help="local IP to send SSDP from")
    ap.add_argument("--host", default=None, help="skip SSDP, use this IGD host (e.g. 192.168.0.1)")
    args = ap.parse_args()

    if args.host:
        devices = {f"http://{args.host}:1900/igd.xml": (args.host, "")}
    else:
        devices = ssdp_discover(args.bind)

    print(f"IGD devices found: {len(devices)}")
    for loc, (ip, server) in devices.items():
        print(f"  {loc}  from={ip}  server={server!r}")
    if not devices:
        print("No IGD answered. UPnP may be disabled, or send SSDP from the LAN IP.")
        return 1

    loc = next(iter(devices))
    try:
        xml = fetch(loc)
    except Exception as exc:  # noqa: BLE001
        print(f"Could not fetch device description: {exc}")
        return 1

    services = re.findall(
        r"<service>\s*<serviceType>(.*?)</serviceType>\s*<serviceId>(.*?)</serviceId>\s*<controlURL>(.*?)</controlURL>",
        xml,
        re.S,
    )
    base = loc.rsplit("/", 1)[0]
    ctrl = {}
    for stype, _sid, curl in services:
        ctrl[stype.split(":")[-2]] = base + curl

    print("\nServices: " + ", ".join(ctrl) if ctrl else "\nServices: none parsed")

    for service, action, sargs in QUERIES:
        url = ctrl.get(service)
        if not url:
            print(f"\n== {action}: service {service} not exposed")
            continue
        try:
            resp = soap(url, service, action, sargs)
        except Exception as exc:  # noqa: BLE001
            print(f"\n== {action} FAILED: {exc}")
            continue
        fields = re.findall(r"<(\w+)>([^<]*)</\1>", resp)
        print(f"\n== {action}")
        for key, val in fields:
            note = ""
            if "Layer1" in key and val.isdigit():
                note = f"   <- {int(val) / 1e6:g} Mbps; often a placeholder, verify against a measurement"
            print(f"   {key} = {val}{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
