"""Review-queue ranker. Orders items that await a human decision by how likely they are to be rejected, learned from past
independent accept/reject decisions in the ledger. It ranks only: it never accepts, rejects, hides or deletes anything,
opens the ledger read-only, and returns every pending item. Features are structural (trust tier, evidence coverage,
origin, proposer history), not the wording of the claim, so a true fact is not penalised for sounding like spam."""
import json,math,re,sqlite3,time
from pathlib import Path
from .learning_ledger import TIER_NUM,worst_tier
MIN_LABELS=30       # below this, or without both outcomes, the ranker says so and uses a fixed heuristic
MIN_PER_CLASS=5
AGING_PER_DAY=0.02  # a waiting item gains this much score per day, so nothing starves behind newer high-risk items
AGING_CAP=1.0
PROPOSER_CAP=(0.2,0.8)
BOOTSTRAP=200
NUM=re.compile(r'\d+(?:[.,]\d+)*');NEG=re.compile(r"\b(?:not|no|never|none|without|neither|nor|cannot)\b|n't",re.IGNORECASE)
def connect_ro(path):
    c=sqlite3.connect('file:'+Path(path).resolve().as_posix()+'?mode=ro',uri=True);c.execute('pragma query_only=on');return c
def load(path):
    """Reads claims, beliefs and packets as dicts. Read-only."""
    c=connect_ro(path)
    try:
        def rows(t):return [json.loads(b) for (b,) in c.execute(f'select body from {t}')]
        return {'claims':{r['id']:r for r in rows('claims')},'beliefs':rows('beliefs'),'packets':rows('packets')}
    finally:c.close()
def _items(data):
    """Normalises everything that can await or has had a decision into one shape: (key, type, features-source, status, outcome)."""
    out=[]
    for c in data['claims'].values():
        out.append({'id':c['id'],'type':'claim','body':c,'proposer':c['proposer'],'t':c['recorded_at'],'state':{'proposed':'pending','reviewed':'accept','rejected':'reject'}.get(c['status'],'other')})
    for b in data['beliefs']:
        if b['status'] in ('contested','applied','rejected'):
            out.append({'id':b['id'],'type':'belief','body':b,'proposer':b.get('proposer',''),'t':b['recorded_at'],'state':{'contested':'pending','applied':'accept','rejected':'reject'}[b['status']]})
    for p in data['packets']:
        if p['status'] in ('proposed','reviewed_hypothesis','rejected'):
            out.append({'id':p['id'],'type':'packet','body':p,'proposer':p['packet'].get('proposer',''),'t':p['recorded_at'],'state':{'proposed':'pending','reviewed_hypothesis':'accept','rejected':'reject'}[p['status']]})
    return sorted(out,key=lambda i:i['t'])
def _evidence_stats(it,claims):
    b=it['body']
    if it['type']=='claim':ev=b['evidence'];text=b['text']
    elif it['type']=='belief':
        ev=[e for c in b['claims'] for e in claims.get(c,{}).get('evidence',[])];text=b['text']
    else:
        ev=[e for c in b['packet'].get('premises',[]) for e in claims.get(c,{}).get('evidence',[])];text=b['packet'].get('problem','')
    return ev,text
FEATURES=['type_belief','type_packet','tier','kind_inference','kind_hypothesis','backfill','n_evidence','coverage','numbers','negation','log_len','proposer_reject_rate','proposer_known']
def featurize(it,claims,prior):
    b=it['body'];ev,text=_evidence_stats(it,claims)
    if it['type']=='claim':tier=TIER_NUM[b.get('tier','unknown')];kind=b['kind'];origin=b.get('origin','live')
    elif it['type']=='belief':tier=b['tier'];kind='source_assertion';origin='live'
    else:
        ts=[claims[c].get('tier','unknown') for c in b['packet'].get('premises',[]) if c in claims]
        tier=TIER_NUM[worst_tier(ts)] if ts else 4;kind='hypothesis';origin='live'
    quote=sum(e.get('qlen',len(e.get('quote') or '')) for e in ev);rate,known=prior.get(it['proposer'],(0.5,0));rate=min(PROPOSER_CAP[1],max(PROPOSER_CAP[0],rate))   # capped: a proposer's past rejections must not decide their future items
    return [it['type']=='belief',it['type']=='packet',tier,kind=='inference',kind=='hypothesis',origin=='backfill',len(ev),min(1.0,quote/max(1,len(text))),len(NUM.findall(text)),bool(NEG.search(text)),math.log1p(len(text)),rate,min(known,10)/10.0]
