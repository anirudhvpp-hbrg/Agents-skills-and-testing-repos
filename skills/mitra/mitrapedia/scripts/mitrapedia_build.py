#!/usr/bin/env python3
"""Mitrapedia builder v1.3.

One canonical source (a JSON data file) -> two self-contained HTML editions of one article:
  unabridged (full evidence apparatus) and normal (no evidence section, no citations, no pointers to either).
Generic: knows nothing about any subject. Standard library only.

  python mitrapedia_build.py data.json -o OUTDIR      validate, then write BOTH editions: OUTDIR/<meta.filename> (normal) and OUTDIR/<stem> - Unabridged.html
  python mitrapedia_build.py data.json --check        validate only (no file written)
  python mitrapedia_build.py data.json -o OUTDIR --render-png shot.png   also screenshot via Chrome

Exit code 0 = built/valid, 1 = validation errors (nothing written), 2 = usage error.
Schema: references/data-schema.md
"""
import argparse, datetime as dt, hashlib, html, json, math, os, re, subprocess, sys

VERSION = '1.3'
RELEASE = ['Draft reconstruction', 'Evidence-incomplete', 'Internally reviewed', 'Source-verified', 'Authoritative']
PAL = {'gray': '#5f6368', 'blue': '#2a4f9e', 'orange': '#a85a00', 'purple': '#6b3f98', 'green': '#0f6b55',
       'red': '#b3261e', 'light': '#eaf0fb', 'amber': '#fde4c8', 'mid': '#6f96d8', 'pale': '#c3d3ef'}
esc = html.escape
BRIT = re.compile(r"(?i)\b(?:decarbonis\w*|programme\w*|optimis\w*|organis\w*|modell(?:ing|ed)|utilis\w*|customis\w*|centre\w*|"
                  r"artefact\w*|normalis\w*|analys(?:e|ed|ing)|enrolment|per cent|colour\w*|behaviour\w*|defence|licence|"
                  r"judgement|catalogue|favour\w*|labour|finalis\w*|summaris\w*|prioritis\w*|recognis\w*|specialis(?:e|ed|ing|ation)|"
                  r"minimis\w*|maximis\w*|realis(?:e|ed|ing|ation)|sceptic\w*|whilst)\b")
SECRET = re.compile(r"(?i)(client_secret|api[_-]?key\s*[:=]|password\s*[:=]|passwd|secret\s*[:=]|bearer\s+[a-z0-9._-]{12,}|AKIA[0-9A-Z]{12,}|-----BEGIN)")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}")
PHONE = re.compile(r"(?:\+\d{1,3}[\s-]?\d{3,5}[\s-]?\d{3,6}|\b\d{5}[ -]\d{5}\b|\b\d{3}[ -]\d{3}[ -]\d{4}\b)")
ACRO = re.compile(r"\b[A-Z]{2,6}\b")
ACRO_OK = {'US', 'AM', 'PM', 'IST', 'HTML', 'SVG', 'JSON', 'MD', 'ID', 'OK', 'URL', 'TOC'}
BAD_NAME = re.compile(r"(?i)(unabridged|shareable|final|edition|\bv\d|\d{4}-\d{2}-\d{2})")
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


# Source-method language: allowed in sections marked "audit": true, not in the narrative (writing-doctrine.md).
METHOD = re.compile(r"(?i)\b(?:transcripts?|recordings?|speaker labels?|speakers?|mailbox|gmail|connectors?|extraction process|"
                    r"quiet (?:stretch|period)|source dump|material reviewed|reading of the|"
                    r"we (?:found|examined|reviewed|searched)|(?:was|were|is|are) (?:not )?(?:found|located|retrieved)|not (?:found|located)|"
                    r"(?:the|this) (?:author|agent|researcher)|(?:this|the) (?:article|section|wiki|page)\b|search(?:ed|es)?\b|"
                    r"reconstruct(?:ion|ed)|the reader should|unidentified|individual (?:responsibility|attribution)|attributed to the (?:room|participants)|"
                    r"on (?:the )?owner'?s? instruction|(?:a|the) (?:message|email|e-mail) (?:said|stated|noted|suggests?)|wording of (?:the|a) (?:message|email)|"
                    r"(?:the|this) (?:document|file|design|email|message|correspondence) (?:records|says|states|notes|shows|calls)|rationale (?:was|is) not found|"
                    r"(?:thanked|acknowledged) (?:upGrad|the)|nothing (?:had been )?received)\b")


def narrative_strings(data):
    """Yield (where, text) for every string that is narrative, not audit record."""
    m = data['meta']
    for p_ in m['lead']:
        yield 'lead', p_
    yield 'status_banner', m['status_banner']
    yield 'distribution_note', m['distribution_note']
    if m.get('distribution_note_normal'):
        yield 'distribution_note_normal', m['distribution_note_normal']
    for sec in data.get('infobox', []):
        for l, v in sec['rows']:
            yield f'infobox {l}', v
    for e in data['timeline']:
        yield f'timeline {e["iso"]}', e['text']
    for x in data['decisions']:
        for k in ('decision', 'rationale', 'position', 'status', 'by', 'when'):
            if x.get(k):
                yield f'decision {x["decision"]} {k}', x[k]

    def blocks(bs, where):
        for b in bs:
            t = b['type']
            if t == 'pair':
                yield from blocks(b['blocks'], where)
            elif t == 'p' or t == 'callout':
                yield where, b['text']
            elif t == 'ul':
                for i in b['items']:
                    yield where, i
            elif t == 'table':
                for c in b['headers']:
                    yield where, c
                for r in b['rows']:
                    for c in (r['cells'] if isinstance(r, dict) else r):
                        yield where, c
    for sec in data['sections']:
        if sec.get('audit'):
            continue
        yield f'heading {sec["id"]}', sec['title']
        yield from blocks(sec.get('blocks', []), f'section {sec["id"]}')
    for f in data['figures']:
        yield f'figure {f["id"]} caption', f['caption']
        if f.get('note'):
            yield f'figure {f["id"]} note', f['note']


def col(c):
    return PAL.get(c, c)


def lum(hexc):
    h = hexc.lstrip('#')
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def ink(fill):
    return '#ffffff' if contrast(col(fill), '#ffffff') >= 4.5 else '#202122'


