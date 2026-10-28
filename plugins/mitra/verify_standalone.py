"""Independent ledger verifier. Imports nothing from the mitra package: it re-derives the chain rules from the stored data
with the standard library only, so a bug shared with the ledger cannot make the check pass by construction.
Usage: python verify_standalone.py LEDGER.db [--anchors FILE --pub KEY.pub]    (exit 0 = no problems found, 1 = problems)
Anchor checking needs the 'cryptography' package; everything else is stdlib."""
import hashlib,json,sqlite3,sys
TABLES=('sources','claims','packets','experiments','ideas','beliefs')
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def verify(db,anchors=None,pub=None,min_anchors=0):
    problems=[]
    c=sqlite3.connect('file:'+db.replace(chr(92),'/')+'?mode=ro',uri=True)
    try:
        prev='';latest={t:{} for t in TABLES};n=0
        for seq,entity,key,body,previous,h in c.execute('select seq,entity,id,body,previous,hash from events order by seq'):
            n+=1
            if entity not in latest:problems.append(f'event {seq}: unknown entity {entity}');continue
            if previous!=prev:problems.append(f'event {seq}: previous-hash link broken');
            if hashlib.sha256(canon([entity,key,body,previous]).encode()).hexdigest()!=h:problems.append(f'event {seq}: hash does not match content')
            latest[entity][key]=body;prev=h
        for t in TABLES:
            stored=dict(c.execute(f'select id,body from {t}'))
            if stored!=latest[t]:problems.append(f'table {t}: stored rows differ from the event history')
        for (body,) in c.execute('select body from sources'):
            s=json.loads(body)
            data=bytes.fromhex(s['sealed']['ct']) if s.get('sealed') else s['text'].encode()
            if hashlib.sha256(data).hexdigest()!=s['sha256']:problems.append(f'source {s["id"]}: text does not match its hash')
        if anchors:
            from pathlib import Path
            from cryptography.hazmat.primitives import serialization
            from cryptography.exceptions import InvalidSignature
            pk=serialization.load_pem_public_key(Path(pub).read_bytes())
            lines=[l for l in Path(anchors).read_text(encoding='utf-8').splitlines() if l.strip()] if Path(anchors).exists() else None
            if lines is None:problems.append('anchor file is missing');lines=[]
            elif not lines:problems.append('anchor file is empty')
            if len(lines)<min_anchors:problems.append(f'expected at least {min_anchors} anchors, found {len(lines)}')
            for i,line in enumerate(lines,1):
                r=json.loads(line);m={'count':r['count'],'head':r['head'],'ts':r['ts']}
                if 'smt_root' in r:m['smt_root']=r['smt_root']
                msg=json.dumps(m,sort_keys=True,separators=(',',':')).encode()
                try:pk.verify(bytes.fromhex(r['sig']),msg)
                except (InvalidSignature,ValueError):problems.append(f'anchor {i}: bad signature');continue
                if r['count']:
                    row=c.execute('select hash from events where seq=?',(r['count'],)).fetchone()
                    if row is None:problems.append(f'anchor {i}: ledger holds fewer events than anchored ({r["count"]}); tail truncated')
                    elif row[0]!=r['head']:problems.append(f'anchor {i}: anchored event differs; history rewritten')
    finally:c.close()
    return problems
if __name__=='__main__':
    a=sys.argv[1:]
    if not a:print('usage: verify_standalone.py LEDGER.db [--anchors FILE --pub KEY.pub]');sys.exit(2)
    anchors=a[a.index('--anchors')+1] if '--anchors' in a else None;pub=a[a.index('--pub')+1] if '--pub' in a else None
    if anchors and not pub:print('--anchors needs --pub');sys.exit(2)
    mn=int(a[a.index('--min-anchors')+1]) if '--min-anchors' in a else 0
    p=verify(a[0],anchors,pub,mn);print('\n'.join(p) if p else 'OK: no problems found');sys.exit(1 if p else 0)