def _prior(history,skip=None):
    """Smoothed per-proposer reject rate from earlier decisions only (the item itself is excluded: no label leakage)."""
    n={};r={}
    for h in history:
        if h['id']==skip:continue
        n[h['proposer']]=n.get(h['proposer'],0)+1;r[h['proposer']]=r.get(h['proposer'],0)+(h['state']=='reject')
    return {p:((r[p]+1)/(n[p]+2),n[p]) for p in n}
def _fit(X,y,l2=1.0,iters=400,lr=0.2):
    d=len(X[0]);mu=[sum(r[j] for r in X)/len(X) for j in range(d)]
    sd=[(sum((r[j]-mu[j])**2 for r in X)/len(X))**0.5 or 1.0 for j in range(d)]
    Z=[[(r[j]-mu[j])/sd[j] for j in range(d)] for r in X];w=[0.0]*d;b=0.0
    for _ in range(iters):
        gw=[l2*w[j]/len(Z) for j in range(d)];gb=0.0
        for z,t in zip(Z,y):
            p=1/(1+math.exp(-max(-30,min(30,b+sum(w[j]*z[j] for j in range(d))))));e=p-t
            for j in range(d):gw[j]+=e*z[j]/len(Z)
            gb+=e/len(Z)
        w=[w[j]-lr*gw[j] for j in range(d)];b-=lr*gb
    return {'w':w,'b':b,'mu':mu,'sd':sd}
def _predict(m,x):
    z=[(x[j]-m['mu'][j])/m['sd'][j] for j in range(len(x))]
    return 1/(1+math.exp(-max(-30,min(30,m['b']+sum(m['w'][j]*z[j] for j in range(len(x)))))))
def _heuristic(x):
    """Cold-start rule, stated openly: weaker trust, hypotheses, backfill and thin evidence are looked at first."""
    f=dict(zip(FEATURES,x));s=0.15*f['tier']+0.3*f['kind_hypothesis']+0.2*f['backfill']+0.2*(1-f['coverage'])+0.1*(f['n_evidence']==0)
    return max(0.0,min(1.0,s))
def auc(scores,labels):
    pos=[s for s,l in zip(scores,labels) if l==1];neg=[s for s,l in zip(scores,labels) if l==0]
    if not pos or not neg:return None
    return sum((p>n)+0.5*(p==n) for p in pos for n in neg)/(len(pos)*len(neg))
def platt_fit(scores,labels,iters=300,lr=0.5):
    """Platt scaling: p = sigmoid(a*s + b) fitted on a held-out calibration split. Monotone in s when a > 0."""
    a,b=1.0,0.0;n=len(scores)
    for _ in range(iters):
        ga=gb=0.0
        for s,y in zip(scores,labels):
            p=1/(1+math.exp(-max(-30,min(30,a*s+b))));ga+=(p-y)*s/n;gb+=(p-y)/n
        a-=lr*ga;b-=lr*gb
    return a,b
