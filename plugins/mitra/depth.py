"""Depth layers taken from the Hindsight reverse-engineering: beliefs with two clocks, evidence tiers,
decay, budgeted packing and graph spreading activation."""
import time,uuid
from .learning_ledger import TIERS,TIER_NUM,worst_tier,same_person
DECAY=('fast','medium','slow')
TTL={'fast':14*86400,'medium':365*86400,'slow':None}
MAX_HOPS=6
def _usable(ledger,claims,scope):
    if not isinstance(claims,list) or not claims or not all(isinstance(c,str) for c in claims):raise ValueError('a belief cites at least one evidence claim')
    for c in claims:
        row=ledger.claim(c)
        if row['scope']!=scope:raise ValueError('wrong-scope claim')
        if row.get('subject'):raise ValueError('derived rows (ideas, beliefs, packets) cannot be built on a sealed-subject claims yet: their text would sit in the ledger in plaintext and survive crypto-shredding')
        if row['status'] in ('rejected','stale','erased') or row['kind']=='hypothesis' or not row['evidence']:raise ValueError('claim is rejected, stale or has no evidence')
def _trust(ledger,claims):
    """Derived data is only as trusted as its weakest input (gbrain's minTrust taint rule)."""
    return worst_tier([ledger.claim(c).get('tier','unknown') for c in claims])
def add_belief(ledger,subject,text,claims,scope,tier=None,decay='medium',observed_at=None,valid_from=None):
    if decay not in DECAY:raise ValueError('decay fast/medium/slow required')
    with ledger.transaction():
        _usable(ledger,claims,scope)
        trust=_trust(ledger,claims)
        if tier is not None and tier<TIER_NUM[trust]:raise ValueError('a belief cannot claim better trust than its weakest evidence')
        tier=TIER_NUM[trust]
        if any(b['subject']==subject and b['scope']==scope and b['status']=='current' for b in ledger._all('beliefs')):raise ValueError('a current belief exists; use revise_belief')
        now=time.time();obs=now if observed_at is None else observed_at
        row={'id':uuid.uuid4().hex,'subject':subject,'text':text,'claims':list(claims),'scope':scope,'tier':tier,'trust':trust,'decay':decay,'observed_at':obs,'recorded_at':now,'valid_from':obs if valid_from is None else valid_from,'valid_to':None,'closed_recorded_at':None,'status':'current','supersedes':None}
        ledger._put('beliefs',row)
    return row['id']
def _apply_revision(ledger,old,text,claims,t,observed_at,trust,proposer):
    now=time.time()
    old.update(status='superseded',valid_to=t,closed_recorded_at=now);ledger._put('beliefs',old)
    new={**old,'id':uuid.uuid4().hex,'text':text,'claims':list(claims),'tier':TIER_NUM[trust],'trust':trust,'observed_at':now if observed_at is None else observed_at,'recorded_at':now,'valid_from':t,'valid_to':None,'closed_recorded_at':None,'status':'current','supersedes':old['id'],'proposer':proposer}
    ledger._put('beliefs',new);return new['id']
def revise_belief(ledger,belief_id,text,claims,valid_from=None,observed_at=None,proposer='builder'):
    """The old belief is closed, never deleted. A revision backed by weaker evidence than the belief it replaces is
    not applied: it is filed as 'contested' for resolve_contest (gbrain's contested-write rule)."""
    with ledger.transaction():
        old=ledger._get('beliefs',belief_id)
        if old['status']!='current':raise ValueError('belief already superseded')
        now=time.time();t=now if valid_from is None else valid_from
        if t<old['valid_from']:raise ValueError('revision cannot start before the belief it replaces')
        if t>now+60:raise ValueError('revision cannot start in the future')
        _usable(ledger,claims,old['scope']);trust=_trust(ledger,claims)
        if TIER_NUM[trust]>old['tier']:
            c={**old,'id':uuid.uuid4().hex,'text':text,'claims':list(claims),'tier':TIER_NUM[trust],'trust':trust,'recorded_at':now,'valid_from':t,'valid_to':None,'status':'contested','supersedes':belief_id,'proposer':proposer,'observed_at':now if observed_at is None else observed_at}
            ledger._put('beliefs',c);return c['id']
        return _apply_revision(ledger,old,text,claims,t,observed_at,trust,proposer)
