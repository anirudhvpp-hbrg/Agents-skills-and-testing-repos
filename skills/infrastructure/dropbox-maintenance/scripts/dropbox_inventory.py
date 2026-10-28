#!/usr/bin/env python3
"""One-pass inventory of a Dropbox sync root. Stdlib only.

Why this exists: every separate `find`/`du` question is another full traversal, and two of them
in one foreground call exceed the tool limit on a 500k-entry tree. This walk answers counts,
bytes, size bands, per-day and per-hour write volume, cache-class counters, conflicts, WAL
inventory, placeholders and the largest files in one pass, and writes one JSON.

    python dropbox_inventory.py [root] [--out inventory.json] [--no-attributes]

The walk prunes cache/git interiors and counts them as a class; the attribute pass stats every
file (skip it with --no-attributes on a very slow volume). Same shape as the walk used for the
2026-10 Dropbox diagnostic; re-check the first run against `dbagent status` before quoting.
"""
import json
import os
import sys
import time
from collections import Counter, defaultdict

CACHE = {"node_modules", ".venv", "venv", "dist", "build", "target", ".next",
         "__pycache__", ".pytest_cache", ".mypy_cache"}
RECALL = 0x400000      # FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS
OFFLINE = 0x1000       # FILE_ATTRIBUTE_OFFLINE
BANDS = [(1 << 10, "<1KB"), (4 << 10, "1-4KB"), (16 << 10, "4-16KB"),
         (256 << 10, "16-256KB"), (1 << 20, "0.25-1MB"), (1 << 62, ">1MB")]


def band(n):
    for limit, name in BANDS:
        if n < limit:
            return name
    return ">1MB"


def main() -> int:
    root = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") \
        else os.path.expanduser("~/Dropbox")
    out = "inventory.json"
    if "--out" in sys.argv:
        out = sys.argv[sys.argv.index("--out") + 1]
    attrs = "--no-attributes" not in sys.argv

    top_files, top_bytes, conflicts = Counter(), Counter(), Counter()
    per_day, per_day_bytes = Counter(), Counter()
    per_hour_bytes = Counter()
    per_band = Counter()
    ext_bytes = Counter()
    cache_dirs, cache_files, cache_bytes = Counter(), Counter(), Counter()
    wal, biggest, jsonl = [], [], []
    day_top = defaultdict(lambda: [0, 0])
    hyd_files = hyd_bytes = deh_files = deh_bytes = 0
    errors = 0
    t0 = time.time()

    for dirpath, dirnames, filenames in os.walk(root):
        keep = []
        for d in dirnames:
            low = d.lower()
            if low == ".git" or low in CACHE:
                p = os.path.join(dirpath, d)
                n = b = 0
                for dp, _dn, fn in os.walk(p):
                    for f in fn:
                        try:
                            n += 1
                            b += os.stat(os.path.join(dp, f), follow_symlinks=False).st_size
                        except OSError:
                            pass
                cache_dirs[low] += 1
                cache_files[low] += n
                cache_bytes[low] += b
            else:
                keep.append(d)
        dirnames[:] = keep

        rel = os.path.relpath(dirpath, root)
        parts = rel.split(os.sep)
        top = parts[0] if len(parts) > 1 else "<root>"

        for f in filenames:
            p = os.path.join(dirpath, f)
            try:
                st = os.stat(p, follow_symlinks=False)
            except OSError:
                errors += 1
                continue
            size = st.st_size
            top_files[top] += 1
            top_bytes[top] += size
            per_band[band(size)] += 1
            ext = os.path.splitext(f)[1].lower()[:12] or "<none>"
            ext_bytes[ext] += size
            try:
                day = time.strftime("%Y-%m-%d", time.localtime(st.st_mtime))
                hour = time.strftime("%Y-%m-%d %H", time.localtime(st.st_mtime))
            except (OSError, ValueError, OverflowError):
                day, hour = "invalid-mtime", "invalid-mtime"
            per_day[day] += 1
            per_day_bytes[day] += size
            per_hour_bytes[hour] += size
            d = day_top[(day, top)]
            d[0] += 1
            d[1] += size
            low = f.lower()
            if "conflicted copy" in low:
                conflicts[top] += 1
            if low.endswith(".db-wal") or low.endswith(".db-shm"):
                wal.append((p, size))
            if low.endswith(".jsonl") and size > 100 * 1024 * 1024:
                jsonl.append((p, size))
            if size > 100 * 1024 * 1024:
                biggest.append((p, size))
            if attrs:
                a = getattr(st, "st_file_attributes", 0)
                if a & (RECALL | OFFLINE):
                    deh_files += 1
                    deh_bytes += size
                else:
                    hyd_files += 1
                    hyd_bytes += size

    doc = {
        "root": root,
        "scanned_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "seconds": round(time.time() - t0, 1),
        "errors": errors,
        "total_files": sum(top_files.values()),
        "total_bytes": sum(top_bytes.values()),
        "per_top": [{"folder": k, "files": top_files[k], "bytes": top_bytes[k],
                     "conflicts": conflicts.get(k, 0)}
                    for k in sorted(top_bytes, key=lambda x: -top_bytes[x])],
        "size_bands": dict(per_band),
        "ext_top": [[k, ext_bytes[k]] for k in sorted(ext_bytes, key=lambda x: -ext_bytes[x])[:25]],
        "per_day": dict(sorted(per_day.items())),
        "per_day_bytes": dict(sorted(per_day_bytes.items())),
        "hour_bytes_top": dict(sorted(per_hour_bytes.items(), key=lambda kv: -kv[1])[:30]),
        "day_top": {f"{k[0]}|{k[1]}": v for k, v in sorted(day_top.items())},
        "cache_classes": {k: {"dirs": cache_dirs[k], "files": cache_files[k], "bytes": cache_bytes[k]}
                          for k in sorted(cache_files, key=lambda x: -cache_files[x])},
        "cache_files_total": sum(cache_files.values()),
        "wal_shm": {"count": len(wal), "bytes": sum(w[1] for w in wal),
                    "largest": sorted(wal, key=lambda x: -x[1])[:10]},
        "jsonl_over_100mb": len(jsonl),
        "largest_files": sorted(biggest, key=lambda x: -x[1])[:40],
        "hydration": {"hydrated_files": hyd_files, "hydrated_bytes": hyd_bytes,
                      "dehydrated_files": deh_files, "dehydrated_bytes": deh_bytes},
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1)

    gb = 1e9
    print(f"{doc['total_files']:,} entries  {doc['total_bytes']/gb:.1f} GB logical"
          f"  ({deh_bytes/gb:.1f} GB online-only)  {doc['seconds']}s  errors={errors}")
    print(f"cache trees: {doc['cache_files_total']:,} files in {sum(cache_dirs.values())} dirs")
    print("top folders by bytes:")
    for r in doc["per_top"][:12]:
        print(f"  {r['files']:8,} {r['bytes']/gb:8.2f} GB  {r['folder']}")
    print(f"wal/shm {len(wal)}  jsonl>100MB {len(jsonl)}  conflicts {sum(conflicts.values())}")
    print(f"-> {out}   (attribute pass {'on' if attrs else 'off'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
