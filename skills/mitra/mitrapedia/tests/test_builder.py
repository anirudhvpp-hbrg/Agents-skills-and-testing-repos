#!/usr/bin/env python3
"""Self-check for mitrapedia_build.py. Run: python tests/test_builder.py
Each case mutates a copy of the PwC data and asserts the validator reacts as specified.
No framework; exits 1 on the first failed assertion batch and prints every result."""
import copy, hashlib, importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location('mb', os.path.join(ROOT, 'scripts', 'mitrapedia_build.py'))
mb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mb)
BASE = json.load(open(os.path.join(ROOT, 'data', 'pwc-ibt-decarbonization.json'), encoding='utf8'))
results = []


def case(name, mutate, expect):
    """expect: None = no errors; str = an error containing this text must appear."""
    d = copy.deepcopy(BASE)
    mutate(d)
    try:
        E, W, P = mb.validate(d)
    except Exception as ex:  # a crash is a failed case, not a pass
        results.append((name, False, f'crashed: {ex!r}'))
        return
    ok = (not E) if expect is None else any(expect in e for e in E)
    results.append((name, ok, '; '.join(E)[:160] if E else 'no errors'))


def sec(d, sid):
    return next(s for s in d['sections'] if s['id'] == sid)


case('baseline article validates', lambda d: None, None)
case('bad arithmetic check fails', lambda d: d['checks'][0].update(total=49), 'arithmetic')
case('unresolved citation fails', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'x {{s:no-such-source}}'}), 'unresolved citation')
case('open blocking discrepancy blocks the build', lambda d: d['discrepancies'][4].update(blocks_publication=True), 'BLOCKED')
case('British spelling fails', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'The programme was optimised.'}), 'US English')
case('filename with Final fails', lambda d: d['meta'].update(filename='PwC iBT Decarbonization Final.html'), 'filename')
case('filename with date prefix fails', lambda d: d['meta'].update(filename='2026-10-30 PwC iBT.html'), 'filename')
case('filename with Shareable fails', lambda d: d['meta'].update(filename='PwC iBT Shareable.html'), 'filename')
case('credential text fails', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'client_secret: abc'}), 'credential')
case('email address fails', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'write to a.b@example.com'}), 'email address')
case('phone number fails', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'call +91 98765 43210'}), 'phone')
case('stacked bar segment mismatch fails', lambda d: d['figures'][3]['data']['rows'][0]['segments'][1].update(value=35), 'arithmetic')
case('table total mismatch fails', lambda d: sec(d, 'analyst')['blocks'][2]['rows'][1].__setitem__(2, '7'), 'arithmetic')
case('stated claim with wrong date fails', lambda d: d['claims'][2].update(on='2026-09-08'), 'attribution')
case('stated claim without speaker fails', lambda d: d['claims'][2].pop('by'), 'attribution')
case('claim citing an unread source fails', lambda d: (d['sources'][0].update(access='not_read'), d['claims'][10].update(sources=['call-0803'])), 'not read')
case('unsorted timeline fails', lambda d: d['timeline'].reverse(), 'chronolog')
case('revision/metadata mismatch fails', lambda d: d['meta'].update(version='9.9'), 'revision')
case('two current versions fail', lambda d: d['versions'][0].update(current=True), 'current')
case('missing version without discrepancy fails', lambda d: d['discrepancies'].__delitem__(6), 'not on disk')
case('overlapping timeline labels fail', lambda d: d['figures'][0]['data']['events'].append({'date': '2026-08-03', 'label': 'Duplicate label here|second line', 'color': 'gray', 'level': 'u1'}), 'overlap')
case('undefined acronym fails', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'The QZX group.'}), 'acronyms')
case('Authoritative with open high discrepancy fails', lambda d: d['meta'].update(release_class='Authoritative'), 'Authoritative')
case('decision without rationale fails', lambda d: d['decisions'][0].update(rationale=''), 'rationale')
case('figure without alt text fails', lambda d: d['figures'][1].update(alt=''), 'alt')
case('chip counts mismatch fails', lambda d: d['figures'][12]['data'].update(expect_counts={'present': 10, 'narrowed': 6, 'absent': 4}), 'chip counts')

def reshape_concept_note(d):
    """A short explanatory note: no timeline, versions, decisions, discrepancies or figures; own section names."""
    d['timeline'], d['versions'], d['decisions'], d['discrepancies'], d['figures'] = [], [], [], [], []
    d['claims'] = [c for c in d['claims'] if c['id'] in ('C08',)]
    d['meta']['lead_figure'] = None
    d['meta'].pop('lead_figure')
    d['infobox'] = []
    d['sections'] = [
        {'id': 'idea', 'title': 'The idea in one paragraph', 'level': 2, 'blocks': [{'type': 'p', 'text': 'Hours add up from module rows, not from a summary card.{{s:design-1029}}'}]},
        {'id': 'ex', 'title': 'Worked example', 'level': 2, 'blocks': [{'type': 'table', 'caption': 'One track', 'headers': ['Part', 'Hours'], 'sum_col': 1, 'sum_expect': 48, 'rows': [['Core', '6'], ['Modules', '36'], ['Capstone', '6'], {'cells': ['Total', '48']}]}]},
        {'id': 'gaps', 'title': 'What is not known', 'level': 2, 'audit': True, 'blocks': [{'type': 'uncertainties'}]},
        {'id': 'revhist', 'title': 'Revision history', 'level': 2, 'audit': True, 'blocks': [{'type': 'revisions'}]}]