class Ctx:
    """Render context: citation numbering, figure numbering, collected problems."""

    def __init__(s, data, order=None, edition='full'):
        s.d = data
        s.edition = edition
        s.order = order or [x['id'] for x in data.get('sources', [])]
        s.src_no = {sid: i + 1 for i, sid in enumerate(s.order)}
        s.used = set()
        s.first = []
        s.fig_no = {}
        n = 0

        def walk(blocks):
            nonlocal n
            for b in blocks:
                if skip(b):
                    continue
                if b['type'] == 'pair':
                    walk(b['blocks'])
                elif b['type'] == 'figure':
                    n += 1
                    s.fig_no[b['id']] = n
        skip = lambda b: edition == 'normal' and b.get('full_only')
        for sec in data['sections']:
            if edition == 'normal' and sec.get('audit'):
                continue
            walk(sec.get('blocks', []))
        if data['meta'].get('lead_figure'):
            for k in list(s.fig_no):
                s.fig_no[k] += 1
            s.fig_no[data['meta']['lead_figure']] = 1
        s.errors, s.warns = [], []
        s.figs = {f['id']: f for f in data.get('figures', [])}

    def cite(s, sid):
        if s.edition == 'normal':
            return ''
        if sid not in s.src_no:
            s.errors.append(f'unresolved citation: {sid}')
            return '<sup class="r">[?]</sup>'
        if sid not in s.used:
            s.first.append(sid)
        s.used.add(sid)
        n = s.src_no[sid]
        return f'<sup class="r"><a href="#ref-{n}" aria-label="source {n}">[{n}]</a></sup>'


def mk(text, ctx):
    t = esc(str(text))
    t = re.sub(r'\[\[full:(.*?)\]\]', (lambda m: m.group(1)) if ctx.edition == 'full' else (lambda m: ''), t, flags=re.S)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'\{\{s:([^}]+)\}\}', lambda m: ''.join(ctx.cite(i.strip()) for i in m.group(1).split(',')), t)

    def fig(m):
        i = m.group(1)
        if i not in ctx.fig_no:
            ctx.errors.append(f'unresolved figure reference: {i}')
            return 'Figure ?'
        return f'<a href="#fig-{i}">Figure {ctx.fig_no[i]}</a>'
    return re.sub(r'\{\{f:([^}]+)\}\}', fig, t)


# ---------------------------------------------------------------- figures
def svg(w, h, body, fid, alt):
    return (f'<svg viewBox="0 0 {w:g} {h:g}" width="100%" style="max-width:{w:g}px" role="img" aria-labelledby="t-{fid}">'
            f'<title id="t-{fid}">{esc(alt)}</title>{body}</svg>')


def R(x, y, w, h, fill, tip='', rx=0):
    t = f'<title>{esc(tip)}</title>' if tip else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" fill="{col(fill)}" rx="{rx}">{t}</rect>'


def T(x, y, s, anchor='start', size=12, bold=False, fill='#202122'):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{"700" if bold else "400"}" fill="{col(fill)}">{esc(s)}</text>')


def legend(items):
    if not items:
        return ''
    return '<ul class="leg">' + ''.join(f'<li><i style="background:{col(i["color"])}"></i>{esc(i["label"])}</li>' for i in items) + '</ul>'


def width_of(s, size=12):
    return len(s) * size * 0.56


def f_stacked(f, ctx):
    d = f['data']
    rows = d['rows']
    g = max(width_of(r['label']) for r in rows) + 14
    mx = max(r['total'] for r in rows)
    sc = 420 / mx
    unit = d.get('unit', '')
    b = ''
    step = d.get('grid', 10)
    for k in range(step, int(mx) + 1, step):
        b += f'<line x1="{g + k * sc:.1f}" y1="14" x2="{g + k * sc:.1f}" y2="{20 + len(rows) * 44}" stroke="#d9d9d9"/>' + T(g + k * sc, 36 + len(rows) * 44, f'{k} {unit}', 'middle', 10)
    for i, r in enumerate(rows):
        y = 20 + i * 44
        b += T(0, y + 19, r['label'], bold=True)
        x = g
        for sgm in r['segments']:
            b += R(x, y, sgm['value'] * sc, 28, sgm['color'], f"{sgm.get('name', '')} {sgm['value']:g} {unit}")
            if sgm['value'] * sc > 26 and d.get('values', True):
                b += T(x + sgm['value'] * sc / 2, y + 19, f"{sgm['value']:g}", 'middle', 11, True, ink(sgm['color']))
            x += sgm['value'] * sc
        b += T(x + 6, y + 19, f"{r['total']:g} {unit}", bold=True)
    return svg(g + 420 + 90, 46 + len(rows) * 44, b, f['id'], f['alt'])


def f_bars(f, ctx):
    d = f['data']
    it = d['items']
    g = max(width_of(i['label']) for i in it) + 14
    mx = max(i['value'] for i in it)
    sc = d.get('scale', 24) if mx * d.get('scale', 24) < 360 else 360 / mx
    unit = d.get('unit', '')
    b = ''
    for i, x in enumerate(it):
        y = 6 + i * 26
        b += T(0, y + 15, x['label']) + R(g, y, x['value'] * sc, 20, x['color'], f"{x['label']}: {x['value']:g} {unit}")
        b += T(g + x['value'] * sc + 6, y + 15, f"{x['value']:g} {unit}", bold=True)
    return svg(g + mx * sc + 80, 12 + len(it) * 26, b, f['id'], f['alt'])


def f_range(f, ctx):
    d = f['data']
    it = d['items']
    g = max(width_of(i['label']) for i in it) + 14
    sc = d.get('scale', 20)
    b = ''
    for i, x in enumerate(it):
        y = 8 + i * 30
        b += T(0, y + 16, x['label']) + R(g, y, x['low'] * sc, 22, x['color'], f"{x['label']}: {x['low']}-{x['high']}")
        if x['high'] > x['low']:
            b += f'<rect x="{g + x["low"] * sc:.1f}" y="{y}" width="{(x["high"] - x["low"]) * sc:.1f}" height="22" fill="{col(x["color"])}" opacity="0.45"/>'
        lab = f"{x['low']}-{x['high']}" if x['high'] > x['low'] else (f"about {x['low']}" if x.get('approx') else f"{x['low']}")
        b += T(g + x['high'] * sc + 6, y + 16, lab, bold=True)
    mx = max(x['high'] for x in it)
    return svg(g + mx * sc + 90, 16 + len(it) * 30, b, f['id'], f['alt'])


def f_paired(f, ctx):
    d = f['data']
    gs = d['groups']
    sc = d.get('scale', 7)
    g = max(width_of(x['label'], 12) for x in gs) + 30
    g = max(g, max(width_of(x.get('sub', ''), 10) for x in gs) + 30)
    b = ''
    mx = 0
    for i, x in enumerate(gs):
        y = 10 + i * 62
        b += T(0, y + 16, x['label'], bold=True) + T(0, y + 32, x.get('sub', ''), size=10, fill='gray')
        for k, (key, c) in enumerate((('a', d['colors'][0]), ('b', d['colors'][1]))):
            v = x[key]['value']
            b += R(g, y + k * 24, v * sc, 20, c, f"{x[key]['note']}: {v:g}")
            b += T(g + v * sc + 6, y + k * 24 + 15, f"{v:g} {d.get('unit', '')} ({x[key]['note']})", size=11)
            mx = max(mx, v * sc + width_of(f"{v:g} {d.get('unit', '')} ({x[key]['note']})", 11))
    return svg(g + mx + 20, 20 + len(gs) * 62, b, f['id'], f['alt'])


