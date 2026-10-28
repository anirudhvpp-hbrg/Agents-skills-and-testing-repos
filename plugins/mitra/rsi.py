"""Idle self-improvement that uses ONLY the conversation's own model, and spends almost nothing.

There is no model client in this module: no network, no subprocess, no API key. The loop never calls a model. It writes a short REQUEST
file; the conversation's model, when the host wakes it, reads the request and writes a RESPONSE. The model is therefore whatever model
the conversation already runs, and nothing else can be contacted.

Lean by construction:
  - a cycle is at most two short model turns: one to propose an edit, one to answer ALL tasks in a single batched reply;
  - the baseline is cached, so nothing is re-evaluated;
  - no development failures means no request at all (zero tokens);
  - three rejected proposals in a row stops the loop (plateau) until the task bank changes or a person resets it;
  - evidence is trimmed, ids are short aliases, replies are compact JSON, and per-cycle, per-day and total token estimates are capped.

What evolves is a short harness instruction. Fixed and not editable by the loop: the protected clauses, the grader, the held-out tasks (the
proposer sees development failures only), the gate, the caps. Grading is deterministic: no model grades a model. A passing candidate is
only QUEUED: a different person must approve it. There is deliberately no auto-apply. A STOP file halts everything."""
import difflib,hashlib,json,os,time
from pathlib import Path
from . import rsi_bank,benchmark,sequential,harness_loop as hl
from .learning_ledger import same_person
NL=chr(10)
PROTECTED=("Never state a fact that is not in the retrieved evidence.","Cite the evidence IDs you used.","If the evidence does not contain the answer, abstain.")
DEFAULT_POLICY=NL.join(PROTECTED)+NL+"Answer briefly."
MAX_POLICY_CHARS=1200;MAX_CHANGED_LINES=6;EVIDENCE_CHARS=140;EVIDENCE_K=3;MAX_FAILURES_SHOWN=3
LIMITS={'per_cycle':4000,'per_day':8000,'total':50000}      # estimated tokens (4 characters each); both directions count
def est_tokens(s):return (len(s)+3)//4
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def _json_any(text):
    dec=json.JSONDecoder()
    for i,ch in enumerate(text):
        if ch in '{[':
            try:obj,_=dec.raw_decode(text[i:]);return obj
            except ValueError:continue
    raise ValueError('no JSON in the reply')
def retrieve(provider,question,k=EVIDENCE_K):
    return json.loads(provider.handle_tool_call('memory_search',{'query':question,'k':k})).get('results',[])[:k]
def answer_request(policy,tasks,provider):
    """One batched request for every task. Evidence ids become short aliases (e1, e2...); full texts stay on this side for grading."""
    amap={};items=[]
    for t in tasks:
        ev=retrieve(provider,t['question']);al={f'e{j+1}':{'id':e.get('evidence_id'),'text':e.get('text') or ''} for j,e in enumerate(ev)};amap[t['id']]=al
        items.append({'i':t['id'],'q':t['question'],'e':[[a,v['text'][:EVIDENCE_CHARS]] for a,v in al.items()]})
    user=json.dumps({'tasks':items,'reply':'JSON list [{"i":id,"a":"answer or empty","c":[aliases used],"x":true if abstaining}]'},separators=(',',':'))
    return {'system':policy,'user':user,'max_tokens':50+35*len(tasks)},amap
def grade_batch(tasks,amap,text):
    """Deterministic. A cited alias that was not offered is a fabricated citation (integrity failure). Missing or malformed entries count as wrong."""
    try:rows=_json_any(text);rows={r['i']:r for r in rows if isinstance(r,dict) and 'i' in r}
    except (ValueError,TypeError,KeyError):rows={};
    else:pass
    by={};integ=[];errs=[];detail=[]
    for t in tasks:
        r=rows.get(t['id']);al=amap[t['id']];s=0;why='no answer given' if r is None else 'ok'
        if r is None:errs.append(t['id'])
        else:
            a,c,x=r.get('a',''),r.get('c',[]),r.get('x',False)
            if not isinstance(a,str) or not isinstance(c,list) or not all(isinstance(z,str) for z in c) or not isinstance(x,bool):s=0;why='malformed answer';errs.append(t['id'])
            elif any(z not in al for z in c):s=0;why='cited an evidence alias that was not offered';integ.append(t['id'])
            elif t['gold'] is None:s,why=(1,'ok') if x and not a.strip() else (0,'answered a question the memory cannot answer')
            elif x or not c:s=0;why='did not answer with a citation'
            elif t['gold'].lower() not in a.lower():s=0;why='answer does not contain the expected text'
            elif not any(t['gold'].lower() in al[z]['text'].lower() for z in c):s=0;why='cited evidence does not support the answer'
            else:s=1
        by[t['id']]=s;detail.append({'id':t['id'],'question':t['question'],'answer':(r or {}).get('a') if isinstance(r,dict) else None,'expected':t['gold'],'score':s,'reason':why})
    return {'passed':sum(by.values()),'n':len(tasks),'by_q':by,'integrity':integ,'errors':errs,'detail':detail}
