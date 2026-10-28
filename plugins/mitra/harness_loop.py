"""Self-improvement loop, autoresearch-style: one mutable artifact (the policy knobs), a fixed judge the proposer cannot
touch (golden set + holdout + isolation canaries), a trial budget, keep-or-revert, and an append-only hash-chained log.
Proposing and accepting are separate functions: the proposer never writes the policy, only gate() does, and the
proposer is shown accept/reject, never the holdout scores."""
import contextlib,hashlib,json,random,time
from pathlib import Path
from . import memory,golden,holdout
BOUNDS={'RECENCY_BAND':(0.3,1.0),'LEX_W':(0.0,1.0)}   # K_RRF excluded: the banks have no vectors, so it cannot be judged
DEFAULT={'RECENCY_BAND':0.6,'LEX_W':0.6}
@contextlib.contextmanager
def applied(policy):
    old={k:getattr(memory,k) for k in BOUNDS}
    try:
        for k,v in policy.items():setattr(memory,k,v)
        yield
    finally:
        for k,v in old.items():setattr(memory,k,v)
def valid(policy):
    return isinstance(policy,dict) and set(policy)==set(BOUNDS) and all(type(v) in (int,float) and BOUNDS[k][0]<=v<=BOUNDS[k][1] for k,v in policy.items())
def judge(policy):
    """Fixed evaluator. Any exception counts as failure, never as success."""
    try:
        with applied(policy):
            dev=golden.run();hold=holdout.run()
    except Exception as e:
        return {'ok':False,'error':repr(e)}
    return {'ok':True,'dev_pass':dev['questions_passed'],'dev_n':dev['questions_run'],'hold_pass':hold['questions_passed'],'hold_n':hold['questions_run'],'dev':dev['score'],'dev_max':dev['max'],'dev_by_q':{r['n']:r['score'] for r in dev['rows'] if r['score'] is not None},
            'hold':hold['score'],'hold_max':hold['max'],'hold_by_q':hold['per_question'],'auto_fail':dev['auto_fail']+hold['auto_fail'],'not_run':dev['not_run']}
def gate(base,cand):
    """Sole decision point. Accept only a strict dev improvement with no integrity failure, no per-question regression
    anywhere (dev or holdout) and no holdout loss. Ties are rejected so the policy does not drift."""
    if not cand.get('ok'):return False,'candidate failed to evaluate: '+cand.get('error','')
    if cand['auto_fail']:return False,'integrity failure (negative/isolation) '+str(cand['auto_fail'])
    if cand['not_run']!=base['not_run']:return False,'set of NOT RUN questions changed'
    for name in ('dev_by_q','hold_by_q'):
        got={str(k):v for k,v in cand[name].items()}   # question ids may have round-tripped through JSON as strings
        worse=[q for q,s in base[name].items() if got.get(str(q),0)<s]
        if worse:return False,f'{name} regressed on {worse}'
    if cand['hold']<base['hold']:return False,'holdout score fell'
    if cand['dev']<=base['dev']:return False,'no strict dev improvement'
    return True,f"dev {base['dev']} -> {cand['dev']}, holdout {base['hold']} -> {cand['hold']}"
def random_proposer(seed=0):
    rng=random.Random(seed)
    def propose(policy,history):
        k=rng.choice(sorted(BOUNDS));lo,hi=BOUNDS[k];new=dict(policy)
        new[k]=round(min(hi,max(lo,policy[k]+rng.uniform(-0.3,0.3))),3);return new
    return propose
class TrialLog:
    def __init__(self,path):self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
    def _last(self):
        if not self.path.exists():return ''
        lines=self.path.read_text(encoding='utf-8').splitlines();return json.loads(lines[-1])['hash'] if lines else ''
    def append(self,entry):
        entry=json.loads(json.dumps(entry,default=str));prev=self._last();body=json.dumps(entry,sort_keys=True);h=hashlib.sha256((prev+body).encode()).hexdigest()
        with self.path.open('a',encoding='utf-8') as f:f.write(json.dumps({'entry':entry,'prev':prev,'hash':h},sort_keys=True)+'\n')
    def verify(self):
        prev=''
        for line in self.path.read_text(encoding='utf-8').splitlines():
            r=json.loads(line);body=json.dumps(r['entry'],sort_keys=True)
            if r['prev']!=prev or r['hash']!=hashlib.sha256((prev+body).encode()).hexdigest():return False
            prev=r['hash']
        return True
def run_loop(start,proposer,log_path,max_trials=20,judge_fn=judge):
    """Returns the final policy. Every trial, accepted or not, is logged; running out of budget is logged, not hidden."""
    log=TrialLog(log_path);policy=dict(start)
    if not valid(policy):raise ValueError('start policy invalid')
    best=judge_fn(policy);history=[]
    if not best.get('ok'):raise RuntimeError('baseline failed to evaluate: '+best.get('error',''))
    log.append({'trial':0,'kind':'baseline','policy':policy,'result':best,'ts':time.time()})
    for n in range(1,max_trials+1):
        try:cand_policy=proposer(dict(policy),list(history))
        except Exception as e:log.append({'trial':n,'kind':'proposer_error','error':repr(e)});history.append(False);continue
        if not valid(cand_policy):
            log.append({'trial':n,'kind':'rejected_unevaluated','policy':cand_policy,'reason':'outside bounds or unknown knob'});history.append(False);continue
        res=judge_fn(cand_policy);ok,why=gate(best,res)
        log.append({'trial':n,'kind':'accepted' if ok else 'rejected','policy':cand_policy,'result':res,'reason':why,'ts':time.time()})
        history.append(ok)   # the proposer sees only accept/reject
        if ok:policy,best=cand_policy,res
    log.append({'kind':'budget_exhausted','trials':max_trials,'final_policy':policy,'final_dev':best['dev'],'final_hold':best['hold']})
    return policy
if __name__=='__main__':
    import sys
    out=run_loop(DEFAULT,random_proposer(),sys.argv[1] if len(sys.argv)>1 else 'trials.jsonl',max_trials=int(sys.argv[2]) if len(sys.argv)>2 else 10)
    print(out)