def f_gantt(f, ctx):
    d = f['data']
    it = d['items']
    g = max(width_of(i['label']) for i in it) + 14
    sc = 60
    mx = math.ceil(max(i['high'] for i in it))
    b = ''
    for w in range(mx + 1):
        b += f'<line x1="{g + w * sc}" y1="10" x2="{g + w * sc}" y2="{14 + len(it) * 34}" stroke="#e3e3e3"/>' + T(g + w * sc, 28 + len(it) * 34, f"{d.get('unit', 'wk')} {w}", 'middle', 10)
    for i, x in enumerate(it):
        y = 16 + i * 34
        b += T(0, y + 16, x['label'], bold=True) + R(g, y, x['low'] * sc, 22, x['color'], f"{x['label']}: {x['low']}-{x['high']}")
        if x['high'] > x['low']:
            b += f'<rect x="{g + x["low"] * sc}" y="{y}" width="{(x["high"] - x["low"]) * sc}" height="22" fill="{col(x["color"])}" opacity="0.45"/>'
        b += T(g + x['high'] * sc + 6, y + 16, f"{x['low']}-{x['high']}" if x['high'] > x['low'] else f"about {x['low']}", size=11)
    return svg(g + mx * sc + 90, 40 + len(it) * 34, b, f['id'], f['alt'])


def f_ladder(f, ctx):
    it = f['data']['items']
    b = ''
    for i, x in enumerate(it):
        X = 6 + i * 168
        b += R(X, 8, 158, 66, x['color'], x['label'], 4) + T(X + 79, 34, x['label'], 'middle', 14, True, ink(x['color'])) + T(X + 79, 56, x['sub'], 'middle', 10.5, False, ink(x['color']))
    return svg(6 + len(it) * 168, 84, b, f['id'], f['alt'])


def chip_counts(f):
    cnt = {}
    for it in f['data']['items']:
        cnt[it['status']] = cnt.get(it['status'], 0) + 1
    return cnt


def f_chips(f, ctx):
    d = f['data']
    cm = {l['status']: l for l in d['legend']}
    cnt = chip_counts(f)
    ch = ''.join(f'<li style="background:{col(cm[i["status"]]["color"])};color:{ink(cm[i["status"]]["color"])}">{esc(i["text"])} <span class="sr">({esc(cm[i["status"]]["label"])})</span></li>' for i in d['items'])
    lg = [{'color': l['color'], 'label': f"{l['label']} ({cnt.get(l['status'], 0)})"} for l in d['legend']]
    return f'<ul class="chips">{ch}</ul>' + legend(lg)


def f_donut(f, ctx):
    d = f['data']
    if 'from_chips' in d:
        src = ctx.figs[d['from_chips']]
        cnt = chip_counts(src)
        parts = [{'label': l['label'], 'value': cnt.get(l['status'], 0), 'color': l['color']} for l in src['data']['legend']]
    else:
        parts = d['parts']
    tot = sum(p['value'] for p in parts)
    r, C, off, b = 62, 2 * math.pi * 62, 0, '<g transform="rotate(-90 85 85)" fill="none" stroke-width="26">'
    for p in parts:
        L = C * p['value'] / tot
        b += f'<circle cx="85" cy="85" r="62" stroke="{col(p["color"])}" stroke-dasharray="{L:.2f} {C - L:.2f}" stroke-dashoffset="{-off:.2f}"><title>{esc(p["label"])} {p["value"]}</title></circle>'
        off += L
    b += '</g>' + T(85, 82, d.get('center', str(tot)), 'middle', 22, True) + T(85, 100, d.get('center_sub', ''), 'middle', 11)
    return svg(170, 170, b, f['id'], f['alt']) + legend([{'color': p['color'], 'label': f"{p['label']} {p['value']}"} for p in parts])


def f_heat(f, ctx):
    d = f['data']
    h = '<table class="wikitable heat"><thead><tr><th scope="col">' + esc(d.get('corner', '')) + '</th>' + ''.join(f'<th scope="col">{esc(c)}</th>' for c in d['cols']) + '</tr></thead><tbody>'
    lab = d.get('labels', {'own': 'Owns', 'not': 'Does not own'})
    for ri, r in enumerate(d['rows']):
        h += f'<tr><th scope="row">{esc(r)}</th>'
        for ci in range(len(d['cols'])):
            v = d['cells'].get(f'{ri},{ci}', '')
            h += f'<td class="{v or "none"}">{esc(lab.get(v, "not specified"))}</td>'
        h += '</tr>'
    return h + '</tbody></table>'


def f_flow(f, ctx):
    d = f['data']
    NW, NH, G = 142, 54, 34
    src, snk, lanes = d.get('source'), d.get('sink'), d['lanes']
    for node in [n for l in lanes for n in l['nodes']] + ([src] if src else []) + ([snk] if snk else []):
        for line in node['text'].split('|'):
            if width_of(line, 11) > NW - 8:
                ctx.errors.append(f"figure {f['id']}: node text '{line}' too wide for its box")
    x0 = 10 + (NW + 46 if src else 0)
    maxn = max(len(l['nodes']) for l in lanes)
    xend = x0 + maxn * NW + (maxn - 1) * G
    sx = xend + 46
    W = (sx + NW + 10) if snk else xend + 10
    LH = 86
    H = 34 + len(lanes) * LH
    b = '<defs><marker id="ah-%s" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#54595d"/></marker></defs>' % f['id']
    ar = lambda x1, y1, x2, y2: f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#54595d" stroke-width="1.5" marker-end="url(#ah-{f["id"]})"/>'

    def node(x, y, n):
        fill = n.get('fill', 'blue')
        ls = n['text'].split('|')
        s = R(x, y, NW, NH, fill, n['text'].replace('|', ' '), 4)
        y0 = y + NH / 2 - (len(ls) - 1) * 7 + 4
        for k, line in enumerate(ls):
            s += T(x + NW / 2, y0 + k * 14, line, 'middle', 11, k == 0, ink(fill))
        return s
    cy_all = 30 + (len(lanes) * LH - 20) / 2
    if src:
        b += node(10, cy_all - NH / 2, src)
    for i, l in enumerate(lanes):
        y = 34 + i * LH
        cy = y + NH / 2
        b += T(x0, y - 8, l['label'], bold=True, size=11)
        for j, n in enumerate(l['nodes']):
            x = x0 + j * (NW + G)
            b += node(x, y, n)
            if j < len(l['nodes']) - 1:
                b += ar(x + NW, cy, x + NW + G, cy)
        if src:
            b += ar(10 + NW, cy_all, x0, cy)
        if snk:
            b += ar(x0 + (len(l['nodes']) - 1) * (NW + G) + NW, cy, sx, cy_all)
    if snk:
        b += node(sx, cy_all - NH / 2, snk)
    return svg(W, H, b, f['id'], f['alt'])