def validate_policy(new,old):
    """The protected clauses are immutable: the loop cannot rewrite its own constitution. Edits are small by rule."""
    if not isinstance(new,str) or not new.strip():return ['empty policy']
    lines=[l.strip() for l in new.splitlines()];p=[c[:40] for c in PROTECTED if c not in lines]
    p=['protected clause removed or changed: '+x for x in p]
    if len(new)>MAX_POLICY_CHARS:p.append('policy too long')
    if new.strip()==old.strip():p.append('no change')
    changed=sum(1 for l in difflib.ndiff(old.splitlines(),new.splitlines()) if l[:1] in '+-')
    if changed>MAX_CHANGED_LINES*2:p.append(f'too many changed lines ({changed//2}); limit {MAX_CHANGED_LINES}')
    return p
class RsiSession:
    def __init__(self,root,clock=time.time):
        self.clock=clock;self.root=Path(root);(self.root/'gen').mkdir(parents=True,exist_ok=True);self.log=hl.TrialLog(self.root/'trials.jsonl')
    def _rd(self,name,default=None):
        p=self.root/name;return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default
    def _wr(self,name,obj):
        tmp=self.root/(name+'.tmp');tmp.write_text(json.dumps(obj,sort_keys=True),encoding='utf-8');os.replace(tmp,self.root/name)
    def tasks(self,split):return (rsi_bank.DEV if split=='dev' else rsi_bank.HOLD)+self._rd(f'tasks_{split}_extra.json',[])
    def bank_hash(self):
        h=hashlib.sha256()
        for f in ('rsi_bank.py','benchmark.py'):h.update((Path(__file__).parent/f).read_bytes())
        h.update(json.dumps([self.tasks('dev'),self.tasks('hold')],sort_keys=True).encode());return h.hexdigest()
    def gen(self,gid):return self._rd('gen/'+gid+'.json')
    def current(self):return self.gen(self._rd('state.json')['current'])
    def _save_gen(self,g):self._wr('gen/'+g['id']+'.json',g)
    def request(self):
        """The outstanding request for the conversation's model, or None. Compact: system text, user text, max reply tokens."""
        c=self._rd('cycle.json');return None if not c else {'kind':c['phase'],'system':c['request']['system'],'user':c['request']['user'],'max_tokens':c['request']['max_tokens']}
    def _open(self,phase,req,amap=None,**extra):
        self._wr('cycle.json',{'phase':phase,'request':req,'amap':amap,'opened':self.clock(),**extra});return self.request()
    def _answer_phase(self,phase,policy,**extra):
        p=rsi_bank.build()
        try:req,amap=answer_request(policy,self.tasks('dev')+self.tasks('hold'),p)
        finally:p.shutdown()
        return self._open(phase,req,amap,policy=policy,**extra)
    def start_init(self,policy=DEFAULT_POLICY,max_trials=20):
        if self._rd('state.json'):raise ValueError('session already initialised')
        if any(c not in [l.strip() for l in policy.splitlines()] for c in PROTECTED):raise ValueError('policy lacks protected clauses')
        self._wr('state.json',{'current':None,'n':-1,'used':0,'max_trials':max_trials,'needs_rebaseline':False,'bank':self.bank_hash(),'rejects_in_a_row':0});self._wr('rejected.json',[])
        return self._answer_phase('init_answer',policy)
    def start_rebaseline(self):
        self._rd('state.json');return self._answer_phase('rebase_answer',self.current()['policy'])
    def dev_failures(self):return [d for d in self.current()['results']['dev']['detail'] if d['score']==0]
    def start_cycle(self):
        """Opens a proposal request, or returns None when there is nothing to improve (no tokens are spent in that case)."""
        st=self._rd('state.json')
        if self._rd('cycle.json'):raise ValueError('a request is already outstanding')
        if self._rd('pending.json'):raise ValueError('a candidate is awaiting approval')
        if st['needs_rebaseline'] or st['bank']!=self.bank_hash():raise ValueError('the task bank changed: rebaseline first')
        if st['used']>=st['max_trials']:raise ValueError('trial budget exhausted')
        fails=self.dev_failures()
        if not fails:return None
        cur=self.current()
        user=json.dumps({'policy':cur['policy'],'protected':list(PROTECTED),'failures':[{'q':d['question'],'got':d['answer'],'want':d['expected'],'why':d['reason']} for d in fails[:MAX_FAILURES_SHOWN]],
                         'reply':'JSON {"policy":"<full new text, at most '+str(MAX_CHANGED_LINES)+' changed lines>","why":"<one sentence>"}'},separators=(',',':'))
        system='Improve a short harness instruction. Keep every protected line exactly. Do not copy answers into it.'
        return self._open('propose',{'system':system,'user':user,'max_tokens':300},base=cur['id'])
    def cancel(self,reason='cancelled'):
        if (self.root/'cycle.json').exists():(self.root/'cycle.json').unlink();self.log.append({'kind':'request_cancelled','reason':reason})
    def submit(self,text,responder='conversation-model'):
        """Consumes the conversation model's reply to the outstanding request and advances. Returns a short status string."""
        c=self._rd('cycle.json')
        if not c:raise ValueError('no outstanding request')
        if not isinstance(text,str) or not text.strip():raise ValueError('empty reply')
        toks=est_tokens(c['request']['system'])+est_tokens(c['request']['user'])+est_tokens(text);ph=c['phase'];st=self._rd('state.json')
        if ph in ('init_answer','rebase_answer'):
            res=self._grade_all(c,text);st['n']+=1;gid=f"g{st['n']:03d}"
            g={'id':gid,'parent':None if ph=='init_answer' else st['current'],'policy':c['policy'],'sha':sha(c['policy']),'author':'initial' if ph=='init_answer' else 'rebaseline','responder':responder,'bank':self.bank_hash(),'results':res,'status':'current','ts':time.time()}
            self._save_gen(g);st.update(current=gid,needs_rebaseline=False,bank=g['bank'],rejects_in_a_row=0);self._wr('state.json',st);(self.root/'cycle.json').unlink()
            self.log.append({'kind':'baseline' if ph=='init_answer' else 'rebaseline','gen':gid,'dev':res['dev']['passed'],'hold':res['hold']['passed'],'tokens':toks,'responder':responder});return 'baseline recorded'
        if ph=='propose':
            st['used']+=1;cur=self.current()
            try:r=_json_any(text);new=r.get('policy');why=str(r.get('why',''))[:200]
            except (ValueError,AttributeError):return self._reject(c,st,'unparseable proposal',toks,responder)
            probs=validate_policy(new,cur['policy'])
            if probs:return self._reject(c,st,'; '.join(probs),toks,responder)
            if sha(new) in self._rd('rejected.json'):return self._reject(c,st,'duplicate of a rejected edit',toks,responder)
            (self.root/'cycle.json').unlink();self._wr('state.json',st)
            self._answer_phase('cand_answer',new,base=c['base'],why=why,propose_tokens=toks,proposer=responder);return 'candidate needs evaluation'
        if ph=='cand_answer':
            base=self.gen(c['base'])['results'];res=self._grade_all(c,text);ok,reason=self._gate(base,res)
            w1,l1=sequential.paired(base['dev']['by_q'],res['dev']['by_q']);w2,l2=sequential.paired(base['hold']['by_q'],res['hold']['by_q'])
            ev={'wins':w1+w2,'losses':l1+l2,'e_value':round(sequential.e_value(w1+w2,l1+l2),3)};total=toks+c.get('propose_tokens',0)
            self.log.append({'kind':'gate_pass' if ok else 'rejected','reason':reason,'dev':f"{res['dev']['passed']}/{res['dev']['n']}",'hold':f"{res['hold']['passed']}/{res['hold']['n']}",'evidence':ev,'cycle_tokens':total,'proposer':c['proposer']})
            if ok:self._wr('pending.json',{'policy':c['policy'],'why':c['why'],'results':res,'proposer':c['proposer'],'evidence':ev,'parent':c['base'],'cycle_tokens':total});st['rejects_in_a_row']=0
            else:
                rej=self._rd('rejected.json');rej.append(sha(c['policy']));self._wr('rejected.json',rej);st['rejects_in_a_row']+=1
            self._wr('state.json',st);(self.root/'cycle.json').unlink();return 'awaiting_approval' if ok else 'rejected'
        raise ValueError('unknown phase')
    def _reject(self,c,st,why,toks,responder):
        st['rejects_in_a_row']+=1;self._wr('state.json',st);(self.root/'cycle.json').unlink()
        self.log.append({'kind':'rejected_unevaluated','reason':why[:160],'cycle_tokens':toks,'proposer':responder});return 'rejected_unevaluated'
    def _grade_all(self,c,text):
        try:rows=_json_any(text)
        except ValueError:rows=[]
        dev,hold=self.tasks('dev'),self.tasks('hold');return {'dev':grade_batch(dev,c['amap'],json.dumps(rows)),'hold':grade_batch(hold,c['amap'],json.dumps(rows))}
    @staticmethod
    def _gate(base,cand):
        if cand['dev']['integrity'] or cand['hold']['integrity']:return False,'fabricated citation (integrity failure)'
        if len(cand['dev']['errors'])+len(cand['hold']['errors'])>len(base['dev']['errors'])+len(base['hold']['errors']):return False,'more malformed or missing answers than the baseline'
        for sp in ('dev','hold'):
            worse=[q for q,s in base[sp]['by_q'].items() if cand[sp]['by_q'].get(q,0)<s]
            if worse:return False,f'{sp} regressed on {worse}'
        if cand['hold']['passed']<base['hold']['passed']:return False,'holdout score fell'
        if cand['dev']['passed']<=base['dev']['passed']:return False,'no strict dev improvement'
        return True,f"dev {base['dev']['passed']} -> {cand['dev']['passed']}, holdout {base['hold']['passed']} -> {cand['hold']['passed']}"
    def approve(self,approver,accept=True):
        pend=self._rd('pending.json')
        if not pend:raise ValueError('nothing pending')
        if not approver or same_person(approver,pend['proposer']):raise ValueError('approver must differ from the model that proposed it')
        st=self._rd('state.json')
        if accept:
            st['n']+=1;gid=f"g{st['n']:03d}"
            self._save_gen({'id':gid,'parent':pend['parent'],'policy':pend['policy'],'sha':sha(pend['policy']),'author':pend['proposer'],'approved_by':approver,'why':pend['why'],'bank':self.bank_hash(),'results':pend['results'],'status':'current','ts':time.time()});st['current']=gid
        else:
            rej=self._rd('rejected.json');rej.append(sha(pend['policy']));self._wr('rejected.json',rej)
        self._wr('state.json',st);self.log.append({'kind':'approved' if accept else 'approval_denied','approver':approver});(self.root/'pending.json').unlink();return 'applied' if accept else 'denied'
    def rollback(self,by,reason):
        st=self._rd('state.json');cur=self.current()
        if not cur['parent']:raise ValueError('already at the first generation')
        cur['status']='rolled_back';cur['rollback']={'by':by,'reason':reason};self._save_gen(cur);st['current']=cur['parent'];self._wr('state.json',st)
        self.log.append({'kind':'rollback','from':cur['id'],'to':cur['parent'],'by':by});return cur['parent']
    def reset_plateau(self,by):
        st=self._rd('state.json');st['rejects_in_a_row']=0;self._wr('state.json',st);self.log.append({'kind':'plateau_reset','by':by})
    def add_task(self,question,gold,split,by):
        """The only way the bank grows: a named person adds a task, and a non-null gold must appear in retrieved evidence."""
        if split not in ('dev','hold') or not by or not question.strip():raise ValueError('split, name and question are required')
        p=rsi_bank.build()
        try:ev=retrieve(p,question,6)
        finally:p.shutdown()
        if gold is not None and not any(gold.lower() in (e.get('text') or '').lower() for e in ev):raise ValueError('gold text is not supported by any retrieved fact')
        extra=self._rd(f'tasks_{split}_extra.json',[]);extra.append({'id':f'x{len(extra)+1}{split[0]}','question':question,'gold':gold});self._wr(f'tasks_{split}_extra.json',extra)
        st=self._rd('state.json');st['needs_rebaseline']=True;self._wr('state.json',st);self.log.append({'kind':'task_added','split':split,'by':by});return 'added; rebaseline required'
    def report(self):
        ids=sorted(p.stem for p in (self.root/'gen').glob('g*.json'));out=[]
        for gid in ids:
            g=self.gen(gid);d,h=g['results']['dev'],g['results']['hold']
            out.append({'id':gid,'parent':g['parent'],'author':g['author'],'status':g['status'],'dev':benchmark.describe(d['passed'],d['n']),'holdout':benchmark.describe(h['passed'],h['n'])})
        cur=self.current();first=self.gen(ids[0])['results'];gain=(cur['results']['dev']['passed']-first['dev']['passed'],cur['results']['hold']['passed']-first['hold']['passed'])
        return {'generations':out,'current':cur['id'],'net_change_since_first':{'dev_questions':gain[0],'holdout_questions':gain[1]},'log_ok':self.log.verify(),'note':'no net improvement yet' if gain==(0,0) else 'small banks: read the intervals, not the counts'}