def brier(probs,labels):return sum((p-y)**2 for p,y in zip(probs,labels))/len(labels)
def rank(data,now=None):
    """Returns {'model','n_labels','queue':[...]} where queue holds EVERY pending item, highest attention first."""
    now=time.time() if now is None else now;claims=data['claims'];items=_items(data)
    done=[i for i in items if i['state'] in ('accept','reject')];pending=[i for i in items if i['state']=='pending']
    pos=sum(i['state']=='reject' for i in done);neg=len(done)-pos
    model=None
    if len(done)>=MIN_LABELS and pos>=MIN_PER_CLASS and neg>=MIN_PER_CLASS:
        X=[featurize(i,claims,_prior(done,skip=i['id'])) for i in done];y=[1 if i['state']=='reject' else 0 for i in done];model=_fit(X,y)
    prior=_prior(done);queue=[]
    for it in pending:
        x=featurize(it,claims,prior);base=_predict(model,x) if model else _heuristic(x)
        age=max(0.0,(now-it['t'])/86400.0);score=base+min(AGING_CAP,AGING_PER_DAY*age)
        why=sorted(zip(FEATURES,[model['w'][j]*(x[j]-model['mu'][j])/model['sd'][j] for j in range(len(x))] if model else [0]*len(x)),key=lambda t:-abs(t[1]))[:3] if model else []
        queue.append({'id':it['id'],'type':it['type'],'score':round(score,4),'base_risk':round(base,4),'age_days':round(age,2),'reasons':[(k,round(v,2)) for k,v in why]})
    queue.sort(key=lambda q:(-q['score'],q['id']))
    return {'model':'learned' if model else 'heuristic','n_labels':len(done),'rejects':pos,'accepts':neg,'note':None if model else f'cold start: needs >= {MIN_LABELS} decisions with >= {MIN_PER_CLASS} of each outcome; using a fixed rule','queue':queue}
def evaluate(data,train_fraction=0.7):
    """Time-ordered check: fit on the earliest decisions, report AUC on the later ones. None if there is too little data."""
    claims=data['claims'];done=[i for i in _items(data) if i['state'] in ('accept','reject')];cut=int(len(done)*train_fraction)
    tr,te=done[:cut],done[cut:]
    ytr=[1 if i['state']=='reject' else 0 for i in tr];yte=[1 if i['state']=='reject' else 0 for i in te]
    if len(tr)<MIN_LABELS or sum(ytr) < MIN_PER_CLASS or len(ytr)-sum(ytr)<MIN_PER_CLASS:return {'auc':None,'reason':'too few training decisions'}
    cut2=int(len(tr)*0.7);fit_set,cal_set=tr[:cut2],tr[cut2:]
    m=_fit([featurize(i,claims,_prior(fit_set,skip=i['id'])) for i in fit_set],[1 if i['state']=='reject' else 0 for i in fit_set]);prior=_prior(tr)
    cal_y=[1 if i['state']=='reject' else 0 for i in cal_set]
    cal_s=[_predict(m,featurize(i,claims,_prior(fit_set))) for i in cal_set]
    platt=platt_fit(cal_s,cal_y) if len(set(cal_y))==2 else None
    sc=[_predict(m,featurize(i,claims,prior)) for i in te];point=auc(sc,yte)
    import random;rng=random.Random(0);boots=[]
    for _ in range(BOOTSTRAP):
        idx=[rng.randrange(len(te)) for _ in te];a=auc([sc[i] for i in idx],[yte[i] for i in idx])
        if a is not None:boots.append(a)
    boots.sort();ci=[boots[int(0.025*len(boots))],boots[min(len(boots)-1,int(0.975*len(boots)))]] if boots else None
    pl=[1/(1+math.exp(-max(-30,min(30,platt[0]*s+platt[1])))) for s in sc] if platt else None
    return {'auc':point,'auc_ci95':ci,'brier_raw':round(brier(sc,yte),4),'brier_platt':round(brier(pl,yte),4) if pl else None,'train':len(tr),'test':len(te),'note':'bootstrap over test decisions; small test sets give wide intervals'}
if __name__=='__main__':
    import sys
    d=load(sys.argv[1]);r=rank(d);print(json.dumps({k:v for k,v in r.items() if k!='queue'},indent=1));print(json.dumps(evaluate(d)))
    for q in r['queue'][:20]:print(q)