def f_timeline(f, ctx):
    d = f['data']
    ev = sorted(d['events'], key=lambda e: e['date'])
    ds = [dt.date.fromisoformat(e['date']) for e in ev]
    start = dt.date(ds[0].year, ds[0].month, 1)
    end = dt.date(ds[-1].year + (ds[-1].month == 12), ds[-1].month % 12 + 1, 1)
    days = (end - start).days
    W, M = 700, 24
    sc = (W - 2 * M - 40) / days
    ay = 130
    b = f'<line x1="{M}" y1="{ay}" x2="{M + days * sc:.1f}" y2="{ay}" stroke="#54595d" stroke-width="3"/>'
    m = start
    while m <= end:
        x = M + (m - start).days * sc
        b += f'<line x1="{x:.1f}" y1="{ay - 6}" x2="{x:.1f}" y2="{ay + 6}" stroke="#54595d"/>' + T(x + 3, ay + 20, MON[m.month - 1], size=10, fill='gray')
        m = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    placed = {}
    for e, day in zip(ev, ds):
        x = M + (day - start).days * sc
        lv = e.get('level', 'u1')
        up = lv[0] == 'u'
        far = lv[1] == '2'
        ty = (ay - 64 - (46 if far else 0)) if up else ay + 48
        lines = e['label'].split('|')
        dl = f'{MON[day.month - 1]} {day.day}'
        rel = (x - M) / (W - 2 * M)
        anc = 'start' if rel < 0.06 else 'end' if rel > 0.88 else 'middle'
        wd = max(width_of(s, 11) for s in lines + [dl])
        lx = x if anc == 'start' else x - wd if anc == 'end' else x - wd / 2
        rx = lx + wd
        if lx < 0 or rx > W:
            ctx.errors.append(f"figure {f['id']}: label '{e['label']}' clipped by the figure edge")
        for (a, bb) in placed.get(lv, []):
            if lx < bb and rx > a:
                ctx.errors.append(f"figure {f['id']}: labels overlap on level {lv} near {dl}")
        placed.setdefault(lv, []).append((lx, rx))
        stem = ty + (30 if up else -12)
        c = e.get('color', 'gray')
        b += f'<line x1="{x:.1f}" y1="{ay}" x2="{x:.1f}" y2="{stem}" stroke="{col(c)}" stroke-width="1.5"/><circle cx="{x:.1f}" cy="{ay}" r="6" fill="{col(c)}"><title>{esc(dl)}: {esc(e["label"].replace("|", " "))}</title></circle>'
        b += T(x, ty, dl, anc, 12, True)
        for k, s in enumerate(lines):
            b += T(x, ty + 14 * (k + 1), s, anc, 11)
    return svg(W, 240, b, f['id'], f['alt']) + legend(d.get('legend'))


KINDS = {'stacked_bar': f_stacked, 'bars': f_bars, 'range_bars': f_range, 'paired_bars': f_paired, 'gantt': f_gantt,
         'ladder': f_ladder, 'chips': f_chips, 'donut': f_donut, 'heat_table': f_heat, 'flow': f_flow, 'timeline': f_timeline}


def render_figure(fid, ctx):
    f = ctx.figs[fid]
    body = KINDS[f['kind']](f, ctx)
    lg = legend(f.get('legend')) if f['kind'] not in ('chips', 'donut', 'timeline') else ''
    note = f'<p class="cap">{mk(f["note"], ctx)}</p>' if f.get('note') else ''
    return (f'<figure class="fig" id="fig-{fid}"><figcaption>Figure {ctx.fig_no[fid]}. {esc(f["caption"])}</figcaption>'
            f'<div class="figbody">{body}</div>{lg}{note}</figure>')


# ---------------------------------------------------------------- blocks
def table_html(b, ctx):
    h = '<table class="wikitable">'
    if b.get('caption'):
        h += f'<caption>{mk(b["caption"], ctx)}</caption>'
    h += '<thead><tr>' + ''.join(f'<th scope="col">{mk(c, ctx)}</th>' for c in b['headers']) + '</tr></thead><tbody>'
    for r in b['rows']:
        tot = isinstance(r, dict)
        cells = r['cells'] if tot else r
        if tot:
            h += '<tr class="total"><th scope="row">' + mk(cells[0], ctx) + '</th>' + ''.join(f'<td>{mk(c, ctx)}</td>' for c in cells[1:]) + '</tr>'
        else:
            h += '<tr>' + ''.join(f'<td>{mk(c, ctx)}</td>' for c in cells) + '</tr>'
    return h + '</tbody></table>'


def rows_table(headers, rows, ctx, caption=None, cls='wikitable'):
    h = f'<table class="{cls}">' + (f'<caption>{esc(caption)}</caption>' if caption else '')
    h += '<thead><tr>' + ''.join(f'<th scope="col">{esc(c)}</th>' for c in headers) + '</tr></thead><tbody>'
    for r in rows:
        h += '<tr>' + ''.join(f'<td>{mk(c, ctx)}</td>' for c in r) + '</tr>'
    return h + '</tbody></table>'