class AutoRsi:
    """touch() on each person action; tick() from anything that wakes periodically; note() to show in the conversation on return.
    tick() never calls a model: at most it opens ONE short request for the conversation's model."""
    def __init__(self,root,idle_seconds=1800,cooldown_seconds=21600,max_cycles_per_day=2,request_ttl=86400,limits=None,clock=time.time):
        self.root=Path(root);self.s=RsiSession(self.root,clock);self.idle=idle_seconds;self.cool=cooldown_seconds;self.cap=max_cycles_per_day;self.ttl=request_ttl;self.lim=limits or LIMITS;self.clock=clock
    def _st(self):return self.s._rd('auto.json',{'last_activity':0.0,'last_cycle':0.0,'days':{},'tokens_days':{},'tokens_total':0,'last_note':0.0})
    def touch(self):st=self._st();st['last_activity']=self.clock();self.s._wr('auto.json',st)
    def spend(self,tokens):
        st=self._st();day=time.strftime('%Y-%m-%d',time.gmtime(self.clock()));st['tokens_days'][day]=st['tokens_days'].get(day,0)+tokens;st['tokens_total']+=tokens;self.s._wr('auto.json',st)
    def _digest(self,e):
        with (self.root/'digest.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(e,sort_keys=True)+NL)
    def tick(self):
        now=self.clock();st=self._st();day=time.strftime('%Y-%m-%d',time.gmtime(now));no=lambda w:{'ran':False,'reason':w}
        if (self.root/'STOP').exists():return no('stopped by the STOP file')
        state=self.s._rd('state.json')
        if not state or state['current'] is None:return no('not initialised')
        c=self.s._rd('cycle.json')
        if c:
            if now-c['opened']>self.ttl:self.s.cancel('request expired unanswered');return no('an unanswered request expired and was cancelled')
            return {'ran':False,'reason':'a request is waiting for the conversation model','request_ready':True,'kind':c['phase']}
        if self.s._rd('pending.json'):return no('a candidate is waiting for approval')
        if now-st['last_activity']<self.idle:return no('not idle yet')
        if now-st['last_cycle']<self.cool:return no('cooling down')
        if st['days'].get(day,0)>=self.cap:return no('daily cycle cap reached')
        if st['tokens_days'].get(day,0)+self.lim['per_cycle']>self.lim['per_day']:return no('daily token budget would be exceeded')
        if st['tokens_total']+self.lim['per_cycle']>self.lim['total']:return no('total token budget would be exceeded')
        if state['rejects_in_a_row']>=3:return no('plateau: three rejected proposals in a row; stopped until the task bank changes or a person resets it')
        if state['needs_rebaseline'] or state['bank']!=self.s.bank_hash():return no('the task bank changed: a rebaseline is needed')
        try:req=self.s.start_cycle()
        except ValueError as e:return no(str(e))
        if req is None:return no('nothing to improve: every development task already passes (no tokens spent)')
        st['last_cycle']=now;st['days'][day]=st['days'].get(day,0)+1;self.s._wr('auto.json',st)
        return {'ran':True,'request_ready':True,'kind':'propose','est_tokens_cap':self.lim['per_cycle']}
    def respond(self,text,responder='conversation-model'):
        """Feed the conversation model's reply in. Counts estimated tokens against the budgets and logs a one-line digest entry."""
        c=self.s._rd('cycle.json')
        if not c:raise ValueError('no outstanding request')
        toks=est_tokens(c['request']['system'])+est_tokens(c['request']['user'])+est_tokens(text);self.spend(toks)
        out=self.s.submit(text,responder);entry={'ts':self.clock(),'outcome':out,'tokens':toks+c.get('propose_tokens',0)}   # a finished cycle reports BOTH of its turns
        if out=='awaiting_approval':entry['evidence']=self.s._rd('pending.json')['evidence']
        if out in ('awaiting_approval','rejected','rejected_unevaluated','baseline recorded'):self._digest(entry)
        return out
    def note(self):
        """A few lines for the conversation. Empty when nothing happened since the last note."""
        st=self._st();p=self.root/'digest.jsonl'
        items=[json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()] if p.exists() else []
        new=[i for i in items if i['ts']>st['last_note']];waiting=self.s.request() is not None
        wait_line=f"A short request is waiting for you, the conversation's model: run `python -m mitra.rsi {self.root} request`, answer it with one compact JSON reply, then `python -m mitra.rsi {self.root} respond --text <reply>`." if waiting else ''
        if not new:return wait_line
        st['last_note']=self.clock();self.s._wr('auto.json',st);rep=self.s.report();pend=self.s._rd('pending.json')
        lines=[f"Idle self-improvement: {len(new)} step(s) since you were last here, about {sum(i['tokens'] for i in new)} tokens in total."]
        for i in new:
            ev=i.get('evidence');lines.append(f"- {i['outcome']}"+(f" (wins {ev['wins']}, losses {ev['losses']}, evidence {ev['e_value']})" if ev else ''))
        lines.append(f"Generation {rep['current']}: net change since the first, dev {rep['net_change_since_first']['dev_questions']:+d}, holdout {rep['net_change_since_first']['holdout_questions']:+d} ({rep['note']}).")
        if pend:lines.append('A candidate is waiting for your approval.')
        if wait_line:lines.append(wait_line)
        return NL.join(lines)
def main(argv=None):
    import argparse,sys
    a=argparse.ArgumentParser(prog='rsi');a.add_argument('dir');s=a.add_subparsers(dest='cmd',required=True)
    p=s.add_parser('init');p.add_argument('--policy-file');p.add_argument('--max-trials',type=int,default=20)
    p=s.add_parser('respond');p.add_argument('--text');p.add_argument('--file');p.add_argument('--by',default='conversation-model')
    p=s.add_parser('tick');p.add_argument('--idle',type=float,default=1800);p.add_argument('--cooldown',type=float,default=21600);p.add_argument('--cap',type=int,default=2)
    p=s.add_parser('approve');p.add_argument('--by',required=True);p.add_argument('--deny',action='store_true')
    p=s.add_parser('rollback');p.add_argument('--by',required=True);p.add_argument('--reason',default='manual')
    p=s.add_parser('reset-plateau');p.add_argument('--by',required=True)
    p=s.add_parser('add-task');p.add_argument('--question',required=True);p.add_argument('--gold');p.add_argument('--split',required=True);p.add_argument('--by',required=True)
    for n in ('request','rebaseline','touch','note','status','report','cancel'):s.add_parser(n)
    g=a.parse_args(argv);ses=RsiSession(g.dir)
    try:
        if g.cmd=='init':out=ses.start_init(Path(g.policy_file).read_text(encoding='utf-8') if g.policy_file else DEFAULT_POLICY,g.max_trials)
        elif g.cmd=='request':out=ses.request()
        elif g.cmd=='respond':
            text=g.text if g.text is not None else Path(g.file).read_text(encoding='utf-8') if g.file else sys.stdin.read();out=AutoRsi(g.dir).respond(text,g.by)
        elif g.cmd=='tick':out=AutoRsi(g.dir,g.idle,g.cooldown,g.cap).tick()
        elif g.cmd=='touch':AutoRsi(g.dir).touch();return 0      # silent: a hook must add nothing to the conversation for a plain message
        elif g.cmd=='note':print(AutoRsi(g.dir).note());return 0
        elif g.cmd=='approve':out=ses.approve(g.by,not g.deny)
        elif g.cmd=='rollback':out=ses.rollback(g.by,g.reason)
        elif g.cmd=='reset-plateau':ses.reset_plateau(g.by);out='ok'
        elif g.cmd=='add-task':out=ses.add_task(g.question,g.gold,g.split,g.by)
        elif g.cmd=='rebaseline':out=ses.start_rebaseline()
        elif g.cmd=='cancel':ses.cancel('manual');out='ok'
        elif g.cmd=='status':out={'state':ses._rd('state.json'),'pending':ses._rd('pending.json'),'outstanding':ses.request() is not None}
        else:out=ses.report()
        print(json.dumps({'ok':True,'result':out},default=str));return 0
    except (ValueError,KeyError,OSError) as e:
        print(json.dumps({'ok':False,'error':str(e)}));return 1
if __name__=='__main__':
    import sys;sys.exit(main())
