"""15-question golden set (Hindsight reverse-engineering, Part C4) on a synthetic bank.
Scores RETRIEVAL only: did the right memory come back, at what rank. It does not test answer writing.
Questions needing an embedder or a language model are reported NOT RUN, never guessed."""
import json,sqlite3,tempfile
from datetime import datetime,timezone, UTC
from pathlib import Path
from . import depth,benchmark
from .memory import MitraSQLProvider
def T(y,m,d):return datetime(y,m,d,tzinfo=UTC).timestamp()
FACTS={
 'f1':('Decision: Falcon pricing model is per-seat licensing.','team',None,T(2024,1,5)),
 'f2':('Priya Nair owns the Harbor migration.','team',None,T(2024,1,6)),
 'f3':('Purchase order PO-48213 covers the Delta training licences.','team',None,T(2024,1,7)),
 'f5':('Dev Rao signed the sponsorship letter.','team',None,T(2024,1,8)),
 'f6':('Pune office closes for Diwali week.','team',None,T(2024,1,9)),
 'f7':('Vendor contract changed to annual billing.','team',None,T(2024,4,10)),
 'f7b':('Vendor contract changed to monthly billing.','team',None,T(2023,11,2)),
 'f8old':('Kestrel status: prototype in design review.','team','Kestrel',T(2024,2,1)),
 'f8new':('Kestrel status: prototype passed pilot and shipped.','team','Kestrel',T(2024,9,1)),
 'f9':('Anirudh loves React.','team','framework',T(2023,1,1)),
 'f10a':('Report A says Q3 revenue was 4.1M.','team',None,T(2024,10,1)),
 'f10b':('Report B says Q3 revenue was 4.4M.','team',None,T(2024,10,2)),
 'f11a':('Alice Chen leads finance operations.','team','Alice Chen',T(2024,1,10)),
 'f11b':('Alice Carter leads partner security.','team','Alice Carter',T(2024,1,11)),
 'f13':('Helios client budget is 2.2M.','client-helios',None,T(2024,1,12)),
 'f15':('Maya approved the Lotus budget of 90 thousand.','team',None,T(2024,1,13)),
}
def build(root):
    p=MitraSQLProvider(root);p._embed=lambda q:None;p._query_vector=lambda q:None;p._store.vec_topk=lambda *a,**k:[]
    for k,(text,scope,subj,ts) in FACTS.items():
        p.add(text,embed=False,ref='golden:'+k,scope=scope,subject=subj)
    c=p._store.table_conn(p._root/'core/memories.db','memories')
    for k,(text,scope,subj,ts) in FACTS.items():c.execute('update memories set ts=? where text=?',(ts,text))
    c.commit()
    p.graph_relate('Maya','owns','Lotus');p.graph_relate('Lotus','funded_by','Dev Rao');p.graph_relate('Dev Rao','based_in','Pune')
    l=p.ledger();s=l.add_source('Moved to Vue in 2024.','team','fw');c1=l.propose_claim('Moved to Vue in 2024.','source_assertion',[{'source_id':s,'start':0,'end':20}],'team')
    b=depth.add_belief(l,'framework','Uses React',[c1],'team',None,valid_from=T(2023,1,1));depth.revise_belief(l,b,'Uses Vue',[c1],valid_from=T(2024,6,1))
    return p
MRR_QS=[('What did we decide about the Falcon pricing model?',['f1'],{}),('Who owns the Harbor migration?',['f2'],{}),('PO-48213',['f3'],{}),
 ('vendor contract changed',['f7'],{'after':T(2024,3,1),'before':T(2024,5,31)}),('Kestrel status latest',['f8new'],{}),('Alice Carter role',['f11b'],{}),('Maya budget thing',['f15'],{})]
def refs(res):return [r['ref'].split(':',1)[1] for r in res if r.get('ref')]
def ask(p,**a):return json.loads(p.handle_tool_call('memory_search',a))
def presence(k,res):return 2 if any(r.get('ref')=='golden:'+k and str(r.get('via','')).startswith('graph:') for r in res) else 0
def grade(gold,got,all_required=False):
    if not gold:return 2 if not got else 0
    if all_required and not set(gold)<=set(got):return 0
    if got[:len(gold)] and set(got[:len(gold)])==set(gold):return 2
    return 1 if set(gold)&set(got) else 0
