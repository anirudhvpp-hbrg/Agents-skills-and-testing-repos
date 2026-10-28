"""Same-model, human-approved harness loop. No external proposer model and no endpoint: whichever model runs the harness
writes a proposal through `propose`, the fixed judge scores it, and only a different person can `approve` it into policy.json.
Borrowed from gbrain skillopt (read in source): independent held-out set (refused on overlap), rejected-edit buffer so a
refused change is never re-spent, budget, sealed judge. Not borrowed: median-of-3 / epsilon, because this judge is deterministic."""
import argparse,contextlib,hashlib,json,os,sys,time
from pathlib import Path
from . import golden,holdout,benchmark,sequential,harness_loop as hl
from .learning_ledger import same_person
HERE=Path(__file__).parent
def judge_fingerprint():
    """Hash of the judge's own code and data. If it changes mid-session the session refuses to continue."""
    h=hashlib.sha256()
    for f in ('golden.py','holdout.py','harness_loop.py'):h.update((HERE/f).read_bytes())
    return h.hexdigest()
def overlap():
    """Held-out must be independent of the dev set: shared fact text would let an overfit policy pass both."""
    return sorted({v[0] for v in golden.FACTS.values()}&{v[0] for v in holdout.FACTS.values()})
class Session:
    def __init__(self,root):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
        self.log=hl.TrialLog(self.root/'trials.jsonl')
    def _rd(self,name,default=None):
        p=self.root/name;return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default
    def _wr(self,name,obj):
        """Atomic: write a temp file, then replace. A crash leaves the old file or the new one, never half of one."""
        tmp=self.root/(name+'.tmp');tmp.write_text(json.dumps(obj,sort_keys=True),encoding='utf-8');os.replace(tmp,self.root/name)
    @contextlib.contextmanager
    def _locked(self,timeout=10.0):
        """One writer at a time across threads and processes (lock file created exclusively; a lock older than 120 s is stale)."""
        lock=self.root/'.lock';end=time.time()+timeout
        while True:
            try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY);os.close(fd);break
            except FileExistsError:
                try:
                    if time.time()-lock.stat().st_mtime>120:lock.unlink()
                except FileNotFoundError:pass
                if time.time()>end:raise ValueError('another writer holds the session lock')
                time.sleep(0.02)
        try:yield
        finally:
            try:lock.unlink()
            except FileNotFoundError:pass
    def init(self,max_trials=20,start=None,require_evidence=False):
        with self._locked():return self._init(max_trials,start,require_evidence)
    def _init(self,max_trials,start,require_evidence=False):
        if (self.root/'state.json').exists():raise ValueError('session already initialised')
        if overlap():raise ValueError('held_out_overlaps_benchmark: '+str(overlap()))
        start=dict(start or hl.DEFAULT)
        if not hl.valid(start):raise ValueError('start policy invalid')
        res=hl.judge(start)
        if not res.get('ok'):raise RuntimeError('baseline failed to evaluate: '+res.get('error',''))
        fp=judge_fingerprint()
        self._wr('policy.json',start);self._wr('state.json',{'best':res,'used':0,'max_trials':max_trials,'fingerprint':fp,'require_evidence':bool(require_evidence)})
        self._wr('rejected.json',[]);self.log.append({'kind':'baseline','policy':start,'result':res,'judge_fingerprint':fp,'ts':time.time()})
    def status(self):
        st=self._rd('state.json');return {'policy':self._rd('policy.json'),'used':st['used'],'max_trials':st['max_trials'],'best_dev':st['best']['dev'],'best_hold':st['best']['hold'],'dev_questions':benchmark.describe(st['best']['dev_pass'],st['best']['dev_n']),'holdout_questions':benchmark.describe(st['best']['hold_pass'],st['best']['hold_n']),'pending':self._rd('pending.json'),'log_ok':self.log.verify()}
    def propose(self,policy,proposer):
        with self._locked():return self._propose(policy,proposer)
    def _propose(self,policy,proposer):
        st=self._rd('state.json')
        if st is None:raise ValueError('not initialised')
        if judge_fingerprint()!=st['fingerprint']:raise ValueError('judge changed since the session began; start a new session')
        if self._rd('pending.json'):raise ValueError('a proposal is awaiting approval')
        if st['used']>=st['max_trials']:self.log.append({'kind':'budget_exhausted','used':st['used']});raise ValueError('trial budget exhausted')
        if not proposer or not str(proposer).strip():raise ValueError('proposer identity required')
        if not hl.valid(policy):self.log.append({'kind':'rejected_unevaluated','policy':policy,'reason':'outside bounds or unknown knob','proposer':proposer});return 'rejected_unevaluated'
        rej=self._rd('rejected.json')
        if policy in rej or policy==self._rd('policy.json'):self.log.append({'kind':'duplicate_skipped','policy':policy,'proposer':proposer});return 'duplicate_skipped'
        st['used']+=1;res=hl.judge(policy);ok,why=hl.gate(st['best'],res)
        ev=None
        if res.get('ok'):
            w1,l1=sequential.paired(st['best']['dev_by_q'],res['dev_by_q']);w2,l2=sequential.paired(st['best']['hold_by_q'],res['hold_by_q'])
            ev={'wins':w1+w2,'losses':l1+l2,'e_value':round(sequential.e_value(w1+w2,l1+l2),3),'needed_for_0.05':'e >= 20'}
            if ok and st.get('require_evidence') and not sequential.significant(ev['e_value']):ok,why=False,'gate passed on the bank but the anytime-valid evidence is below 1/alpha ('+str(ev['e_value'])+')'
        self.log.append({'kind':'gate_pass' if ok else 'rejected','trial':st['used'],'policy':policy,'result':res,'reason':why,'evidence':ev,'proposer':proposer,'ts':time.time()})
        if ok:self._wr('pending.json',{'policy':policy,'result':res,'proposer':proposer,'reason':why})
        else:rej.append(policy);self._wr('rejected.json',rej)
        self._wr('state.json',st);return 'awaiting_approval' if ok else 'rejected'
    def approve(self,approver,accept=True):
        with self._locked():return self._approve(approver,accept)
    def _approve(self,approver,accept):
        pend=self._rd('pending.json')
        if not pend:raise ValueError('nothing pending')
        if not approver or same_person(approver,pend['proposer']):raise ValueError('approver must differ from the proposer')
        if accept:
            st=self._rd('state.json');st['best']=pend['result'];self._wr('policy.json',pend['policy']);self._wr('state.json',st)
        else:
            rej=self._rd('rejected.json');rej.append(pend['policy']);self._wr('rejected.json',rej)
        self.log.append({'kind':'approved' if accept else 'approval_denied','policy':pend['policy'],'approver':approver,'ts':time.time()})
        (self.root/'pending.json').unlink();return 'applied' if accept else 'denied'
def main(argv=None):
    a=argparse.ArgumentParser(prog='harness-session');a.add_argument('dir');s=a.add_subparsers(dest='cmd',required=True)
    p=s.add_parser('init');p.add_argument('--max-trials',type=int,default=20)
    p=s.add_parser('propose');p.add_argument('policy',help='JSON policy');p.add_argument('--by',required=True)
    p=s.add_parser('approve');p.add_argument('--by',required=True);p.add_argument('--deny',action='store_true')
    s.add_parser('status')
    g=a.parse_args(argv);ses=Session(g.dir)
    try:
        if g.cmd=='init':ses.init(g.max_trials);out='initialised'
        elif g.cmd=='propose':out=ses.propose(json.loads(g.policy),g.by)
        elif g.cmd=='approve':out=ses.approve(g.by,not g.deny)
        else:out=ses.status()
        print(json.dumps({'ok':True,'result':out},default=str));return 0
    except (ValueError,RuntimeError,TypeError,json.JSONDecodeError) as e:
        print(json.dumps({'ok':False,'error':str(e)}));return 1
if __name__=='__main__':sys.exit(main())
