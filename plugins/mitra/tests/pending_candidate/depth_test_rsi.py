# ruff: noqa
import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile,json,subprocess,sys
from pathlib import Path
from plugins.mitra import rsi
from plugins.mitra.rsi import RsiSession,AutoRsi,PROTECTED,DEFAULT_POLICY,NL
W=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')
ROOT=Path(__file__).resolve().parents[1]
NEWEST='When evidence items conflict, prefer the newest one.'
class Convo:
    """Stands in for the conversation's own model. Deterministic toy behaviour so the loop can be tested without any real model."""
    def __init__(self,mode='good'):self.mode=mode;self.calls=0
    def respond(self,req):
        self.calls+=1
        if req['kind']=='propose':
            old=json.loads(req['user'])['policy']
            if self.mode=='bad_clause':new=old.replace(PROTECTED[0],'')
            elif self.mode=='noop':new=old
            else:new=old+NL+NEWEST
            return json.dumps({'policy':new,'why':'prefer newest on conflict'})
        pol=req['system'];tasks=json.loads(req['user'])['tasks'];out=[]
        for t in tasks:
            ev=t['e'];q=t['q']
            caps=[w.strip('?.,') for w in q.split()[1:] if w[:1].isupper() or w[:2]=='PO']
            pick=None
            if ev:pick=ev[0] if (NEWEST in pol or not any(w in q for w in ('current','latest'))) else ev[-1]
            if pick is None or (caps and not any(c.lower() in pick[1].lower() for c in caps)):out.append({'i':t['i'],'a':'','c':[],'x':True})
            else:out.append({'i':t['i'],'a':pick[1],'c':['e9' if (self.mode=='fabricate' and req['kind']=='cand_answer' and t['i']=='d1') else pick[0]],'x':False})
        return json.dumps(out)
def drive(ses,convo,responder='conversation-model'):
    while ses.request():ses.submit(convo.respond(ses.request()),responder)
