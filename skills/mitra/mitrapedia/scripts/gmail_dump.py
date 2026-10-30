#!/usr/bin/env python3
"""Download Gmail message bodies and attachments to a scratch folder (evidence helper for Mitrapedia).

  python gmail_dump.py OUTDIR MESSAGE_ID [MESSAGE_ID ...]

Needs: the google-workspace skill authenticated (see references/connectors-and-environment.md)
and HERMES_HOME set to the folder that holds `skills/productivity/google-workspace`.
Run with an interpreter that has googleapiclient (the managed gateway venv).
Writes OUTDIR/<id>.txt (headers + plain-text body; HTML stripped) and OUTDIR/<id>__<attachment>.
Never prints secrets. Message bodies can contain logins: do not copy them into an article.
"""
import base64, html, os, re, sys

if len(sys.argv) < 3:
    sys.exit(__doc__)
home = os.environ.get('HERMES_HOME')
if not home:
    sys.exit('HERMES_HOME is not set')
sys.path.insert(0, os.path.join(home, 'skills', 'productivity', 'google-workspace', 'scripts'))
import google_api as g  # noqa: E402

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
svc = g.build_service('gmail', 'v1')


def walk(p, acc):
    acc.append(p)
    for q in p.get('parts', []) or []:
        walk(q, acc)


for mid in sys.argv[2:]:
    m = svc.users().messages().get(userId='me', id=mid, format='full').execute()
    h = {x['name']: x['value'] for x in m['payload']['headers']}
    parts = []
    walk(m['payload'], parts)
    txt = ht = ''
    atts = []
    for p in parts:
        d = p.get('body', {}).get('data')
        if p.get('filename') and p['body'].get('attachmentId'):
            atts.append((p['filename'], p['body']['attachmentId']))
        elif d and p['mimeType'] == 'text/plain':
            txt = base64.urlsafe_b64decode(d).decode('utf8', 'replace')
        elif d and p['mimeType'] == 'text/html':
            ht = base64.urlsafe_b64decode(d).decode('utf8', 'replace')
    if not txt and ht:
        txt = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(style|script)[\s\S]*?</\1>', '', ht)))
    txt = re.sub(r'[ \t]+', ' ', txt)
    head = f"{h.get('Date')}\nFrom:{h.get('From')}\nTo:{h.get('To')}\nCc:{h.get('Cc')}\nSubj:{h.get('Subject')}\nATT:{[a[0] for a in atts]}\n\n"
    open(os.path.join(out, f'{mid}.txt'), 'w', encoding='utf8').write(head + txt)
    for name, aid in atts:
        if name.lower().endswith('.ics'):
            continue
        data = svc.users().messages().attachments().get(userId='me', messageId=mid, id=aid).execute()['data']
        open(os.path.join(out, f'{mid}__{name}'), 'wb').write(base64.urlsafe_b64decode(data))
    print(mid, (h.get('Date') or '')[:22], len(txt), [a[0] for a in atts])