def block(b, ctx):
    t, d = b['type'], ctx.d
    if t == 'p':
        return f'<p>{mk(b["text"], ctx)}</p>'
    if t == 'ul':
        return '<ul>' + ''.join(f'<li>{mk(i, ctx)}</li>' for i in b['items']) + '</ul>'
    if t == 'callout':
        return f'<div class="ambox {b.get("tone", "")}" role="note">{mk(b["text"], ctx)}</div>'
    if t == 'table':
        return table_html(b, ctx)
    if t == 'figure':
        return render_figure(b['id'], ctx)
    if t == 'pair':
        return '<div class="two">' + ''.join(block(x, ctx) for x in b['blocks'] if not (ctx.edition == 'normal' and x.get('full_only'))) + '</div>'
    if t == 'timeline_table':
        ev = [e for e in d['timeline'] if not (ctx.edition == 'normal' and e.get('full_only'))]
        if ctx.edition == 'normal':
            return rows_table(['Date', 'Event'], [[e['date_text'], e['text']] for e in ev], ctx, 'Dated events')
        return rows_table(['Date', 'Event', 'Evidence'], [[e['date_text'], e['text'], ''.join('{{s:%s}}' % s for s in e['sources'])] for e in ev], ctx, 'Dated events')
    if t == 'decisions':
        sel = [x for x in d['decisions'] if x['kind'] == b['filter']]
        if b['filter'] == 'pending':
            return rows_table(['Decision', 'Decided by', 'Why it matters', 'Position in the design', 'Status'], [[x['decision'], x['by'], x['rationale'], x['position'], x['status']] for x in sel], ctx, b.get('caption'))
        return rows_table(['Decision', 'Made by, when', 'Rationale', 'Status'], [[x['decision'], f"{x['by']}, {x['when']}", x['rationale'], x['status']] for x in sel], ctx, b.get('caption'))
    if t == 'claims':
        return rows_table(['ID', 'Claim', 'Kind', 'Evidence', 'Status'], [[x['id'], x['text'], x['kind'], ''.join('{{s:%s}}' % s for s in x['sources']) or 'none', x['status']] for x in d['claims']], ctx, 'Material claims and their evidence')
    if t == 'discrepancies':
        return rows_table(['ID', 'Issue', 'Conflicting or missing evidence', 'Severity', 'Disposition', 'Corrective action', 'Blocks publication'], [[x['id'], x['issue'], x['evidence'] + (' ' + ''.join('{{s:%s}}' % s for s in x['evidence_ids']) if x['evidence_ids'] else ''), x['severity'], x['disposition'], x['action'], 'yes' if x['blocks_publication'] else 'no'] for x in d['discrepancies']], ctx, 'Discrepancy register')
    if t == 'uncertainties':
        return rows_table(['ID', 'Gap', 'Effect on the article', 'Probe that would resolve it', 'Decisive or optional'], [[x['id'], x['item'], x['impact'], x['probe'], 'decisive' if x['decisive'] else 'optional'] for x in d['uncertainties']], ctx, 'Known gaps')
    if t == 'versions':
        return rows_table(['Version', 'Date', 'Size (bytes)', 'MD5', 'On disk', 'Note'], [[('**' + x['name'] + '** (current)') if x.get('current') else x['name'], x['date'], x.get('size', 'unknown'), x.get('md5', 'not recorded'), 'yes' if x['on_disk'] else 'no', x['note']] for x in d['versions']], ctx, 'Artifact versions')
    if t == 'revisions':
        return rows_table(['Version', 'Date', 'Change', 'Evidence added or checked'], [[x['version'], x['date'], x['summary'], x['evidence']] for x in d['revisions']], ctx, 'Revision history')
    if t == 'glossary':
        return rows_table(['Term', 'Meaning'], [[k, v] for k, v in sorted(d.get('glossary', {}).items())], ctx, 'Terms used')
    if t == 'sources':
        byid = {x['id']: x for x in d['sources']}
        rows = [[str(i + 1), byid[sid]['description'], byid[sid]['date'], byid[sid]['authority'], byid[sid]['completeness'], byid[sid]['independence'], byid[sid]['relevance'], byid[sid]['validity']] for i, sid in enumerate(ctx.order)]
        h = '<table class="wikitable" id="refs"><caption>Source register (numbers match the citations, in order of first use)</caption><thead><tr>' + ''.join(f'<th scope="col">{c}</th>' for c in ['#', 'Source', 'Date', 'Authority', 'Completeness', 'Independence', 'Relevance', 'Temporal validity']) + '</tr></thead><tbody>'
        for i, r in enumerate(rows):
            h += f'<tr id="ref-{i + 1}">' + ''.join(f'<td>{esc(c)}</td>' for c in r) + '</tr>'
        return h + '</tbody></table>'
    raise ValueError(f'unknown block type {t}')


CSS = '''
:root{--link:#0645ad;--bd:#a2a9b1;--bg2:#f8f9fa;--tx:#202122}
*{box-sizing:border-box}body{margin:0;background:#f6f6f6;color:var(--tx);font:15px/1.65 system-ui,Segoe UI,Roboto,sans-serif}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:#fff;padding:6px;z-index:9}
.top{background:#fff;border-bottom:1px solid var(--bd);padding:8px 24px;font-size:13px;color:#4a4f55}
.top b{font-family:Georgia,serif;font-size:21px;color:#000;margin-right:14px}
#page{max-width:1080px;margin:0 auto;background:#fff;border:1px solid #d8dde3;border-top:0;padding:20px 32px 40px}
.tabs{font-size:13px;border-bottom:1px solid var(--bd);margin:-8px 0 14px;padding-bottom:6px;color:#4a4f55}.tabs span{margin-right:14px}
h1{font:400 1.8em/1.3 Georgia,serif;border-bottom:1px solid var(--bd);margin:0 0 2px;padding-bottom:2px}.sub{font-size:13px;color:#4a4f55;margin-bottom:6px}
.metastrip{font-size:12.5px;color:#4a4f55;margin-bottom:12px}
h2{font:400 1.5em/1.3 Georgia,serif;border-bottom:1px solid var(--bd);margin:1.3em 0 .5em;padding-bottom:2px;clear:both}h3{font:700 1.12em sans-serif;margin:1.1em 0 .3em}
a{color:var(--link)}a:focus,summary:focus{outline:3px solid #fc3;outline-offset:2px}sup.r{font-size:.75em;line-height:0}
p{margin:.5em 0 .7em;max-width:82ch}.cap{font-size:12.5px;color:#4a4f55;margin:.3em 0 .6em}
.ambox{border:1px solid var(--bd);border-left:10px solid #a85a00;background:#fbfbfb;padding:8px 12px;margin:0 0 12px;font-size:13.5px}.ambox.info{border-left-color:#2a4f9e}.ambox.warn{border-left-color:#b3261e}
.infobox{float:right;clear:right;width:310px;margin:0 0 14px 20px;border:1px solid var(--bd);background:var(--bg2);font-size:13px;line-height:1.45;border-collapse:collapse}
.infobox caption{background:#cfe3ff;font-weight:700;padding:6px;font-size:14px}.infobox th{background:#e8eef7;text-align:left;vertical-align:top;padding:4px 8px;width:38%}.infobox td{padding:4px 8px;vertical-align:top}.infobox .sec th{background:#cfe3ff;text-align:center;width:auto}
#toc{display:inline-block;border:1px solid var(--bd);background:var(--bg2);padding:8px 16px 8px 12px;font-size:13.5px;margin:6px 0 14px}#toc .h{text-align:center;font-weight:700}#toc ol{margin:4px 0 0;padding-left:20px}
table.wikitable{border-collapse:collapse;background:var(--bg2);border:1px solid var(--bd);margin:.8em 0;font-size:13px;max-width:100%}.wikitable th,.wikitable td{border:1px solid var(--bd);padding:5px 9px;vertical-align:top;text-align:left}.wikitable thead th{background:#eaecf0}.wikitable caption{font-weight:700;padding:4px;text-align:left}.wikitable tr.total th,.wikitable tr.total td{background:#eaecf0;font-weight:700}
td.own{background:#cfe9d9;font-weight:700}td.not{background:#f6d3cf}td.none{background:#eee;color:#555}
figure.fig{margin:12px 0 18px;border:1px solid var(--bd);background:var(--bg2);padding:10px 14px;overflow-x:auto}figure.fig figcaption{font-size:13px;font-weight:700;margin-bottom:6px}
.two{display:flex;flex-wrap:wrap;gap:18px}.two>*{flex:1 1 380px}
ul.leg,ul.chips{list-style:none;margin:6px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px}ul.leg i{display:inline-block;width:11px;height:11px;margin-right:5px;border-radius:2px}
ul.chips li{padding:3px 10px;border-radius:12px;font-size:12px;margin:0}.sr{position:absolute;left:-9999px}
ul{margin:.3em 0 .5em 1.4em;padding:0}li{margin-bottom:.25em}
.cat{border:1px solid var(--bd);background:var(--bg2);padding:6px 10px;margin-top:22px;font-size:12.5px}
svg text{font-family:system-ui,Segoe UI,sans-serif}
@media (max-width:760px){.infobox{float:none;width:100%;margin:10px 0}#page{padding:14px}}
@media print{.top,.tabs,.skip{display:none}body{background:#fff}#page{border:0}figure.fig{break-inside:avoid}}
'''