def resolve_contest(ledger,contested_id,accept,reviewer):
    if type(accept) is not bool:raise ValueError('accept must be true or false')
    with ledger.transaction():
        c=ledger._get('beliefs',contested_id)
        if c['status']!='contested':raise ValueError('not a contested revision')
        if not reviewer or same_person(reviewer,c.get('proposer','')):raise ValueError('distinct reviewer required')
        old=ledger._get('beliefs',c['supersedes'])
        if old['status']!='current':c['status']='stale';ledger._put('beliefs',c);raise ValueError('the belief changed since this was filed')
        if not accept:c.update(status='rejected',reviewer=reviewer);ledger._put('beliefs',c);return None
        _usable(ledger,c['claims'],old['scope'])
        c.update(status='applied',reviewer=reviewer);ledger._put('beliefs',c)
        return _apply_revision(ledger,old,c['text'],c['claims'],max(c['valid_from'],old['valid_from']),c['observed_at'],c['trust'],c.get('proposer','builder'))
def beliefs_at(ledger,subject,at=None,recorded_by=None,min_trust=None):
    """at = world time the belief was true; recorded_by = what the system knew by then. Stale beliefs never surface."""
    out=[]
    for b in ledger._all('beliefs'):
        if b['subject']!=subject or b['status'] not in ('current','superseded'):continue
        if min_trust is not None and b['tier']>TIER_NUM[min_trust]:continue
        if recorded_by is not None and b['recorded_at']>recorded_by:continue
        vt=b['valid_to']
        if vt is not None and recorded_by is not None and (b.get('closed_recorded_at') or 0)>recorded_by:vt=None
        if at is None:
            if vt is not None or b['status']!='current':continue
        elif not (b['valid_from']<=at and (vt is None or at<vt)):continue
        out.append(b)
    return sorted(out,key=lambda b:(b['tier'],-b['valid_from']))
def expired(ledger,now=None):
    now=time.time() if now is None else now
    return [b['id'] for b in ledger._all('beliefs') if b['status']=='current' and TTL[b['decay']] and now-b['observed_at']>TTL[b['decay']]]
