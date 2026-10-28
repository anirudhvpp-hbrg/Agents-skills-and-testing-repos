"""Additive evidence ledger. Local attestations, not authenticated independent certification.
Hash chains detect edits but cannot resist an administrator rewriting the whole database.
"""
import hashlib,json,sqlite3,threading,time,uuid
from pathlib import Path
from contextlib import contextmanager

def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(value): return hashlib.sha256(canonical(value).encode()).hexdigest()
TIERS=('user_confirmed','operator_curated','tool_observed','agent_written','unknown','external_untrusted')  # best first; shape borrowed from gbrain trust/tier.ts
TIER_NUM={'user_confirmed':1,'operator_curated':2,'tool_observed':2,'agent_written':3,'unknown':4,'external_untrusted':4}
def worst_tier(tiers):return max(tiers,key=TIERS.index)
def same_person(a,b): return ' '.join(str(a).split()).casefold()==' '.join(str(b).split()).casefold()

class Ledger:
    TABLES=('sources','claims','packets','experiments','ideas','beliefs')
    def __init__(self,path,vault=None):
        self.vault=vault;self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        self.lock=threading.RLock(); self.conn=sqlite3.connect(self.path,timeout=5,check_same_thread=False)
        self.conn.execute('pragma foreign_keys=on'); self.conn.execute('pragma journal_mode=WAL')
        for table in self.TABLES:self.conn.execute(f'create table if not exists {table}(id text primary key, body text not null)')
        self.conn.execute('create table if not exists events(seq integer primary key, entity text, id text, body text, previous text, hash text)');self.conn.commit()
    def close(self):
        with self.lock:                            # never close under a thread that is mid-statement (access violation)
            self.conn.close()
    @contextmanager
    def transaction(self):
        with self.lock:
            self.conn.execute('begin immediate')
            try:yield;self.conn.commit()
            except BaseException:self.conn.rollback();raise
    def _put(self,table,row):
        if table not in self.TABLES:raise ValueError('invalid entity')
        body=canonical(row);prev=self.conn.execute('select hash from events order by seq desc limit 1').fetchone();prev=prev[0] if prev else ''
        h=digest([table,row['id'],body,prev])
        self.conn.execute(f'insert into {table} values(?,?) on conflict(id) do update set body=excluded.body',(row['id'],body))
        self.conn.execute('insert into events(entity,id,body,previous,hash) values(?,?,?,?,?)',(table,row['id'],body,prev,h))
    def _get(self,table,key):
        if table not in self.TABLES:raise ValueError('invalid entity')
        with self.lock:row=self.conn.execute(f'select body from {table} where id=?',(key,)).fetchone()
        if not row:raise ValueError('unknown evidence/entity ID')
        return json.loads(row[0])
    def count(self,table):
        if table not in self.TABLES:raise ValueError('invalid entity')
        return self.conn.execute(f'select count(*) from {table}').fetchone()[0]
    def _all(self,table):
        with self.lock:
            return [json.loads(x[0]) for x in self.conn.execute(f'select body from {table}')]
    def _open(self,sealed):
        if self.vault is None:raise ValueError('sealed text needs the key vault')
        return self.vault.open(sealed)
    def _plain(self,s):return self._open(s['sealed']) if s.get('sealed') else s['text']
    def quote_of(self,e):
        """The quoted text of an evidence reference, decrypting it when its source was sealed. Raises once the key is destroyed."""
        return e['quote'] if e.get('quote') is not None else self._open(e['sealed'])
    def _seal_row(self,text,subject):
        if self.vault is None:raise ValueError('a subject needs a key vault')
        sealed=self.vault.seal(subject,text);return {'text':None,'sealed':sealed,'sha256':hashlib.sha256(bytes.fromhex(sealed['ct'])).hexdigest(),'length':len(text)}
    def add_source(self,text,scope,source_id,subject=None):
        """With a subject the text is stored only as ciphertext under that subject's key (see shred.py)."""
        if not all(isinstance(x,str) and x.strip() for x in (text,scope,source_id)):raise ValueError('source text, scope and logical ID required')
        with self.transaction():
            matches=[s for s in self._all('sources') if s['scope']==scope and s['logical_id']==source_id and s['current']]
            if matches:
                if self._plain(matches[0])==text:return matches[0]['id']
                raise ValueError('use supersede_source for a changed source')
            body=self._seal_row(text,subject) if subject else {'text':text,'sha256':hashlib.sha256(text.encode()).hexdigest(),'length':len(text)}
            row={'id':uuid.uuid4().hex,'logical_id':source_id,'scope':scope,**body,'revision':1,'current':True,'recorded_at':time.time()}
            self._put('sources',row)
        return row['id']
    def evidence(self,items,scope):
        if not isinstance(items,list):raise ValueError('evidence must be a list')
        result=[]
        for item in items:
            if not isinstance(item,dict):raise ValueError('evidence item must be an object')
            s=self._get('sources',item.get('source_id'))
            if not s['current'] or s['scope']!=scope:raise ValueError('stale or wrong-scope evidence')
            a,b=item.get('start'),item.get('end')
            plain=self._plain(s)
            if type(a) is not int or type(b) is not int or not 0<=a<b<=len(plain):raise ValueError('invalid evidence span')
            ref={'source_id':s['id'],'revision':s['revision'],'sha256':s['sha256'],'start':a,'end':b,'qlen':b-a}
            if s.get('sealed'):ref.update(quote=None,sealed=self.vault.seal(s['sealed']['subject'],plain[a:b]))
            else:ref['quote']=plain[a:b]
            result.append(ref)
        return result
    def propose_claim(self,text,kind,evidence,scope,proposer='builder',tier='unknown',origin='live'):
        if tier not in TIERS or origin not in ('live','backfill'):raise ValueError('unknown trust tier or origin')
        if origin=='backfill':tier=worst_tier([tier,'unknown'])   # legacy rows are never treated as confirmed
        if kind not in ('source_assertion','inference','hypothesis','derived_calculation'):raise ValueError('unsupported epistemic label')
        if not all(isinstance(x,str) and x.strip() for x in (text,scope,proposer)):raise ValueError('text, scope and proposer required')
        with self.transaction():
            refs=self.evidence(evidence,scope)
            if not refs and kind!='hypothesis':raise ValueError('evidence required')
            subjects={r['sealed']['subject'] for r in refs if r.get('sealed')}
            if len(subjects)>1 or (subjects and any(not r.get('sealed') for r in refs)):raise ValueError('a claim cannot mix subjects or sealed and open sources')
            tb={'text':None,'sealed_text':self.vault.seal(next(iter(subjects)),text),'subject':next(iter(subjects)),'tlen':len(text)} if subjects else {'text':text,'tlen':len(text)}
            row={'id':uuid.uuid4().hex,**tb,'kind':kind,'evidence':refs,'scope':scope,'proposer':proposer,'tier':tier,'origin':origin,'status':'proposed','recorded_at':time.time(),'reviewer':None}
            self._put('claims',row)
        return row['id']
    def claim(self,key):return self._get('claims',key)
    def sealed_claim(self,key):return bool(self.claim(key).get('subject'))
    def packet(self,key):return self._get('packets',key)
    def review_claim(self,key,reviewer,decision):
        with self.transaction():
            row=self.claim(key)
            if not reviewer or same_person(reviewer,row['proposer']):raise ValueError('distinct reviewer attestation required')
            if row['status']!='proposed':raise ValueError('claim already decided or stale')
            if decision not in ('accept','reject'):raise ValueError('invalid review decision')
            self.evidence(row['evidence'],row['scope'])
            if row['status']=='stale':raise ValueError('stale claim must be reproposed')
            row.update(status='reviewed' if decision=='accept' else 'rejected',reviewer=reviewer,reviewed_at=time.time())
            self._put('claims',row)
    def supersede_source(self,key,text):
        if not isinstance(text,str) or not text.strip():raise ValueError('new source text required')
        with self.transaction():
            old=self._get('sources',key)
            if not old['current']:raise ValueError('source already superseded')
            old['current']=False; self._put('sources',old)
            body=self._seal_row(text,old['sealed']['subject']) if old.get('sealed') else {'text':text,'sha256':hashlib.sha256(text.encode()).hexdigest(),'length':len(text)}
            new={**old,'id':uuid.uuid4().hex,**body,'revision':old['revision']+1,'current':True,'recorded_at':time.time(),'supersedes':key};self._put('sources',new)
            stale=set()
            for c in self._all('claims'):
                if any(e['source_id']==key for e in c['evidence']):c['status']='stale';stale.add(c['id']);self._put('claims',c)
            for p in self._all('packets'):
                if stale.intersection(p['packet']['premises']) or key in p['packet'].get('novelty',{}).get('searched_sources',[]):p['status']='stale';self._put('packets',p)
            for b in self._all('beliefs'):
                if b['status']=='current' and stale.intersection(b['claims']):b['status']='stale';self._put('beliefs',b)
            for i in self._all('ideas'):
                if i['status'] in ('open','supported') and any(stale.intersection(s.get('claims') or [])|stale.intersection({v['claim'] for v in (s.get('inputs') or {}).values() if isinstance(v,dict)}) for s in i['idea']['statements'] if isinstance(s,dict)):i['status']='stale';self._put('ideas',i)
        return new['id']
    def record_experiment(self,claim_id,prediction,outcome,reviewer):
        if outcome is not None:raise ValueError('register prediction before outcome')
        if not isinstance(prediction,dict) or any(k not in prediction for k in ('prediction','metric','baseline','target')):raise ValueError('prediction and measurement specification required')
        with self.transaction():
            c=self.claim(claim_id);self.evidence(c['evidence'],c['scope'])
            row={'id':uuid.uuid4().hex,'claim_id':claim_id,'prediction':prediction,'outcome':None,'registered_by':reviewer,'status':'registered','recorded_at':time.time()};self._put('experiments',row)
        return row['id']
    def finish_experiment(self,key,outcome,reviewer):
        if not isinstance(outcome,dict) or 'measured' not in outcome or not outcome.get('artifact'):raise ValueError('measurement and artifact reference required')
        with self.transaction():
            row=self._get('experiments',key)
            if row['status']!='registered':raise ValueError('experiment already concluded')
            if not reviewer or same_person(reviewer,row['registered_by']):raise ValueError('distinct result reviewer required')
            row.update(outcome=outcome,reviewer=reviewer,status='reported',reported_at=time.time());self._put('experiments',row)
    def verify_audit(self):
        # Checks current materialization as well as the chain; still not an external trust anchor.
        prev=''; expected={t:{} for t in self.TABLES}
        for table,key,body,previous,h in self.conn.execute('select entity,id,body,previous,hash from events order by seq'):
            if table not in expected or previous!=prev or h!=digest([table,key,body,previous]):return False
            expected[table][key]=body;prev=h
        for table in self.TABLES:
            actual=dict(self.conn.execute(f'select id,body from {table}'))
            if actual!=expected[table]:return False
            if table=='sources':
                for body in actual.values():
                    s=json.loads(body)
                    data=bytes.fromhex(s['sealed']['ct']) if s.get('sealed') else s['text'].encode()   # sealed sources are hashed as ciphertext, so the chain verifies after the key is destroyed
                    if hashlib.sha256(data).hexdigest()!=s['sha256']:return False
        return True
    def erase_subject(self,subject):
        """Crypto-shred: destroy the subject's key. Sealed sources and claims stay as ciphertext; everything built on them goes stale."""
        if self.vault is None:raise ValueError('needs the key vault')
        with self.transaction():
            gone=self.vault.destroy(subject);stale=set()
            for c in self._all('claims'):
                if c.get('subject')==subject and c['status']!='erased':c['status']='erased';stale.add(c['id']);self._put('claims',c)
            for p in self._all('packets'):
                if stale.intersection(p['packet']['premises']):p['status']='stale';self._put('packets',p)
            for b in self._all('beliefs'):
                if b['status'] in ('current','contested') and stale.intersection(b['claims']):b['status']='stale';self._put('beliefs',b)
            for i in self._all('ideas'):
                if i['status'] in ('open','supported') and any(stale.intersection(s.get('claims') or [])|stale.intersection({v['claim'] for v in (s.get('inputs') or {}).values() if isinstance(v,dict)}) for s in i['idea']['statements'] if isinstance(s,dict)):i['status']='stale';self._put('ideas',i)
        return {'key_destroyed':gone,'claims_erased':len(stale)}
    def backup(self,path):
        dest=Path(path)
        if dest.exists():raise ValueError('backup destination must be new')
        dest.parent.mkdir(parents=True,exist_ok=True)
        c=sqlite3.connect(dest)
        try:self.conn.backup(c)
        finally:c.close()