def render(data, edition='full'):
    if edition == 'normal':
        return _render(data, Ctx(data, None, 'normal'))
    dry = Ctx(data)
    _render(data, dry)
    order = dry.first + [x['id'] for x in data['sources'] if x['id'] not in dry.used]
    ctx = Ctx(data, order)
    return _render(data, ctx)


def _render(data, ctx):
    m = data['meta']
    out = [f'<!doctype html><html lang="en-US"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>{esc(m["title"])} – Mitrapedia</title>'
           f'<meta name="mitrapedia-article-version" content="{esc(m["version"])}"><meta name="last-updated" content="{esc(m["last_updated"])}">'
           + (f'<meta name="release-class" content="{esc(m["release_class"])}">' if ctx.edition == 'full' else '') + f'<meta name="edition" content="{ctx.edition}"><meta name="generator" content="mitrapedia_build.py {VERSION}">'
           f'<style>{CSS}</style></head><body><a class="skip" href="#content">Skip to the article</a>'
           f'<div class="top"><b>Mitrapedia</b>The knowledge base</div><div id="page"><div class="tabs" aria-hidden="true"><span>Article</span><span>Talk</span><span>Read</span><span>View history</span></div>'
           f'<main id="content"><h1>{esc(m["title"])}</h1><div class="sub">From Mitrapedia, the knowledge base</div>'
           f'<div class="metastrip">Version {esc(m["version"])} · Last updated {esc(m["last_updated_text"])}' + (f' · Release class: {esc(m["release_class"])} · Unabridged edition' if ctx.edition == 'full' else '') + '</div>'
           f'<div class="ambox" role="note">{mk(m["status_banner"], ctx)}</div><div class="ambox warn" role="note">{mk(m.get("distribution_note_normal", m["distribution_note"]) if ctx.edition == "normal" else m["distribution_note"], ctx)}</div>']
    # infobox
    ib = '<table class="infobox"><caption>' + esc(m['title']) + '</caption><tbody>'
    for sec in data.get('infobox', []):
        ib += f'<tr class="sec"><th colspan="2" scope="colgroup">{esc(sec["section"])}</th></tr>'
        for l, v in sec['rows']:
            ib += f'<tr><th scope="row">{esc(l)}</th><td>{mk(v, ctx)}</td></tr>'
    out.append(ib + '</tbody></table>')
    for p in m['lead']:
        out.append(f'<p>{mk(p, ctx)}</p>')
    if m.get('lead_figure'):
        out.append(render_figure(m['lead_figure'], ctx))
    # toc
    toc, n2, n3 = '', 0, 0
    items = []
    for s in data['sections']:
        if ctx.edition == 'normal' and s.get('audit'):
            continue
        if s.get('level', 2) == 2:
            n2 += 1; n3 = 0; items.append((2, f'{n2}', s))
        else:
            n3 += 1; items.append((3, f'{n2}.{n3}', s))
    toc = '<nav id="toc" aria-label="Contents"><div class="h">Contents</div><ol style="list-style:none;padding-left:4px">'
    for lv, num, s in items:
        toc += f'<li style="margin-left:{(lv - 2) * 18}px"><a href="#{s["id"]}">{num} {esc(s["title"])}</a></li>'
    out.append(toc + '</ol></nav>')
    for lv, num, s in items:
        out.append(f'<h{lv} id="{s["id"]}">{esc(s["title"])}</h{lv}>')
        for b in s.get('blocks', []):
            if ctx.edition == 'normal' and b.get('full_only'):
                continue
            out.append(block(b, ctx))
    out.append('<div class="cat">Categories: ' + ' | '.join(esc(c) for c in m.get('categories', [])) + '</div></main></div></body></html>')
    unused = [s for s in ctx.src_no if s not in ctx.used]
    return '\n'.join(out), ctx, unused


# ---------------------------------------------------------------- validation
def visible(h):
    h = re.sub(r'(?s)<(style|script)[^>]*>.*?</\1>', ' ', h)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))