case('restructured concept note (no timeline, versions, decisions, figures) validates', reshape_concept_note, None)
case('empty section list is allowed only with blocks that resolve', lambda d: d['sections'].append({'id': 'bad', 'title': 'Bad', 'level': 2, 'blocks': [{'type': 'figure', 'id': 'nope'}]}), 'unknown figure')

case('transcript wording in narrative fails (source-method lint)', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'The transcript shows the client asked for cloud sizing.'}), 'source-method')
case('mailbox search wording in narrative fails', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'A search of the mailbox revealed a reply.'}), 'source-method')
case('meta-narration ("this article") in the banner fails', lambda d: d['meta'].update(status_banner='This article documents a proposal.'), 'source-method')
case('the same wording is allowed in an audit section', lambda d: (sec(d, 'evidence')['blocks'].append({'type': 'p', 'text': 'The transcript extract was truncated.'})), None)
case('knowledge-centric wording passes', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'Formal approval remains unconfirmed.'}), None)

case('normal edition leak check: text pointing at the register fails', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'See the discrepancy register for details.'}), 'normal edition')

case('correspondence storytelling fails ("a message said")', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'A message said the client wanted two proposals.'}), 'source-method')
case('attribution mechanics fail ("individual responsibility")', lambda d: sec(d, 'background')['blocks'].append({'type': 'p', 'text': 'Individual responsibility was not established.'}), 'source-method')
case('"on owner instruction" fails', lambda d: d['decisions'][0].update(by='upGrad, on owner instruction'), 'source-method')

# non-mutating checks
h1, h2 = mb.build(BASE), mb.build(BASE)
results.append(('two builds are byte-identical', hashlib.sha256(h1.encode()).hexdigest() == hashlib.sha256(h2.encode()).hexdigest(), ''))
results.append(('output has article version and last-updated meta', 'name="mitrapedia-article-version" content="' + BASE['meta']['version'] + '"' in h1 and 'name="last-updated" content="2026-10-30"' in h1, ''))
results.append(('no citation numbering gaps (1..N used in order)', all(f'id="ref-{i}"' in h1 for i in range(1, len(BASE['sources']) + 1)), ''))
results.append(('contrast(black, white) == 21', abs(mb.contrast('#000000', '#ffffff') - 21) < 0.01, ''))
results.append(('palette fills used with white text pass 4.5:1', all(mb.contrast(mb.PAL[n], '#ffffff') >= 4.5 for n in ['blue', 'orange', 'purple', 'green', 'red', 'gray']), ''))
results.append(('output has no script tags or external URLs', '<script' not in h1 and 'http://' not in h1.replace('http://www.w3.org', '') and 'https://' not in h1, ''))

import re as _re
hn = mb.build(BASE, 'normal')
vis = lambda x: _re.sub(r'<[^>]+>', ' ', _re.sub(r'(?s)<(style|script)[^>]*>.*?</\\1>', ' ', x))
results.append(('normal edition has no citations or source register', 'class="r"' not in hn and 'id="refs"' not in hn, ''))
results.append(('normal edition has no Evidence section, register, claims, gaps or revision history', not any(x in hn for x in ['Evidence and its limits', 'Discrepancy register', 'Claims and their evidence', 'Known gaps', 'Revision history', 'Source register']), ''))
results.append(('normal edition keeps the glossary, program content and open decisions', all(x in hn for x in ['Terms used', 'Analyst track: 48 hours', 'Decisions that rest with the client']), ''))
results.append(('normal edition hides release class', 'Release class' not in hn and 'Evidence-incomplete' not in hn, ''))
results.append(('unabridged edition has citations, register and release class', 'class="r"' in h1 and 'id="refs"' in h1 and 'Evidence-incomplete' in h1 and 'Unabridged edition' in h1, ''))
results.append(('internal-only sentences appear only in the unabridged edition', 'sourcing delivery resources' in h1 and 'sourcing delivery resources' not in hn and 'tracked as V4' in h1 and 'tracked as V4' not in hn, ''))
results.append(('both editions rebuild byte-identically', mb.build(BASE, 'normal') == hn and mb.build(BASE, 'full') == h1, ''))
results.append(('figure numbers are contiguous in both editions', all(('Figure %d.' % k) in e for e in (h1, hn) for k in range(1, 16)), ''))
results.append(('unabridged filename is derived', mb.unabridged_name('PwC iBT Decarbonization.html') == 'PwC iBT Decarbonization - Unabridged.html', ''))

width = max(len(n) for n, _, _ in results)
for n, ok, info in results:
    print(('PASS ' if ok else 'FAIL ') + n.ljust(width) + ('' if ok else '  <- ' + info))
passed = sum(1 for _, ok, _ in results if ok)
print(f'\n{passed}/{len(results)} passed')
sys.exit(0 if passed == len(results) else 1)
