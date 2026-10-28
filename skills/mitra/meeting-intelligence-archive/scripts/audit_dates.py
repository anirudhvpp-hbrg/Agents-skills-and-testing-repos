#!/usr/bin/env python3
"""Read-only date and naming audit for the Meeting Intelligence archive.

Compares, for every manifest record: the `date` column, the folder it lives in, the leading yymmdd of its title,
and the `**Date:**` line in the body. Reports what disagrees, plus future or impossible dates and filenames that
have not adopted the convention.

    python audit_dates.py            # summary + up to 10 examples per finding
    python audit_dates.py --all      # every offending row

Exit 0 when nothing structural is wrong, 1 when a record is misfiled (body/column mismatch), future-dated or
impossible, 2 when the manifest is missing. Nothing is written.
"""
import collections
import csv
import os
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(os.environ.get("MITRA_MEETINGS_ARCHIVE")
            or r"C:/Users/aniru/Dropbox/0. AP Persistent AI Brain/Meeting Intelligence")
MANIFEST = ROOT / "meta" / "manifest.csv"
MONTHS = {m: i + 1 for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"])}
ISO = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")
TITLE_YMD = re.compile(r"^\s*(\d{6})\s*[-\u2013\u2014]")
FOLDER_YMD = re.compile(r"^raw/(\d{4})/(\d{2})(\d{2})/")
FOLDER_MONTH = re.compile(r"^raw/(\d{4})/([A-Za-z]+)/")
CONVENTION = re.compile(r"^raw/\d{4}/[A-Z][a-z]+/\d{6}-[a-z0-9-]+\.md$")


def ymd(d: str) -> str | None:
    return d[2:4] + d[5:7] + d[8:10] if ISO.match(d or "") else None


def body_date(text: str) -> str | None:
    m = re.search(r"^\*\*Date:\*\*\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", text, re.M)
    if m and m.group(2).lower() in MONTHS:
        return f"{m.group(3)}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
    m = re.search(r"^\*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})", text, re.M)
    if m:
        return m.group(1)
    m = re.search(r"^date:\s*(\d{4}-\d{2}-\d{2})", text, re.M)
    return m.group(1) if m else None


def main(show_all: bool) -> int:
    if not MANIFEST.exists():
        print(f"no manifest at {MANIFEST}")
        return 2
    rows = list(csv.DictReader(open(MANIFEST, newline="", encoding="utf-8")))
    today = date.today().isoformat()
    buckets = collections.defaultdict(list)

    for r in rows:
        row_date = (r.get("date") or "").strip()
        y = ymd(row_date)
        if not row_date or row_date == "0000-00-00":
            buckets["undated"].append((r, ""))
            continue
        if not y:
            buckets["impossible date"].append((r, row_date))
            continue
        if row_date > today:
            buckets["future date"].append((r, row_date))
        path = r.get("raw_path") or ""
        m = FOLDER_YMD.match(path)
        m2 = FOLDER_MONTH.match(path)
        if m and f"{m.group(1)}{m.group(2)}{m.group(3)}" != y:
            buckets["folder disagrees with date"].append((r, f"folder {m.group(1)}-{m.group(2)}-{m.group(3)}"))
        if not m and not m2:
            buckets["no dated folder"].append((r, path.split("/")[1] if "/" in path else path))
        t = TITLE_YMD.match(r.get("title") or "")
        if t and t.group(1) != y:
            buckets["title disagrees with date"].append((r, f"title {t.group(1)}"))
        raw = ROOT / path
        if raw.exists():
            bd = body_date(raw.read_text(encoding="utf-8", errors="replace")[:4000])
            if bd is None:
                buckets["no date in body"].append((r, ""))
            elif bd != row_date:
                buckets["body disagrees with date"].append((r, f"body {bd}"))
        if path and not CONVENTION.match(path) and not path.startswith("raw/undated/"):
            buckets["not yet convention-shaped"].append((r, path))

    print(f"records {len(rows)}")
    hard = {"future date", "impossible date", "body disagrees with date"}
    for name in ["future date", "impossible date", "body disagrees with date", "folder disagrees with date",
                 "title disagrees with date", "no dated folder", "no date in body", "undated",
                 "not yet convention-shaped"]:
        items = buckets.get(name, [])
        if not items:
            continue
        print(f"{len(items):6d}  {name}")
        for r, detail in (items if show_all else items[:10]):
            extra = f"  [{detail}]" if detail else ""
            print(f"          {r['date']}  {r['raw_path']}{extra}")
        if not show_all and len(items) > 10:
            print(f"          ... {len(items) - 10} more (--all)")

    bad = sum(len(buckets.get(k, [])) for k in hard)
    print("\nOK    every record's date, folder and body agree" if not bad else
          f"\nFAIL  {bad} record(s) misfiled, future-dated or impossible — see references/date-and-naming-integrity.md")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main("--all" in sys.argv))