def validate(data):
    E, W, P = [], [], []   # errors, warnings, passes
    ok = lambda name: P.append(name)

    def err(msg):
        E.append(msg)
    m = data.get('meta', {})
    for k in ['title', 'subtitle', 'subject_type', 'version', 'last_updated', 'last_updated_text', 'release_class', 'filename', 'status_banner', 'distribution_note', 'lead']:
        if k not in m:
            err(f'meta.{k} missing')
    for k in ['sections', 'sources', 'claims', 'decisions', 'discrepancies', 'uncertainties', 'revisions', 'figures', 'timeline', 'versions']:
        if k not in data:
            err(f'top-level "{k}" missing')
    if E:
        return E, W, P
    # schema: ids unique
    for key in ['sources', 'claims', 'discrepancies', 'uncertainties', 'figures']:
        ids = [x['id'] for x in data[key]]
        if len(ids) != len(set(ids)):
            err(f'duplicate ids in {key}')
    sec_ids = [s['id'] for s in data['sections']]
    if len(sec_ids) != len(set(sec_ids)):
        err('duplicate section ids')
    if m['release_class'] not in RELEASE:
        err(f'release_class must be one of {RELEASE}')
    if BAD_NAME.search(m['filename']) or not m['filename'].endswith('.html'):
        err(f'filename "{m["filename"]}" must be a plain subject name ending .html (no edition, version, final or date)')
    else:
        ok('output contract: one plain-named HTML file')
    # revisions
    rv = data['revisions']
    if not rv or rv[-1]['version'] != m['version'] or rv[-1]['date'] != m['last_updated']:
        err('last revision entry must match meta.version and meta.last_updated')
    else:
        ok('revision history matches article metadata')
    ds = [x['date'] for x in rv]
    if ds != sorted(ds):
        err('revisions not in chronological order')
    # sources
    acc_ok = {'read', 'extract', 'partial'}
    last = m['last_updated']
    src = {x['id']: x for x in data['sources']}
    for x in data['sources']:
        for k in ['description', 'type', 'date', 'authority', 'completeness', 'independence', 'relevance', 'validity', 'access']:
            if k not in x:
                err(f'source {x["id"]}: missing {k}')
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', x.get('date', '')) and x['date'] > last:
            err(f'source {x["id"]} dated after last_updated')
    # claims
    for c in data['claims']:
        for sid in c['sources']:
            if sid not in src:
                err(f'claim {c["id"]}: unknown source {sid}')
            elif src[sid]['access'] not in acc_ok:
                err(f'claim {c["id"]}: cites source {sid} that was not read')
        if c['kind'] in ('observed', 'stated', 'computed') and not c['sources']:
            err(f'claim {c["id"]}: kind {c["kind"]} needs at least one source')
        if c['kind'] == 'stated':
            if not (c.get('by') and c.get('on')):
                err(f'claim {c["id"]}: stated claim needs by and on (attribution)')
            elif not any(src.get(s, {}).get('date') == c['on'] for s in c['sources']):
                err(f'claim {c["id"]}: no cited source is dated {c["on"]} (attribution mismatch)')
        if c['kind'] == 'inferred' and not c.get('basis'):
            err(f'claim {c["id"]}: inferred claim needs a basis')
    ok('claim-level provenance and attribution checked')
    # decisions
    for x in data['decisions']:
        if not x.get('rationale'):
            err(f'decision {x.get("decision")}: rationale missing (write "not recorded" if so)')
        if x['kind'] == 'made' and not x.get('sources') and 'not recorded' not in x['rationale'].lower() and 'not established' not in x['rationale'].lower():
            err(f'decision {x["decision"]}: made-decision needs sources or an explicit "not recorded"')
    ok('decision rationale present')
    # timeline chronology
    td = [e['iso'] for e in data['timeline']]
    if td != sorted(td):
        err('timeline events not in chronological order')
    for e in data['timeline']:
        for s in e['sources']:
            if s not in src:
                err(f'timeline {e["iso"]}: unknown source {s}')
        if e['iso'] > last:
            err(f'timeline event {e["iso"]} after last_updated')
    if not any('timeline' in x for x in E):
        ok('chronology: timeline and revisions ordered, nothing after last_updated')
    # versions
    cur = [v for v in data['versions'] if v.get('current')]
    if data['versions'] and len(cur) != 1:
        err('exactly one version must be marked current (or leave "versions" empty when the subject has no versioned artifact)')
    elif cur and cur[0]['date'] < max(v['date'] for v in data['versions']):
        err('current version is not the latest dated version')
    for v in data['versions']:
        if not v['on_disk'] and not any(v['name'] in d_['issue'] or v['name'] in d_['evidence'] for d_ in data['discrepancies']):
            err(f'version "{v["name"]}" is not on disk and no discrepancy mentions it')
    ok('version completeness checked') if not any('version' in x for x in E) else None
    # discrepancies
    for d_ in data['discrepancies']:
        for k in ['issue', 'evidence', 'evidence_ids', 'severity', 'disposition', 'action', 'blocks_publication']:
            if k not in d_:
                err(f'discrepancy {d_["id"]}: missing {k}')
        for s in d_.get('evidence_ids', []):
            if s not in src:
                err(f'discrepancy {d_["id"]}: unknown source {s}')
        if d_.get('blocks_publication') and d_.get('disposition') not in ('resolved', 'withdrawn'):
            err(f'BLOCKED by discrepancy {d_["id"]} ({d_["issue"]}): unresolved and blocks publication')
    if m['release_class'] == 'Authoritative' and any(d_['disposition'] not in ('resolved', 'withdrawn') and d_['severity'] in ('critical', 'high') for d_ in data['discrepancies']):
        err('release_class Authoritative is not allowed with open critical or high discrepancies')
    if m['release_class'] in ('Source-verified', 'Authoritative') and any(u['decisive'] for u in data['uncertainties']):
        err('release_class needs no decisive missing evidence')
    ok('contradiction handling: register complete, no blocking item open') if not any('discrepancy' in x or 'BLOCKED' in x for x in E) else None
    # arithmetic
    for c in data.get('checks', []):
        if abs(sum(c['parts']) - c['total']) > 1e-9:
            err(f'arithmetic: {c["name"]}: {c["parts"]} sums to {sum(c["parts"])}, expected {c["total"]}')
    for f in data['figures']:
        if f['kind'] == 'stacked_bar':
            for r in f['data']['rows']:
                s = sum(x['value'] for x in r['segments'])
                if abs(s - r['total']) > 1e-9:
                    err(f'arithmetic: figure {f["id"]} row {r["label"]}: segments {s} != total {r["total"]}')
        if f['kind'] == 'chips':
            declared = f['data'].get('expect_counts')
            if declared and chip_counts(f) != declared:
                err(f'arithmetic: figure {f["id"]} chip counts {chip_counts(f)} != declared {declared}')
        if f['kind'] not in KINDS:
            err(f'figure {f["id"]}: unknown kind {f["kind"]}')
        if not f.get('alt') or not f.get('caption'):
            err(f'figure {f["id"]}: alt text and caption required')
    for s in data['sections']:
        for b in s.get('blocks', []):
            for bb in (b['blocks'] if b['type'] == 'pair' else [b]):
                if bb['type'] == 'table' and 'sum_col' in bb:
                    vals = [float(r[bb['sum_col']]) for r in bb['rows'] if not isinstance(r, dict)]
                    tot = [float(r['cells'][bb['sum_col']]) for r in bb['rows'] if isinstance(r, dict)]
                    if not tot or abs(sum(vals) - tot[0]) > 1e-9 or abs(sum(vals) - bb['sum_expect']) > 1e-9:
                        err(f'arithmetic: table "{bb.get("caption")}": rows sum {sum(vals)}, total row {tot}, expected {bb["sum_expect"]}')
                if bb['type'] == 'figure' and bb['id'] not in {f['id'] for f in data['figures']}:
                    err(f'figure block references unknown figure {bb["id"]}')
    ok('arithmetic validated (checks, table totals, figure segment sums, chip counts)') if not any('arithmetic' in x for x in E) else None
    if E:
        return E, W, P
    # render and lint rendered output
    h, ctx, unused = render(data)
    E.extend(ctx.errors)
    text = visible(h)
    if unused:
        W.append(f'sources never cited: {unused}')
    for where, txt in narrative_strings(data):
        hit = METHOD.search(re.sub(r"\{\{[^}]*\}\}|\[\[full:|\]\]", "", txt))
        if hit:
            err(f'source-method language in narrative ({where}): "{hit.group(0)}". Say what is known, or move provenance to an audit section')
    if not any('source-method' in x for x in E):
        ok('editorial: no source-method language in narrative sections')
    bad = sorted(set(x.group(0) for x in BRIT.finditer(text)))
    if bad:
        err(f'US English: British forms found: {bad}')
    else:
        ok('US English lint clean')
    hn, _, _ = render(data, 'normal')
    tn = visible(hn)
    if 'class="r"' in hn or 'id="refs"' in hn or 'ref-' in hn:
        err('normal edition: citations or the source register leaked into the normal edition')
    audit_titles = [x['title'] for x in data['sections'] if x.get('audit')]
    leaked = [t_ for t_ in audit_titles if t_ in tn]
    if leaked:
        err(f'normal edition: audit section titles leaked: {leaked}')
    if re.search(r'(?i)\b(source register|discrepanc\w*|known gaps|evidence and its limits|claims register)\b', tn):
        err('normal edition: text refers to the evidence apparatus that this edition does not contain')
    if 'Release class' in tn or 'Evidence-incomplete' in tn:
        err('normal edition: release class shown')
    if not any('normal edition' in x for x in E):
        ok('normal edition: no citations, register, audit sections or pointers to them')
    if SECRET.search(h):
        err('credential-like text found in output')
    if EMAIL.search(text):
        err(f'email address found in visible text: {EMAIL.search(text).group(0)}')
    if PHONE.search(text):
        err('phone-number-like text found in visible text')
    if not any('credential' in x or 'email' in x or 'phone' in x for x in E):
        ok('confidentiality: no credentials, email addresses or phone numbers in output')
    gl = set(data.get('glossary', {}))
    undefined = sorted(a for a in set(ACRO.findall(text)) if a not in ACRO_OK and a not in gl and f'({a})' not in text)
    if undefined:
        err(f'reader comprehension: acronyms with no inline "(ACR)" definition or glossary entry: {undefined}')
    else:
        ok('reader comprehension: every acronym defined inline or in the glossary')
    for w in re.finditer(r'(?i)\b(per tons?\b|tons? of CO)', text):
        W.append(f'unit review: "{w.group(0)}" (use tonne for metric tons of CO2e, ton for US short tons)')
    heads = re.findall(r'<h([1-6]) ', h)
    prev = 1
    for x in map(int, heads):
        if x > prev + 1:
            err('accessibility: heading level skipped')
            break
        prev = x
    need = ['lang="en-US"', 'class="skip"']
    if '<svg' in h:
        need.append('role="img"')
    if '<table class="wikitable' in h:
        need += ['<caption>', 'scope="col"']
    for n_ in need:
        if n_ not in h:
            err(f'accessibility: missing {n_}')
    if not any('accessibility' in x for x in E):
        ok('accessibility structure: lang, skip link, heading order, captions, table headers, svg titles')
    pal_bad = [n for n in ['blue', 'orange', 'purple', 'green', 'red', 'gray'] if contrast(PAL[n], '#ffffff') < 4.5]
    if pal_bad:
        err(f'accessibility: palette colors below 4.5:1 against white: {pal_bad}')
    else:
        ok('accessibility: palette contrast >= 4.5:1 for text on filled shapes')
    if not any('clipped' in x or 'overlap' in x or 'too wide' in x for x in E):
        ok('visual correctness: label overlap, clipping and node-width checks')
    return E, W, P