def pack(items,max_tokens,cost=lambda t:len(t)//4+1):
    """Knapsack by rank: a too-large item is skipped, not a reason to stop. Omissions are reported."""
    if type(max_tokens) is not int or max_tokens<1:raise ValueError('max_tokens must be a positive integer')
    used=0;kept=[];skipped=[]
    for it in items:
        c=cost(it['text'])
        if used+c<=max_tokens:kept.append(it);used+=c
        else:skipped.append(it.get('id'))
    return {'items':kept,'tokens':used,'omitted':skipped}
def spread(seeds,neighbors,hops=3,decay=0.5):
    """Spreading activation: seeds={node:score}; neighbors(node)->[node]. Score halves per hop; hops are capped."""
    act=dict(seeds);frontier=dict(seeds)
    for _ in range(min(int(hops),MAX_HOPS)):
        nxt={}
        for n,s in frontier.items():
            for m in neighbors(n):
                v=s*decay
                if v>act.get(m,0):act[m]=v;nxt[m]=v
        if not nxt:break
        frontier=nxt
    return act

def pack_optimal(items,max_tokens,cost=lambda t:len(t)//4+1):
    """0/1 knapsack by dynamic programming: maximise the total 'value' of kept items within the budget (integer costs).
    Output keeps rank order. Falls back to the greedy pack when the budget is too large for the table. Omissions are reported."""
    if type(max_tokens) is not int or max_tokens<1:raise ValueError('max_tokens must be a positive integer')
    if max_tokens>200000 or len(items)>2000:return pack(items,max_tokens,cost)
    costs=[cost(it['text']) for it in items];vals=[float(it.get('value',1.0)) for it in items]
    best=[0.0]*(max_tokens+1);take=[[False]*(max_tokens+1) for _ in items]
    for i,(c,v) in enumerate(zip(costs,vals)):
        if c>max_tokens:continue
        for b in range(max_tokens,c-1,-1):
            if best[b-c]+v>best[b]:best[b]=best[b-c]+v;take[i][b]=True
    b=max_tokens;chosen=set()
    for i in range(len(items)-1,-1,-1):
        if take[i][b]:chosen.add(i);b-=costs[i]
    kept=[it for i,it in enumerate(items) if i in chosen];skipped=[it.get('id') for i,it in enumerate(items) if i not in chosen]
    return {'items':kept,'tokens':sum(costs[i] for i in chosen),'omitted':skipped,'total_value':sum(vals[i] for i in chosen)}
def ppr(seeds,neighbors,hops=3,alpha=0.15,iters=40,allow=None,max_nodes=500):
    """Personalised PageRank on the subgraph reachable within `hops` of the seeds. `allow(node)` is a scope mask: nodes it
    rejects are never entered. Restart probability alpha; scores sum to 1 over the explored nodes. Note: on an undirected graph a
    well-connected neighbour can outscore the seed, so rank reached entities by score but do not assume the seed is highest."""
    allow=allow or (lambda n:True);nodes=set(seeds);frontier=set(seeds);adj={}
    for _ in range(min(int(hops),MAX_HOPS)):
        nxt=set()
        for n in frontier:
            ns=[m for m in neighbors(n) if allow(m)];adj.setdefault(n,set()).update(ns)
            for m in ns:
                if m not in nodes and len(nodes)<max_nodes:nodes.add(m);nxt.add(m)
        frontier=nxt
        if not frontier:break
    for n in nodes:adj.setdefault(n,set())
    tot=sum(seeds.values()) or 1.0;s={n:seeds.get(n,0.0)/tot for n in nodes};p=dict(s)
    for _ in range(iters):
        q={n:alpha*s[n] for n in nodes};dangling=0.0
        for n in nodes:
            out=[m for m in adj[n] if m in nodes]
            if not out:dangling+=p[n]
            else:
                share=(1-alpha)*p[n]/len(out)
                for m in out:q[m]+=share
        for n in nodes:q[n]+=(1-alpha)*dangling*s[n]      # a node with no outgoing edge restarts at the seeds
        p=q
    return p
def fuse_zsum(cands,lex_key='lex',vec_key='sim'):
    """Score-normalised fusion for a PARTIALLY covered vector arm. Each arm is z-scored over the rows it actually scored; the
    vector arm is weighted by its coverage of the candidate pool, so a sparse (and possibly biased) arm cannot dominate.
    Sets c['score'] in (0,1). RRF, by contrast, rewards a top vector rank regardless of how few rows have vectors."""
    import math
    def z(vals):
        m=sum(vals)/len(vals);sd=(sum((v-m)**2 for v in vals)/len(vals))**0.5 or 1.0;return m,sd
    L=[c[lex_key] for c in cands if c[lex_key]>0];V=[c[vec_key] for c in cands if c[vec_key]>0]
    lm,ls=z(L) if L else (0,1);vm,vs=z(V) if V else (0,1);cov=len(V)/len(cands) if cands else 0.0
    for c in cands:
        zl=(c[lex_key]-lm)/ls if c[lex_key]>0 else 0.0;zv=(c[vec_key]-vm)/vs if c[vec_key]>0 else 0.0
        c['score']=1/(1+math.exp(-(zl+cov*zv)))
    return cands