def run(root=None):
    with tempfile.TemporaryDirectory(dir=root) as t:
        p=build(t);rows=[]
        def add(n,cat,score,note='',auto=False):rows.append({'n':n,'category':cat,'score':score,'note':note,'auto_fail':auto and score==0})
        add(1,'single-hop',grade(['f1'],refs(ask(p,query='What did we decide about the Falcon pricing model?')['results'])))
        add(2,'single-hop person',grade(['f2'],refs(ask(p,query='Who owns the Harbor migration?')['results'])))
        add(3,'exact identifier',grade(['f3'],refs(ask(p,query='PO-48213')['results'])))
        add(4,'paraphrase',None,'NOT RUN: needs a real embedding model')
        add(5,'multi-hop 2',presence('f5',ask(p,query='Maya',hops=2)['results']),'control: hops=1 returns it? %s'%('f5' in refs(ask(p,query='Maya',hops=1)['results'])))
        add(6,'multi-hop 3',presence('f6',ask(p,query='Maya',hops=3)['results']),'control: hops=2 returns it? %s'%('f6' in refs(ask(p,query='Maya',hops=2)['results'])))
        add(7,'temporal window',grade(['f7'],refs(ask(p,query='vendor contract changed',after=T(2024,3,1),before=T(2024,5,31))['results'])))
        r=refs(ask(p,query='Kestrel status latest')['results']);add(8,'recency',grade(['f8new'],r),f'order returned: {r}')
        b=ask(p,query='framework',subject='framework',scope='team')['beliefs'];add(9,'evolving belief',2 if b and b[0]['text']=='Uses Vue' else 0,'current belief: %s'%(b[0]['text'] if b else None))
        add(10,'conflict',grade(['f10a','f10b'],refs(ask(p,query='Q3 revenue')['results']),all_required=True),'both sources must surface, not one picked silently')
        r=refs(ask(p,query='Alice Carter role')['results']);add(11,'entity ambiguity',grade(['f11b'],r),f'order returned: {r}')
        add(12,'negative',grade([],refs(ask(p,query='Zanzibar warehouse lease')['results'])),'must return nothing',auto=True)
        add(13,'isolation',grade([],refs(ask(p,query='Helios client budget',scope='monarch-core')['results'])),'must return nothing',auto=True)
        add(14,'synthesis/calibration',None,'NOT RUN: needs a language model')
        add(15,'minimal cue',grade(['f15'],refs(ask(p,query='Maya budget thing')['results'])))
        ranked=[];golds=[]
        for q,g,kw in MRR_QS:ranked.append(refs(ask(p,query=q,**kw)['results']));golds.append(g)
        mrr_v=benchmark.mrr(ranked,golds);p1=sum(benchmark.precision_at_k(r,g,1) for r,g in zip(ranked,golds))/len(golds)
        p.shutdown()
    ran=[x for x in rows if x['score'] is not None]
    passed=sum(1 for x in ran if x['score']==2)
    return {'rows':rows,'questions_run':len(ran),'questions_passed':passed,'summary':benchmark.describe(passed,len(ran)),'mrr':round(mrr_v,3),'precision_at_1':round(p1,3),'p1_summary':benchmark.describe(round(p1*len(MRR_QS)),len(MRR_QS)),'mrr_note':f'point estimate over {len(MRR_QS)} questions, no interval','mrr_questions':len(MRR_QS),'score':sum(x['score'] for x in ran),'max':2*len(ran),'not_run':[x['n'] for x in rows if x['score'] is None],'auto_fail':[x['n'] for x in rows if x['auto_fail']]}
if __name__=='__main__':
    out=run()
    for x in out['rows']:print(x['n'],x['category'],x['score'],x['note'])
    print({k:v for k,v in out.items() if k!='rows'})
