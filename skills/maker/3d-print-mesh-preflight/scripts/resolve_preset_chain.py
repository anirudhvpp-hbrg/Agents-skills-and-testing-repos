#!/usr/bin/env python3
"""Resolve an Orca-family slicer preset's inheritance chain and print effective values.

Orca-family profile trees (Flash Studio Desktop, Orca-Flashforge, OrcaSlicer, vendor rebrands)
keep one JSON per preset that holds ONLY that preset's overrides plus a "name" and an
"inherits" pointer. Reading a single file therefore shows a fraction of the real settings;
this resolves the chain the way the slicer does (first value wins, most specific first).

Examples:
  python resolve_preset_chain.py --app "C:/Program Files/Flashforge/Flash Studio Desktop"
  python resolve_preset_chain.py --app "<app dir>" --filter support
  python resolve_preset_chain.py --app "<app dir>" --preset "0.20mm Standard @FF AD5X" --filter support
  python resolve_preset_chain.py --app "<app dir>" --list AD5X

Stdlib only; no slicer install required beyond its files being readable.
"""

import argparse
import glob
import json
import os
import sys


def profile_roots(app_dir):
    roots = []
    base = os.path.join(app_dir, "resources", "profiles")
    if os.path.isdir(base):
        roots.append(base)
    appdata = os.environ.get("APPDATA")
    if appdata:
        for d in glob.glob(os.path.join(appdata, "Orca-*", "user", "default")):
            if os.path.isdir(d):
                roots.append(d)
    return roots


def load_index(roots):
    """name -> (path, dict). Most specific tree (install resources) wins on collisions."""
    idx = {}
    for root in roots:
        for path in glob.glob(os.path.join(root, "**", "*.json"), recursive=True):
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    data = json.load(fh)
            except (ValueError, OSError):
                continue
            if isinstance(data, dict) and isinstance(data.get("name"), str):
                idx.setdefault(data["name"], (path, data))
    return idx


def scan_array(text, start):
    """Return the bracketed array starting at text[start] == '[', string-aware."""
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(text)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    return None


def active_presets():
    """Read the printer/filament/process triple the app is actually using."""
    appdata = os.environ.get("APPDATA")
    out = []
    if not appdata:
        return out
    for conf in glob.glob(os.path.join(appdata, "Orca-*", "*.conf")):
        try:
            with open(conf, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            continue
        i = text.find('"orca_presets"')
        if i < 0:
            continue
        j = text.find("[", i)
        chunk = scan_array(text, j) if j >= 0 else None
        if not chunk:
            continue
        try:
            out.extend(json.loads(chunk))
        except ValueError:
            continue
    return out


def chain(idx, name):
    order = []
    seen = set()
    cur = name
    while cur:
        if cur in seen:
            order.append(("<loop>", cur, {}))
            break
        if cur not in idx:
            order.append(("<missing>", cur, {}))
            break
        path, data = idx[cur]
        order.append((cur, path, data))
        seen.add(cur)
        cur = data.get("inherits")
    return order


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True, help="slicer install directory")
    ap.add_argument("--preset", help="preset name (default: active process preset)")
    ap.add_argument("--filter", default="", help="only keys containing this substring")
    ap.add_argument("--list", dest="grep", help="list preset names containing this substring")
    args = ap.parse_args()

    roots = profile_roots(args.app)
    if not roots:
        sys.exit("no resources/profiles under: " + args.app)
    idx = load_index(roots)
    if not idx:
        sys.exit("no preset JSON found under: " + ", ".join(roots))

    actives = active_presets()

    if args.grep:
        for name in sorted(idx):
            if args.grep.lower() in name.lower():
                print("%-60s %s" % (name, idx[name][0]))
        return

    if actives:
        print("active presets in use:")
        for p in actives:
            print("  machine=%-32s process=%-38s filament=%s" % (
                p.get("machine", "?"), p.get("process", "?"), p.get("filament", "?")))
        print("")

    name = args.preset
    if not name:
        names = [p.get("process") for p in actives if p.get("process")]
        if not names:
            sys.exit("no active process preset found; pass --preset")
        name = names[0]

    order = chain(idx, name)
    print("chain (most specific first):")
    for nm, path, _ in order:
        print("  " + nm + ("  (" + path + ")" if path else ""))
    print("")

    effective = {}
    for nm, _path, data in order:
        for k, v in data.items():
            effective.setdefault(k, (v, nm))

    if "layer_height" in effective:
        lh, src = effective["layer_height"]
        print("layer_height = %s  (from %s)" % (lh, src))

    needle = args.filter.lower()
    shown = 0
    for k in sorted(effective):
        if needle and needle not in k.lower():
            continue
        if not needle and k in ("type", "name", "from", "inherits", "instantiation",
                                "setting_id", "compatible_printers", "version"):
            continue
        v, src = effective[k]
        print("%-36s = %-16s (from %s)" % (k, v, src))
        shown += 1
    if needle and not shown:
        print("no key matched %r" % args.filter)


if __name__ == "__main__":
    main()
