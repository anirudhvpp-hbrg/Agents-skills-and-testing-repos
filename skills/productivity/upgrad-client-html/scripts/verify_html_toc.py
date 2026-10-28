#!/usr/bin/env python3
"""Verify a generated client HTML document before it is rendered or sent.

Checks:
  1. tag balance (a missing </div> silently swallows a whole pane)
  2. per-pane hour reconciliation: sum of session hour cells == the Total row == the KPI, when present
  3. kickoff and total rows are not counted as sessions
  4. mark-tag counts (Retained / Refreshed / New), when a marks column is used
  5. a banned-token scan over the whole file

Usage:
  python verify_html_toc.py DOC.html
  python verify_html_toc.py DOC.html --banned "210 learners" --banned "Copilot in Excel"
  python verify_html_toc.py DOC.html --banned-file banned.txt   # one token per line

Exits 1 on any failure, 0 when every check passes.
"""
import argparse
import re
import sys
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta',
        'param', 'source', 'track', 'wbr'}


class Balance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.tables = 0
        self.rows = 0

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        self.stack.append(tag)
        if tag == 'table':
            self.tables += 1
        if tag == 'tr':
            self.rows += 1

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f'extra </{tag}>')
            return
        if self.stack[-1] == tag:
            self.stack.pop()
            return
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.errors.append(f'unclosed <{self.stack.pop()}> before </{tag}>')
            if self.stack:
                self.stack.pop()
        else:
            self.errors.append(f'stray </{tag}>')


HOUR_CELL = r'<td class="c">([\d.]+)\s*h</td>'
TOTAL_ROW = r'<tr class="tot"><td>Total</td><td class="c">([\d.]+)\s*h</td>'
KPI_HOURS = r'<div class="kn">([\d.]+)</div><div class="kl">hours per learner</div>'
SESSION_CODE = r'<td class="c">(S0|MC\d+|DD\d+|CS\d+|C\d+|R\d+|H\d+)</td>'


def check_panes(s):
    panes = re.split(r'<div class="pane(?: active)?" id="pane-', s)[1:]
    failures = []
    if not panes:
        return ['no panes found (expected div class="pane" id="pane-...")'], []
    report = []
    for p in panes:
        key = p.split('"', 1)[0]
        cells = [float(x) for x in re.findall(HOUR_CELL, p)]
        totals = [float(x) for x in re.findall(TOTAL_ROW, p)]
        kpis = [float(x) for x in re.findall(KPI_HOURS, p)]
        codes = re.findall(SESSION_CODE, p)
        if not totals and not kpis:
            report.append(f'{key:16s} rows={len(codes):3d}  (no totals declared)')
            continue
        # the Total row cell also matches HOUR_CELL, so remove it before summing
        sess_sum = round(sum(cells) - sum(totals), 2)
        stated = totals[0] if totals else kpis[0]
        ok = abs(sess_sum - stated) <= 0.05
        if kpis and totals and abs(kpis[0] - stated) > 0.05:
            failures.append(f'{key}: KPI {kpis[0]} != Total row {stated}')
            ok = False
        if not ok:
            failures.append(f'{key}: session hours {sess_sum} != stated {stated}')
        report.append(f'{key:16s} rows={len(codes):3d} sum={sess_sum:7.1f} stated={stated:7.1f} '
                      f'{"OK" if ok else "MISMATCH"}')
    return failures, report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('doc')
    ap.add_argument('--banned', action='append', default=[])
    ap.add_argument('--banned-file')
    ap.add_argument('--require-marks', action='store_true',
                    help='fail if Retained/Refreshed/New tags are absent')
    args = ap.parse_args()

    s = open(args.doc, encoding='utf-8').read()
    banned = list(args.banned)
    if args.banned_file:
        banned += [l.strip() for l in open(args.banned_file, encoding='utf-8') if l.strip()]

    failures = []

    v = Balance()
    v.feed(s)
    if v.stack:
        failures.append(f'unclosed at end: {v.stack}')
    if v.errors:
        failures.append('tag errors: ' + '; '.join(v.errors[:8]))

    pane_fail, report = check_panes(s)
    failures += pane_fail

    marks = {m: s.count(f'>{m}</span>') for m in ('Retained', 'Refreshed', 'New')}
    if args.require_marks and not all(marks.values()):
        failures.append(f'marks missing: {marks}')

    hits = []
    for b in banned:
        n = s.count(b)
        if n:
            i = s.find(b)
            ctx = re.sub(r'<[^>]+>', ' ', s[max(0, i - 70):i + 70])
            hits.append(f'{b!r} x{n} :: {re.sub(chr(10), " ", ctx).strip()[:120]}')
    if hits:
        failures.append('banned tokens present:\n    ' + '\n    '.join(hits))

    print(f'tables={v.tables} rows={v.rows} chars={len(s)}')
    for line in report:
        print('  ' + line)
    print('  marks:', marks)

    if failures:
        print('\nFAIL')
        for f in failures:
            print('  - ' + f)
        return 1
    print('\nPASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