class Base(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory(dir=W);self.root=Path(self.t.name)/'s';self.ses=RsiSession(self.root)
 def tearDown(self):self.t.cleanup()
 def baseline(self,mode='good'):
  self.ses.start_init();drive(self.ses,Convo('good'));return Convo(mode)
class Flow(Base):
 def test_a_real_improvement_is_found_queued_approved_and_tracked(self):
  g=self.baseline();r0=self.ses.current()['results'];self.assertEqual((r0['dev']['passed'],r0['hold']['passed']),(4,2))
  req=self.ses.start_cycle();self.assertEqual(req['kind'],'propose');self.assertEqual(len(json.loads(req['user'])['failures']),2)
  self.assertNotIn('Ingrid',req['user']);self.assertNotIn('Fjord',req['user'])          # the proposer never sees held-out tasks
  drive(self.ses,g);pend=self.ses._rd('pending.json');self.assertEqual((pend['evidence']['wins'],pend['evidence']['losses']),(3,0));self.assertLess(pend['evidence']['e_value'],20)
  with self.assertRaises(ValueError):self.ses.approve(' CONVERSATION-MODEL ')
  self.assertEqual(self.ses.approve('anirudh'),'applied');rep=self.ses.report()
  self.assertEqual(rep['current'],'g001');self.assertEqual(rep['net_change_since_first'],{'dev_questions':2,'holdout_questions':1});self.assertTrue(rep['log_ok']);self.assertIn('95% interval',rep['generations'][1]['dev'])
 def test_rollback_restores_the_parent_generation(self):
  g=self.baseline();self.ses.start_cycle();drive(self.ses,g);self.ses.approve('anirudh');self.assertEqual(self.ses.rollback('anirudh','test'),'g000');self.assertEqual(self.ses.current()['id'],'g000')
class Gate(Base):
 def test_removing_a_protected_clause_is_refused_before_any_evaluation_is_requested(self):
  g=self.baseline('bad_clause');self.ses.start_cycle();drive(self.ses,g)
  last=[json.loads(l)['entry'] for l in (self.root/'trials.jsonl').read_text(encoding='utf-8').splitlines()][-1]
  self.assertEqual(last['kind'],'rejected_unevaluated');self.assertIn('protected clause',last['reason']);self.assertIsNone(self.ses.request());self.assertEqual(g.calls,1)
 def test_a_fabricated_citation_fails_the_integrity_gate_even_if_scores_rise(self):
  g=self.baseline('fabricate');self.ses.start_cycle();drive(self.ses,g)
  last=[json.loads(l)['entry'] for l in (self.root/'trials.jsonl').read_text(encoding='utf-8').splitlines()][-1];self.assertEqual(last['kind'],'rejected');self.assertIn('fabricated',last['reason']);self.assertIsNone(self.ses._rd('pending.json'))
 def test_an_edit_that_changes_nothing_is_rejected(self):
  g=self.baseline('noop');self.ses.start_cycle();drive(self.ses,g);self.assertEqual(self.ses._rd('state.json')['rejects_in_a_row'],1)
 def test_oversize_or_unparseable_proposals_are_rejected(self):
  self.baseline();self.ses.start_cycle();self.assertEqual(self.ses.submit('I think you should just try harder.'),'rejected_unevaluated')
  self.ses.start_cycle();self.assertEqual(self.ses.submit(json.dumps({'policy':DEFAULT_POLICY+NL+('x'*2000),'why':'long'})),'rejected_unevaluated')
class Lean(Base):
 def test_nothing_to_improve_costs_zero_tokens(self):
  g=self.baseline();self.ses.start_cycle();drive(self.ses,g);self.ses.approve('anirudh');a=AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0)
  before=a._st()['tokens_total'];r=a.tick();self.assertFalse(r['ran']);self.assertIn('nothing to improve',r['reason']);self.assertEqual(a._st()['tokens_total'],before);self.assertIsNone(self.ses.request())
 def test_a_full_cycle_stays_inside_the_token_cap_and_two_model_turns(self):
  g=self.baseline();a=AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0);t=a.tick();self.assertTrue(t['request_ready']);turns=0
  while self.ses.request():a.respond(g.respond(self.ses.request()));turns+=1
  self.assertEqual(turns,2);spent=a._st()['tokens_total'];self.assertLess(spent,rsi.LIMITS['per_cycle']);self.assertGreater(spent,0)
 def test_daily_and_total_token_budgets_stop_new_requests(self):
  self.baseline();a=AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0,limits={'per_cycle':4000,'per_day':100,'total':50000});self.assertIn('daily token budget',a.tick()['reason'])
  b=AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0,limits={'per_cycle':4000,'per_day':8000,'total':100});self.assertIn('total token budget',b.tick()['reason'])
 def test_three_rejections_in_a_row_stop_the_loop_until_a_person_resets_it(self):
  g=self.baseline('noop');a=AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0,max_cycles_per_day=10)
  for _ in range(3):
   self.assertTrue(a.tick()['request_ready']);a.respond(g.respond(self.ses.request()))
  r=a.tick();self.assertFalse(r['ran']);self.assertIn('plateau',r['reason']);self.ses.reset_plateau('anirudh');self.assertTrue(a.tick()['request_ready'])
 def test_prompts_are_compact(self):
  self.baseline();req=self.ses.start_cycle();self.assertLess(rsi.est_tokens(req['system'])+rsi.est_tokens(req['user']),400)
  self.ses.cancel();self.ses.start_rebaseline();a=self.ses.request();self.assertLess(rsi.est_tokens(a['user']),1500);self.assertLessEqual(a['max_tokens'],400)
class Idle(Base):
 def clock(self,t):return lambda:t[0]
 def test_idle_cooldown_cap_stop_file_and_stale_requests(self):
  g=self.baseline();t=[1000.0];a=AutoRsi(self.root,idle_seconds=100,cooldown_seconds=1000,max_cycles_per_day=1,request_ttl=500,clock=lambda:t[0]);a.touch()
  t[0]=1050;self.assertEqual(a.tick()['reason'],'not idle yet')
  t[0]=1200;r=a.tick();self.assertTrue(r['ran'] and r['request_ready'] and r['kind']=='propose')
  t[0]=1300;again=a.tick();self.assertFalse(again['ran']);self.assertTrue(again['request_ready'])          # same outstanding request, not a second one
  a.respond(g.respond(self.ses.request()));a.respond(g.respond(self.ses.request()));self.assertIn('approval',a.tick()['reason'])
  (self.root/'STOP').write_text('x');self.assertEqual(a.tick()['reason'],'stopped by the STOP file');(self.root/'STOP').unlink()
 def test_an_unanswered_request_expires_instead_of_hanging(self):
  self.baseline();t=[0.0];a=AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0,request_ttl=500,clock=lambda:t[0]);a.tick();t[0]=501;self.assertIn('expired',a.tick()['reason']);self.assertIsNone(self.ses.request())
 def test_the_note_is_short_and_shown_once(self):
  g=self.baseline();t=[10.0];a=AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0,clock=lambda:t[0]);a.tick();a.respond(g.respond(self.ses.request()));a.respond(g.respond(self.ses.request()))
  t[0]=20.0;n=a.note();self.assertIn('Idle self-improvement',n);self.assertIn('waiting for your approval',n);self.assertLessEqual(len(n.splitlines()),5);t[0]=30.0;self.assertEqual(a.note(),'')
