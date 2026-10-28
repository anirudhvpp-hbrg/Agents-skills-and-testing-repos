"""Signed chain-head anchors. A bare hash chain cannot show that its tail is complete: delete the last events and what
remains still verifies. An anchor records (event count, head hash, time) signed with an Ed25519 key kept OUTSIDE the
database. Verification then fails if the ledger has fewer events than an anchor says, or if the event at an anchored
position has a different hash. Limit: an anchor file is only as safe as where it is stored. Write it to a place the ledger's
writer cannot modify (another machine, a read-only mount, an external timestamp service). RFC 3161 / OpenTimestamps
submission is NOT implemented here; `write_anchor` produces the signed record such a service would timestamp."""
import json,sqlite3,time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey,Ed25519PublicKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
def _message(count,head,ts,smt_root=None):
    m={'count':count,'head':head,'ts':ts}
    if smt_root is not None:m['smt_root']=smt_root
    return json.dumps(m,sort_keys=True,separators=(',',':')).encode()
def generate_key(private_path,public_path):
    private_path,public_path=Path(private_path),Path(public_path)
    if private_path.exists():raise ValueError('refusing to overwrite an existing key')
    k=Ed25519PrivateKey.generate()
    private_path.write_bytes(k.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    public_path.write_bytes(k.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo))
def _head(db):
    c=sqlite3.connect('file:'+Path(db).resolve().as_posix()+'?mode=ro',uri=True)
    try:
        r=c.execute('select seq,hash from events order by seq desc limit 1').fetchone()
        return (0,'') if r is None else (r[0],r[1])
    finally:c.close()
def write_anchor(db,anchor_path,private_path,with_smt=True):
    """Appends one signed record. Read-only on the ledger."""
    count,head=_head(db);ts=time.time()
    k=serialization.load_pem_private_key(Path(private_path).read_bytes(),password=None)
    root=None
    if with_smt:
        from . import smt
        root=smt.from_ledger(db).root()
    rec={'count':count,'head':head,'ts':ts,'sig':k.sign(_message(count,head,ts,root)).hex()}
    if root is not None:rec['smt_root']=root
    with open(anchor_path,'a',encoding='utf-8') as f:f.write(json.dumps(rec,sort_keys=True)+chr(10))
    return rec
def verify_anchors(db,anchor_path,public_path,min_anchors=0):
    """Returns a list of problems; empty means every anchor is genuine and the ledger still contains what it anchored."""
    problems=[];pub=serialization.load_pem_public_key(Path(public_path).read_bytes())
    if not isinstance(pub,Ed25519PublicKey):return ['public key is not Ed25519']
    c=sqlite3.connect('file:'+Path(db).resolve().as_posix()+'?mode=ro',uri=True)
    try:
        lines=[l for l in Path(anchor_path).read_text(encoding='utf-8').splitlines() if l.strip()] if Path(anchor_path).exists() else []
        if not lines:problems.append('no anchors found')
        if len(lines)<min_anchors:problems.append(f'expected at least {min_anchors} anchors, found {len(lines)} (anchor file truncated or deleted)')
        for n,line in enumerate(lines,1):
            r=json.loads(line)
            try:pub.verify(bytes.fromhex(r['sig']),_message(r['count'],r['head'],r['ts'],r.get('smt_root')))
            except (InvalidSignature,ValueError,KeyError):problems.append(f'anchor {n}: bad signature');continue
            if r['count']==0:continue
            row=c.execute('select hash from events where seq=?',(r['count'],)).fetchone()
            if row is None:problems.append(f'anchor {n}: ledger has fewer than the {r["count"]} events it anchored (truncated)')
            elif row[0]!=r['head']:problems.append(f'anchor {n}: event {r["count"]} differs from the anchored hash (history rewritten)')
    finally:c.close()
    return problems

def run_loop(db,anchor_path,private_path,interval_seconds=3600.0,max_runs=None,sleep=time.sleep):
    """Writes an anchor every interval. Failures are returned in the results, never swallowed: a gap in anchoring is itself a finding.
    This is the scheduler body; WHERE it runs and who may write its output is a custody decision (see the threat model)."""
    results=[];n=0
    while max_runs is None or n<max_runs:
        try:results.append({'ok':True,'anchor':write_anchor(db,anchor_path,private_path)})
        except Exception as e:results.append({'ok':False,'error':repr(e),'ts':time.time()})
        n+=1
        if max_runs is None or n<max_runs:sleep(interval_seconds)
    return results
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(prog='anchor');a.add_argument('--db',required=True);a.add_argument('--anchors',required=True);a.add_argument('--key',required=True)
    a.add_argument('--interval',type=float,default=3600.0);a.add_argument('--runs',type=int,default=None,help='stop after this many anchors (default: run until stopped)')
    g=a.parse_args()
    for r in run_loop(g.db,g.anchors,g.key,g.interval,g.runs):print(json.dumps(r,default=str),flush=True)
