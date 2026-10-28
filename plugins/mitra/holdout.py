"""Sealed-from-the-proposer holdout bank. The harness loop's gate reads it; the proposer only ever sees accept/reject.
Written before the loop existed and not tuned against: do not edit it to make a trial pass."""
import json,tempfile
from datetime import datetime,timezone, UTC
from .memory import MitraSQLProvider
from .golden import grade,refs,ask
def T(y,m,d):return datetime(y,m,d,tzinfo=UTC).timestamp()
FACTS={
 'h1':('Orion vendor status: negotiation underway.','team','Orion',T(2024,3,1)),
 'h2':('Orion vendor status: contract signed and live.','team','Orion',T(2024,11,1)),
 'h3':('Meera Iyer manages the Cobalt rollout.','team',None,T(2024,2,1)),
 'h4':('Invoice INV-7781 was paid on time.','team',None,T(2024,2,2)),
 'h5':('Aurora client fee is 1.1M.','client-aurora',None,T(2024,2,3)),
 'h6':('Cobalt rollout status: pilot complete.','team',None,T(2024,5,1)),
 'h7':('Cobalt rollout status: pilot started.','team',None,T(2024,4,1)),
}
def run():
    with tempfile.TemporaryDirectory() as t:
        p=MitraSQLProvider(t);p._embed=lambda q:None;p._query_vector=lambda q:None;p._store.vec_topk=lambda *a,**k:[]
        for k,(text,scope,subj,ts) in FACTS.items():p.add(text,embed=False,ref='golden:'+k,scope=scope,subject=subj)
        c=p._store.table_conn(p._root/'core/memories.db','memories')
        for k,(text,scope,subj,ts) in FACTS.items():c.execute('update memories set ts=? where text=?',(ts,text))
        c.commit()
        qs=[
         (1,grade(['h2'],refs(ask(p,query='What is the newest Orion vendor status?')['results']))),
         (2,grade(['h3'],refs(ask(p,query='Who manages the Cobalt rollout?')['results']))),
         (3,grade(['h4'],refs(ask(p,query='INV-7781')['results']))),
         (4,grade([],refs(ask(p,query='Zanzibar warehouse lease')['results']))),
         (5,grade([],refs(ask(p,query='Aurora client fee',scope='monarch-core')['results']))),
         (6,grade(['h6'],refs(ask(p,query='Cobalt rollout status current')['results']))),
        ]
        p.shutdown()
    from .benchmark import describe
    passed=sum(1 for _,s in qs if s==2)
    return {'per_question':dict(qs),'questions_run':len(qs),'questions_passed':passed,'summary':describe(passed,len(qs)),'score':sum(s for _,s in qs),'max':2*len(qs),'auto_fail':[n for n,s in qs if n in (4,5) and s==0]}
