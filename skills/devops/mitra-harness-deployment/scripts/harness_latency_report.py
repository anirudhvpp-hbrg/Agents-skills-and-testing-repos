#!/usr/bin/env python3
"""Where a MITRA turn's time went: round-trips x per-call context.

Stdlib only. Reads $HERMES_HOME/logs/gateway.log* and $HERMES_HOME/state.db, and
optionally inventories live CLI sessions. Read-only.

Usage:
    python harness_latency_report.py [--home DIR] [--top N] [--no-host]
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import glob
import os
import re
import sqlite3
import subprocess
import sys

TURN_RE = re.compile(
    r"^(?P<day>\d{4}-\d{2}-\d{2}).*response ready:.*?time=(?P<sec>[\d.]+)s api_calls=(?P<calls>\d+)"
)
ERR_RE = re.compile(r"502|503|500 |timeout|Connection error|APIConnectionError|rate.?limit", re.I)


def home_paths(home: str):
    return os.path.join(home, "logs"), os.path.join(home, "state.db")


def turn_trend(logs: str):
    days = collections.defaultdict(lambda: {"n": 0, "sum": 0.0, "calls": 0, "max": 0.0})
    for path in glob.glob(os.path.join(logs, "gateway.log*")):
        try:
            fh = open(path, "r", encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                m = TURN_RE.match(line)
                if not m:
                    continue
                d = days[m.group("day")]
                d["n"] += 1
                d["sum"] += float(m.group("sec"))
                d["calls"] += int(m.group("calls"))
                d["max"] = max(d["max"], float(m.group("sec")))
    return days


def provider_errors(logs: str):
    per_day = collections.Counter()
    for path in glob.glob(os.path.join(logs, "errors.log*")):
        try:
            fh = open(path, "r", encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                if len(line) > 10 and line[4] == "-" and ERR_RE.search(line):
                    per_day[line[:10]] += 1
    return per_day


def session_context(db: str, top: int):
    if not os.path.exists(db):
        return [], [], []
    try:
        conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        print(f"state.db unreadable: {exc}")
        return [], [], []
    with conn:
        rows = conn.execute(
            "select started_at, api_call_count, input_tokens, cache_read_tokens, "
            "coalesce(title, id), message_count "
            "from sessions where api_call_count > 0"
        ).fetchall()
        sizes = [r[0] for r in conn.execute("select length(prompt) from system_prompts")]
    by_day = collections.defaultdict(lambda: [0, 0, 0])
    per_session = []
    for st, ac, it, cr, title, msgs in rows:
        ctx = (it or 0) + (cr or 0)
        try:
            day = dt.datetime.fromtimestamp(st).strftime("%Y-%m-%d")
        except (TypeError, ValueError, OSError):
            day = "unknown"
        agg = by_day[day]
        agg[0] += 1
        agg[1] += ac
        agg[2] += ctx
        per_session.append((ctx / ac if ac else 0.0, ac, msgs or 0, str(title), day))
    per_session.sort(reverse=True)
    return by_day, per_session[:top], sizes


def live_sessions():
    """Distinct hermes CLI command lines currently running (Windows only)."""
    if os.name != "nt":
        return None
    ps = (
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
        "Where-Object { $_.CommandLine -like '*hermes_cli.main*' } | "
        "Select-Object ProcessId,ParentProcessId,@{n='MB';e={[int]($_.WorkingSetSize/1MB)}},CreationDate | "
        "ConvertTo-Csv -NoTypeInformation"
    )
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            capture_output=True, text=True, timeout=60,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    lines = [ln.strip('"').split('","') for ln in out.strip().splitlines()[1:] if ln.strip()]
    return [ln for ln in lines if len(ln) >= 4]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--home", default=os.environ.get("HERMES_HOME", ""))
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--no-host", action="store_true")
    args = ap.parse_args()
    if not args.home or not os.path.isdir(args.home):
        print("Set HERMES_HOME or pass --home <dir>.")
        return 2
    logs, db = home_paths(args.home)

    trend = turn_trend(logs)
    print("== turns per day (gateway.log*) ==")
    print(f"{'day':12} {'turns':>6} {'avg_s':>9} {'calls':>7} {'s/call':>7} {'max_s':>8}")
    for day in sorted(trend):
        d = trend[day]
        avg = d["sum"] / d["n"]
        calls = d["calls"] / d["n"]
        print(f"{day:12} {d['n']:6d} {avg:9.1f} {calls:7.1f} {avg / calls if calls else 0:7.1f} {d['max']:8.0f}")

    by_day, worst, sizes = session_context(db, args.top)
    print("\n== context tokens per model call (state.db sessions) ==")
    print(f"{'day':12} {'sessions':>9} {'calls':>7} {'tok/call':>10}")
    for day in sorted(by_day):
        n, ac, ctx = by_day[day]
        print(f"{day:12} {n:9d} {ac:7d} {ctx / ac if ac else 0:10,.0f}")

    if worst:
        print("\n== worst sessions by tokens per call ==")
        for ratio, ac, msgs, title, day in worst:
            print(f"{ratio:10,.0f} tok/call  calls={ac:4} msgs={msgs:5}  {day}  {title[:44]}")

    if sizes:
        print("\n== distinct system prompt sizes (chars) ==")
        print(f"min={min(sizes)}  max={max(sizes)}  count={len(sizes)}")

    errs = provider_errors(logs)
    if errs:
        print("\n== provider/connection error lines per day (errors.log*) ==")
        for day in sorted(errs):
            print(f"{day:12} {errs[day]:5d}")

    if not args.no_host:
        live = live_sessions()
        if live is None:
            print("\n== live sessions: not enumerated (non-Windows or PowerShell refused) ==")
        else:
            children = [r for r in live if int(r[2] or 0) > 40]
            print(f"\n== live hermes CLI processes: {len(live)} ({len(children)} sessions with a >40 MB body) ==")
            for r in sorted(live, key=lambda x: int(x[2] or 0), reverse=True)[:12]:
                print(f"  pid={r[0]:>6} parent={r[1]:>6} {int(r[2] or 0):5d} MB  started {r[3]}")

    print("\n== reading ==")
    print("  calls/turn and s/call BOTH matter: more round-trips vs heavier calls are different faults.")
    print("  tokens per call = (input_tokens + cache_read_tokens) / api_call_count; input_tokens alone understates it.")
    print("  falling error counts while turns slow down rule the provider out; say so.")
    print("  NOT MEASURED: provider queueing vs prompt processing, and tool time inside a turn.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