def build(data, edition='full'):
    h, ctx, _ = render(data, edition)
    return h


def unabridged_name(filename):
    stem, ext = os.path.splitext(filename)
    return f'{stem} - Unabridged{ext}'


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('data')
    ap.add_argument('-o', '--outdir')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--render-png')
    a = ap.parse_args(argv)
    data = json.load(open(a.data, encoding='utf8'))
    E, W, P = validate(data)
    for p in P:
        print('PASS ', p)
    for w in W:
        print('WARN ', w)
    for e in E:
        print('FAIL ', e)
    if E:
        print(f'{len(E)} error(s): nothing written')
        return 1
    names = {'full': unabridged_name(data['meta']['filename']), 'normal': data['meta']['filename']}
    built = {}
    for ed in ('full', 'normal'):
        a1, a2 = build(data, ed), build(data, ed)
        if hashlib.sha256(a1.encode()).hexdigest() != hashlib.sha256(a2.encode()).hexdigest():
            print(f'FAIL  reproducibility: two {ed} builds differ')
            return 1
        built[ed] = a1
        print(f'PASS  reproducibility ({ed}): two builds are byte-identical', hashlib.sha256(a1.encode()).hexdigest()[:16])
    if a.check:
        return 0
    if not a.outdir:
        print('need -o OUTDIR')
        return 2
    os.makedirs(a.outdir, exist_ok=True)
    paths = {}
    for ed in ('full', 'normal'):
        paths[ed] = os.path.join(a.outdir, names[ed])
        open(paths[ed], 'w', encoding='utf8', newline='\n').write(built[ed])
        print('WROTE', paths[ed], len(built[ed].encode()), 'bytes', f'({ed})')
    if a.render_png:
        chrome = next((c for c in [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if os.path.exists(c)), None)
        if chrome:
            for ed in ('full', 'normal'):
                png = a.render_png.replace('.png', f'-{ed}.png')
                subprocess.run([chrome, '--headless', '--disable-gpu', '--hide-scrollbars', '--window-size=1200,3600', f'--screenshot={png}', 'file:///' + paths[ed].replace('\\', '/').replace(' ', '%20')], capture_output=True, timeout=90)
                print('RENDERED', png, '(view it; layout is not judged by this script)')
        else:
            print('WARN  no Chrome or Edge found; skipped render')
    return 0


if __name__ == '__main__':
    sys.exit(main())
