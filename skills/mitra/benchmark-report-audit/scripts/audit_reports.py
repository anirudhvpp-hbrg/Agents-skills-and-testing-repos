#!/usr/bin/env python3
"""Sanity-check saved evaluation reports before any of their numbers are trusted.

Four subcommands, stdlib only, no schema magic: each prints what it measured and
flags what cannot be true.

    audit_reports.py census  DIR
    audit_reports.py rows    FILE [--path a.b] [--id audio] [--duration seconds]
                                      [--reference ref_words] [--hypothesis hyp_words]
                                      [--wer wer] [--max-wpm 350]
    audit_reports.py pairs   FILE_A [FILE_B]
    audit_reports.py overlap FILE_A FILE_B [--path a.b] [--id audio]

`rows` works on a report whose payload holds a list of row dicts. `pairs` works on a
report whose payload is a flat object mapping reference text to hypothesis text —
the shape a segment exam uses. Both were written against real reports; neither
invents a field that is not in the file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import statistics
import sys
from pathlib import Path

WORD = re.compile(r"[\w\u0900-\u097F\u0C80-\u0CFF']+", re.UNICODE)


def die(msg: str) -> "NoReturn":
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(2)


def load(path: Path, dotted: str | None):
    if not path.is_file():
        die(f"not a file: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not dotted:
        return data
    node = data
    for part in dotted.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            die(f"path '{dotted}' not found in {path.name}")
    return node


def words(text: str) -> list[str]:
    return WORD.findall(text.lower())


def edit_distance(a: list[str], b: list[str]) -> int:
    if not a:
        return len(b)
    prev = list(range(len(b) + 1))
    for i, tok in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, other in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (tok != other))
        prev = cur
    return prev[-1]


def sha12(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def cmd_census(args) -> int:
    root = Path(args.dir)
    if not root.is_dir():
        die(f"not a directory: {root}")
    files = sorted(p for p in root.rglob("*") if p.is_file())
    if not files:
        print("no files")
        return 0
    print(f"{'bytes':>10}  {'sha256':12}  {'shape':22}  file")
    total = 0
    for p in files:
        total += p.stat().st_size
        shape = "-"
        if p.suffix.lower() == ".json":
            try:
                obj = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(obj, dict):
                    nested = sum(1 for v in obj.values() if isinstance(v, (dict, list)))
                    shape = f"dict {len(obj)} keys"
                    if nested == len(obj) and nested:
                        shape += " (nested only)"
                elif isinstance(obj, list):
                    shape = f"list {len(obj)} items"
                else:
                    shape = type(obj).__name__
            except Exception as exc:  # noqa: BLE001 - a broken file is a finding
                shape = f"unreadable: {type(exc).__name__}"
        print(f"{p.stat().st_size:10d}  {sha12(p):12}  {shape:22}  {p.relative_to(root)}")
    print(f"\n{len(files)} files, {total} bytes")
    return 0


def cmd_rows(args) -> int:
    payload = load(Path(args.file), args.path)
    rows = payload
    if isinstance(payload, dict):
        rows = payload.get("rows", payload)
    if not isinstance(rows, list) or not rows:
        die("no row list found; pass --path if it is nested")

    print(f"{'row':<34} {'sec':>5} {'ref':>7} {'hyp':>7} {'wer':>6} {'wpm':>8}  flag")
    plausible: list[float] = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        ident = str(r.get(args.id, "?"))[:34]
        sec = r.get(args.duration)
        ref = r.get(args.reference)
        hyp = r.get(args.hypothesis)
        wer = r.get(args.wer)
        wpm = None
        if isinstance(sec, (int, float)) and sec and isinstance(ref, (int, float)):
            wpm = ref / (sec / 60.0)
        flag = ""
        if wpm is not None and wpm > args.max_wpm:
            flag = f"IMPOSSIBLE reference ({wpm:.0f} wpm)"
        else:
            if isinstance(wer, (int, float)):
                plausible.append(float(wer))
        print(
            f"{ident:<34} {sec if sec is not None else '-':>5} "
            f"{ref if ref is not None else '-':>7} {hyp if hyp is not None else '-':>7} "
            f"{wer if wer is not None else '-':>6} "
            f"{(f'{wpm:.0f}' if wpm is not None else '-'):>8}  {flag}"
        )
    print()
    if plausible:
        print(f"plausible rows: {len(plausible)}  mean WER {statistics.fmean(plausible):.3f}")
    if len(plausible) < len(rows):
        print(f"dropped as unscoreable: {len(rows) - len(plausible)}")
    return 0


def pair_stats(mapping: dict) -> tuple[int, int, list[float], float]:
    wers, ratios, exact = [], [], 0
    for ref, hyp in mapping.items():
        a, b = words(str(ref)), words(str(hyp))
        if not a:
            continue
        wers.append(edit_distance(a, b) / len(a))
        ratios.append(len(b) / len(a))
        if a == b:
            exact += 1
    return len(wers), exact, wers, (statistics.fmean(ratios) if ratios else 0.0)


def cmd_pairs(args) -> int:
    pa = Path(args.file_a)
    a = load(pa, args.path)
    if not isinstance(a, dict) or not all(isinstance(v, str) for v in a.values()):
        die("first file is not a flat {reference: hypothesis} object")
    n, exact, wers, ratio = pair_stats(a)
    print(f"{pa.name}")
    print(f"  entries        {len(a)}")
    print(f"  comparable     {n}")
    print(f"  exact          {exact}  ({100 * exact / max(n, 1):.1f}%)")
    print(f"  mean word WER  {statistics.fmean(wers):.4f}")
    print(f"  median         {statistics.median(wers):.4f}")
    print(f"  hyp/ref length {ratio:.3f}")

    if args.file_b:
        pb = Path(args.file_b)
        b = load(pb, args.path)
        if not isinstance(b, dict) or not all(isinstance(v, str) for v in b.values()):
            die("second file is not a flat {reference: hypothesis} object")
        n2, exact2, wers2, ratio2 = pair_stats(b)
        print(f"\n{pb.name}")
        print(f"  entries        {len(b)}")
        print(f"  comparable     {n2}")
        print(f"  exact          {exact2}  ({100 * exact2 / max(n2, 1):.1f}%)")
        print(f"  mean word WER  {statistics.fmean(wers2):.4f}")
        print(f"  median         {statistics.median(wers2):.4f}")
        print(f"  hyp/ref length {ratio2:.3f}")

        shared = set(a) & set(b)
        print(f"\npaired set: {len(shared)} keys in common"
              f" ({'identical set' if len(shared) == len(a) == len(b) else 'DIFFERENT sets'})")
        better = worse = same = 0
        for key in shared:
            wa, wb = words(a[key]), words(b[key])
            ra, rb = words(key), None
            if not ra:
                continue
            sa = edit_distance(ra, wa) / len(ra)
            sb = edit_distance(ra, wb) / len(ra)
            if sb < sa - 1e-9:
                better += 1
            elif sb > sa + 1e-9:
                worse += 1
            else:
                same += 1
        print(f"per segment: better {better}  worse {worse}  unchanged {same}")
    return 0


def cmd_overlap(args) -> int:
    def ids(path: Path, dotted: str | None) -> set[str]:
        payload = load(path, dotted)
        rows = payload.get("rows", payload) if isinstance(payload, dict) else payload
        if not isinstance(rows, list):
            if isinstance(payload, dict) and any(
                isinstance(v, dict) and "rows" in v for v in payload.values()
            ):
                die(f"{path.name}: nested blocks found; pass --path-a / --path-b "
                    f"(one of {', '.join(k for k, v in payload.items() if isinstance(v, dict))})")
            die(f"{path.name}: no row list")
        return {str(r.get(args.id)) for r in rows if isinstance(r, dict) and args.id in r}

    a = ids(Path(args.file_a), args.path_a or args.path)
    b = ids(Path(args.file_b), args.path_b or args.path)
    shared = a & b
    print(f"{Path(args.file_a).name}: {len(a)} ids")
    print(f"{Path(args.file_b).name}: {len(b)} ids")
    print(f"overlap by '{args.id}': {len(shared)}")
    if shared:
        for item in sorted(shared)[:10]:
            print(f"  - {item}")
    if len(shared) < min(len(a), len(b)):
        print("VERDICT: the two reports do not score the same population; "
              "their headline means cannot be compared.")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("census", help="inventory a folder of reports")
    c.add_argument("dir")
    c.set_defaults(func=cmd_census)

    r = sub.add_parser("rows", help="per-row derived rates, flagging impossible references")
    r.add_argument("file")
    r.add_argument("--path", default=None)
    r.add_argument("--id", default="audio")
    r.add_argument("--duration", default="seconds")
    r.add_argument("--reference", default="ref_words")
    r.add_argument("--hypothesis", default="hyp_words")
    r.add_argument("--wer", default="wer")
    r.add_argument("--max-wpm", type=float, default=350.0)
    r.set_defaults(func=cmd_rows)

    p = sub.add_parser("pairs", help="score a {reference: hypothesis} map, optionally against a second round")
    p.add_argument("file_a")
    p.add_argument("file_b", nargs="?")
    p.add_argument("--path", default=None)
    p.set_defaults(func=cmd_pairs)

    o = sub.add_parser("overlap", help="do two reports score the same rows?")
    o.add_argument("file_a")
    o.add_argument("file_b")
    o.add_argument("--path", default=None, help="dotted path used for both files")
    o.add_argument("--path-a", default=None, help="dotted path for the first file only")
    o.add_argument("--path-b", default=None, help="dotted path for the second file only")
    o.add_argument("--id", default="audio")
    o.set_defaults(func=cmd_overlap)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