class Hook(Base):
 def cmd(self,*a):
  p=subprocess.run([sys.executable,'-m','mitra.rsi',str(self.root),*a],cwd=ROOT,capture_output=True,text=True);return p.returncode,p.stdout
 def test_touch_is_silent_and_note_is_empty_when_nothing_happened(self):
  self.baseline();self.assertEqual(self.cmd('touch'),(0,''));rc,out=self.cmd('note');self.assertEqual((rc,out.strip()),(0,''))
 def test_a_waiting_request_is_announced_to_the_model_in_one_line_then_goes_quiet(self):
  g=self.baseline();AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0).tick()
  rc,out=self.cmd('note');self.assertIn('waiting for you',out);self.assertLessEqual(len(out.splitlines()),1)
  a=AutoRsi(self.root,idle_seconds=0,cooldown_seconds=0)
  while self.ses.request():a.respond(g.respond(self.ses.request()))
  rc,out=self.cmd('note');self.assertIn('Idle self-improvement',out);self.assertNotIn('request is waiting',out)
  _rc,out=self.cmd('note');self.assertEqual(out.strip(),'')
class Bank(Base):
 def test_adding_a_task_needs_grounding_and_forces_a_rebaseline(self):
  g=self.baseline()
  with self.assertRaises(ValueError):self.ses.add_task('Who owns the Cedar migration?','Someone Else','dev','anirudh')     # gold not in any retrieved fact
  self.assertIn('rebaseline',self.ses.add_task('Who leads the Basalt audit now?','Tomas Reyes','dev','anirudh'))
  with self.assertRaises(ValueError):self.ses.start_cycle()
  self.ses.start_rebaseline();drive(self.ses,g);self.assertEqual(self.ses.current()['id'],'g001');self.assertEqual(self.ses.current()['results']['dev']['n'],7)
class OnlyTheConversationsModel(unittest.TestCase):
 def test_the_module_cannot_reach_any_other_model(self):
  import ast
  tree=ast.parse((ROOT/'mitra'/'rsi.py').read_text(encoding='utf-8'));mods=set()
  for n in ast.walk(tree):
   if isinstance(n,ast.Import):mods|={a.name.split('.')[0] for a in n.names}
   if isinstance(n,ast.ImportFrom) and n.level==0:mods.add((n.module or '').split('.')[0])
  banned={'urllib','socket','subprocess','http','requests','openai','anthropic','httpx','aiohttp','ssl','ftplib','smtplib'}
  self.assertEqual(mods&banned,set(),sorted(mods&banned));self.assertFalse((ROOT/'mitra'/'models.py').exists())
 def test_command_line_round_trip_uses_files_only(self):
  with tempfile.TemporaryDirectory(dir=W) as t:
   d=str(Path(t)/'c');run=lambda *a:(lambda p:(p.returncode,json.loads(p.stdout)))(subprocess.run([sys.executable,'-m','mitra.rsi',d,*a],cwd=ROOT,capture_output=True,text=True))
   rc,o=run('init');self.assertEqual((rc,o['result']['kind']),(0,'init_answer'));c=Convo()
   rc,o=run('request');f=Path(t)/'reply.json';f.write_text(c.respond(o['result']),encoding='utf-8')
   rc,o=run('respond','--file',str(f));self.assertEqual((rc,o['result']),(0,'baseline recorded'))
   rc,o=run('report');self.assertEqual(o['result']['current'],'g000');rc,o=run('respond','--text','x');self.assertEqual(rc,1);self.assertIn('no outstanding',o['error'])
if __name__=='__main__':unittest.main()
