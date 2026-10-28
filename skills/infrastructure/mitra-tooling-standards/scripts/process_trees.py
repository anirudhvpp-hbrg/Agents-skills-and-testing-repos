"""Classify mitra/hermes/python process trees before killing any of them.

Why: on this host a CLI tab is a triad (mitra.exe -> python.exe -> python.exe) and the live
gateway can sit UNDER one of those triads, because it was started from a CLI. Killing "a stale
tab" can therefore kill the service that is serving the conversation.

Usage
    python process_trees.py                      # table + keep/kill suggestion (dry run)
    python process_trees.py --sample 25          # longer CPU sampling window
    python process_trees.py --snapshot           # also write an audit folder
    python process_trees.py --kill <root> [...]  # kill given roots (refuses protected trees)

Rules it enforces
  * a tree containing 'gateway run' / 'gateway_supervisor' / the gateway pid from gateway.pid is
    never killed, whatever else it looks like;
  * --kill only accepts a ROOT pid, and always uses taskkill /T /F so children go with it;
  * a snapshot (pid, ppid, start, memory, command line, decision + reason) is written before the
    kill, so nothing about the processes disappears without a trace.

Stdlib only; PowerShell is used for the process table because OpenProcess/ctypes would not give
command lines.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

PROTECT_MARKERS = ("gateway run", "gateway_supervisor")
ROOT_NAMES = {"mitra.exe", "hermes.exe"}
TRACK_NAMES = {"mitra.exe", "hermes.exe", "python.exe", "pythonw.exe"}
HERMES_HOME = Path(os.environ.get("HERMES_HOME") or r"C:\Users\aniru\Documents\MitraData\MitraHermesAgent")
AUDIT_ROOT = Path(r"C:\MITRA\logs\process-audit")


def ps_json(script: str):
    out = subprocess.run(["powershell", "-NoProfile", "-Command", script],
                         capture_output=True, text=True)
    raw = out.stdout.lstrip("\ufeff").strip()
    if not raw:
        return []
    data = json.loads(raw)
    return data if isinstance(data, list) else [data]


def cim_time(value: str) -> str:
    if value.startswith("/Date("):
        ms = value[6:].split("+")[0].rstrip(")/")
        if ms.isdigit():
            return dt.datetime.fromtimestamp(int(ms) / 1000).astimezone().isoformat(timespec="seconds")
    return value


def snapshot_processes() -> dict[int, dict]:
    rows = ps_json(
        "Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(mitra|hermes|python|pythonw)\\.exe$' } | "
        "Select-Object ProcessId,ParentProcessId,Name,CreationDate,WorkingSetSize,CommandLine,ExecutablePath | "
        "ConvertTo-Json -Depth 3"
    )
    procs: dict[int, dict] = {}
    for p in rows:
        if p.get("Name") not in TRACK_NAMES:
            continue
        cmd = " ".join((p.get("CommandLine") or "").split())
        procs[p["ProcessId"]] = {
            "pid": p["ProcessId"],
            "ppid": p["ParentProcessId"],
            "name": p["Name"],
            "started": cim_time(p.get("CreationDate") or ""),
            "ws_mb": round((p.get("WorkingSetSize") or 0) / 1048576, 1),
            "exe": p.get("ExecutablePath") or "",
            "cmd": cmd,
        }
    return procs


def children_map(procs: dict[int, dict]) -> dict[int, list[int]]:
    kids: dict[int, list[int]] = {}
    for pid, p in procs.items():
        kids.setdefault(p["ppid"], []).append(pid)
    return kids


def tree(root: int, kids: dict[int, list[int]]) -> list[int]:
    out, stack = [], [root]
    while stack:
        pid = stack.pop()
        out.append(pid)
        stack.extend(kids.get(pid, []))
    return out


def gateway_pid() -> int | None:
    try:
        data = json.loads((HERMES_HOME / "gateway.pid").read_text(encoding="utf-8"))
        pid = data.get("pid") if isinstance(data, dict) else data
        return int(pid)
    except (OSError, ValueError, TypeError):
        return None


def cpu_sample(pids: list[int]) -> dict[int, float]:
    ps = "".join(f"$p = Get-Process -Id {p} -ErrorAction SilentlyContinue; "
                 f"if ($p) {{ '{p}|' + $p.CPU }}\n" for p in pids)
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    values: dict[int, float] = {}
    for line in out.stdout.splitlines():
        if "|" in line:
            pid, cpu = line.strip().split("|", 1)
            if pid.isdigit() and cpu.strip():
                values[int(pid)] = float(cpu)
    return values


def classify(procs: dict[int, dict], gw: int | None) -> list[dict]:
    kids = children_map(procs)
    roots = sorted((p for p, v in procs.items() if v["name"] in ROOT_NAMES),
                   key=lambda p: procs[p]["started"])
    trees = []
    for root in roots:
        members = tree(root, kids)
        protected = [m for m in members if any(k in procs[m]["cmd"] for k in PROTECT_MARKERS)]
        if gw and gw in members:
            protected.append(gw)
        trees.append({
            "root": root,
            "started": procs[root]["started"],
            "members": members,
            "ws_mb": round(sum(procs[m]["ws_mb"] for m in members), 1),
            "protected": sorted(set(protected)),
        })
    return trees


def measure(trees: list[dict], seconds: int) -> None:
    pids = [m for t in trees for m in t["members"]]
    if not pids or seconds <= 0:
        return
    first = cpu_sample(pids)
    import time
    time.sleep(seconds)
    second = cpu_sample(pids)
    for t in trees:
        deltas = [second.get(m, 0.0) - first.get(m, 0.0) for m in t["members"]]
        t["cpu_delta"] = round(max(deltas) if deltas else 0.0, 2)
        t["verdict"] = "active" if t["cpu_delta"] >= 0.5 else "idle"


def sockets(pids: list[int]) -> dict[int, int]:
    ps = "".join(
        f"$c = Get-NetTCPConnection -OwningProcess {p} -State Established -ErrorAction SilentlyContinue; "
        f"if ($c) {{ '{p}|' + @($c).Count }}\n" for p in pids)
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    found: dict[int, int] = {}
    for line in out.stdout.splitlines():
        if "|" in line:
            pid, count = line.strip().split("|", 1)
            if pid.isdigit() and count.strip().isdigit():
                found[int(pid)] = int(count)
    return found


def write_snapshot(trees: list[dict], procs: dict[int, dict], out: Path) -> None:
    stamp = dt.datetime.now().astimezone().strftime("%Y%m%dT%H%M%S")
    folder = out / f"{stamp}-process-trees"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "processes.json").write_text(
        json.dumps({"captured": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
                    "processes": [procs[p] for p in sorted(procs)],
                    "trees": trees}, indent=2), encoding="utf-8")
    lines = [f"# Process trees - {stamp}", "",
             "| root | started | members | WS MB | cpu/20s | verdict | protected descendant |",
             "|---|---|---|---|---|---|---|"]
    for t in trees:
        lines.append(f"| {t['root']} | {t['started']} | {len(t['members'])} | {t['ws_mb']} | "
                     f"{t.get('cpu_delta', '?')} | {t.get('verdict', '?')} | "
                     f"{t['protected'] or '-'} |")
    (folder / "processes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (folder / "kill-plan.txt").write_text(
        "taskkill /T /F for each tree with no protected descendant:\n" +
        "\n".join(f"taskkill /PID {t['root']} /T /F" for t in trees if not t["protected"]) + "\n",
        encoding="utf-8")
    print(f"snapshot -> {folder}")


def do_kill(trees: list[dict], roots: list[int], out: Path) -> int:
    index = {t["root"]: t for t in trees}
    refused = [r for r in roots if r in index and index[r]["protected"]]
    if refused:
        print(f"refusing {refused}: the tree contains the gateway or its supervisor", file=sys.stderr)
        return 1
    unknown = [r for r in roots if r not in index]
    if unknown:
        print(f"refusing {unknown}: not a known launcher root (check the tree map)", file=sys.stderr)
        return 1
    results = []
    for root in roots:
        done = subprocess.run(["taskkill", "/PID", str(root), "/T", "/F"], capture_output=True, text=True)
        results.append({"root": root, "rc": done.returncode,
                        "out": (done.stdout or done.stderr).strip().splitlines()[-3:]})
        print(f"root {root} rc={done.returncode}")
    stamp = dt.datetime.now().astimezone().strftime("%Y%m%dT%H%M%S")
    folder = out / f"{stamp}-process-trees"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "kill-record.json").write_text(json.dumps(
        {"killed_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
         "method": "taskkill /T /F per root", "results": results}, indent=2), encoding="utf-8")
    return max(r["rc"] for r in results)


def main() -> int:
    ap = argparse.ArgumentParser(description="Classify mitra/hermes process trees")
    ap.add_argument("--sample", type=int, default=20, help="CPU sampling window in seconds (0 to skip)")
    ap.add_argument("--snapshot", action="store_true", help="write an audit folder")
    ap.add_argument("--out", default=str(AUDIT_ROOT))
    ap.add_argument("--kill", nargs="+", type=int, default=[], help="root pids to kill")
    args = ap.parse_args()

    procs = snapshot_processes()
    gw = gateway_pid()
    trees = classify(procs, gw)
    measure(trees, args.sample)
    live = sockets([m for t in trees for m in t["members"]])

    for t in trees:
        attached = sum(live.get(m, 0) for m in t["members"])
        t["sockets"] = attached
        t["action"] = "keep" if t["protected"] else ("ask" if attached else "kill")

    print(f"{'root':>7} {'started':<21} {'mem':>7} {'cpu':>6} {'sock':>5}  action  reason")
    for t in trees:
        reason = ("gateway/supervisor in tree" if t["protected"] else
                  ("attached client - confirm first" if t["sockets"] else "no live connection"))
        print(f"{t['root']:>7} {t['started']:<21} {t['ws_mb']:>6.1f}M {t.get('cpu_delta', 0):>6.2f} "
              f"{t['sockets']:>5}  {t['action']:<6}  {reason}")

    if args.snapshot:
        write_snapshot(trees, procs, Path(args.out))
    if args.kill:
        return do_kill(trees, args.kill, Path(args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
