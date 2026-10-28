# ruff: noqa
import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile,json,subprocess,sys
from pathlib import Path
from unittest import mock
from plugins.mitra.learning_ledger import Ledger
from plugins.mitra import depth,harness_session as hs,harness_loop as hl,memory,golden,holdout
W=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')
class Trust(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(dir=W);self.l=Ledger(Path(self.t.name)/'l.db')
  self.s=self.l.add_source('Framework is React today. Framework is Vue today.','a','d')
  def claim(a,b,tier,**k):return self.l.propose_claim('x','source_assertion',[{'source_id':self.s,'start':a,'end':b}],'a',tier=tier,**k)
  self.hi=claim(0,24,'user_confirmed');self.lo=claim(25,48,'agent_written');self.unk=claim(0,24,'unknown')
 def tearDown(self):self.l.close();self.t.cleanup()
 def test_belief_trust_is_weakest_input_and_cannot_be_overclaimed(self):
  b=depth.add_belief(self.l,'x','t',[self.hi,self.lo],'a');self.assertEqual(self.l._get('beliefs',b)['trust'],'agent_written')
  with self.assertRaises(ValueError):depth.add_belief(self.l,'y','t',[self.lo],'a',1)
 def test_legacy_backfill_is_never_confirmed(self):
  c=self.l.propose_claim('x','source_assertion',[{'source_id':self.s,'start':0,'end':24}],'a',tier='user_confirmed',origin='backfill')
  self.assertEqual(self.l.claim(c)['tier'],'unknown')
 def test_lower_trust_revision_is_contested_not_applied(self):
  b=depth.add_belief(self.l,'fw','React',[self.hi],'a',valid_from=1.0,observed_at=1.0)
  c=depth.revise_belief(self.l,b,'Vue',[self.lo],proposer='agent')
  self.assertEqual(depth.beliefs_at(self.l,'fw')[0]['text'],'React')
  with self.assertRaises(ValueError):depth.resolve_contest(self.l,c,True,'AGENT')
  new=depth.resolve_contest(self.l,c,True,'owner');self.assertEqual(depth.beliefs_at(self.l,'fw')[0]['text'],'Vue');self.assertEqual(self.l._get('beliefs',new)['supersedes'],b)
  with self.assertRaises(ValueError):depth.resolve_contest(self.l,c,True,'owner')
 def test_contest_goes_stale_if_belief_moved_on(self):
  b=depth.add_belief(self.l,'fw','React',[self.hi],'a',valid_from=1.0,observed_at=1.0)
  c=depth.revise_belief(self.l,b,'Vue',[self.lo]);depth.revise_belief(self.l,b,'Svelte',[self.hi])
  with self.assertRaises(ValueError):depth.resolve_contest(self.l,c,True,'owner')
 def test_equal_or_better_trust_revision_applies_and_min_trust_filters(self):
  b=depth.add_belief(self.l,'fw','React',[self.lo],'a',valid_from=1.0,observed_at=1.0);depth.revise_belief(self.l,b,'Vue',[self.hi])
  self.assertEqual(depth.beliefs_at(self.l,'fw',min_trust='operator_curated')[0]['text'],'Vue')
  self.assertEqual(depth.beliefs_at(self.l,'fw',min_trust='user_confirmed')[0]['text'],'Vue')
  depth.add_belief(self.l,'g','t',[self.lo],'a');self.assertEqual(depth.beliefs_at(self.l,'g',min_trust='tool_observed'),[])
class Session(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory(dir=W);self.s=hs.Session(Path(self.t.name)/'s');self.s.init(max_trials=3,start={'RECENCY_BAND':1.0,'LEX_W':0.6})
 def tearDown(self):self.t.cleanup()
 def test_judge_sets_are_independent(self):self.assertEqual(hs.overlap(),[])
 def test_overlap_refuses_to_start(self):
  with mock.patch.dict(holdout.FACTS,{'dup':golden.FACTS['f1']}):
   with self.assertRaises(ValueError):hs.Session(Path(self.t.name)/'s2').init()
 def test_good_proposal_waits_for_a_different_person(self):
  self.assertEqual(self.s.propose({'RECENCY_BAND':0.6,'LEX_W':0.6},'model'),'awaiting_approval')
  self.assertEqual(self.s.status()['policy']['RECENCY_BAND'],1.0)
  with self.assertRaises(ValueError):self.s.approve(' MODEL ')
  with self.assertRaises(ValueError):self.s.propose({'RECENCY_BAND':0.5,'LEX_W':0.6},'model')
  self.assertEqual(self.s.approve('anirudh'),'applied');self.assertEqual(self.s.status()['policy']['RECENCY_BAND'],0.6)
 def test_rejected_edit_is_never_respent_and_budget_ends(self):
  self.assertEqual(self.s.propose({'RECENCY_BAND':0.6,'LEX_W':0.0},'model'),'awaiting_approval');self.s.approve('anirudh',accept=False)
  self.assertEqual(self.s.propose({'RECENCY_BAND':0.6,'LEX_W':0.0},'model'),'duplicate_skipped');self.assertEqual(self.s.status()['used'],1)
  self.assertEqual(self.s.propose({'RECENCY_BAND':9,'LEX_W':0.0},'model'),'rejected_unevaluated')
  self.assertEqual(self.s.propose({'RECENCY_BAND':0.65,'LEX_W':0.6},'model'),'awaiting_approval');self.s.approve('anirudh',False)
  self.assertEqual(self.s.propose({'RECENCY_BAND':0.8,'LEX_W':0.6},'model'),'rejected')   # ties or regresses: refused, recorded
  with self.assertRaises(ValueError):self.s.propose({'RECENCY_BAND':0.7,'LEX_W':0.6},'model')    # budget of 3 spent
  self.assertTrue(self.s.status()['log_ok'])
 def test_judge_change_is_detected(self):
  with mock.patch.object(hs,'judge_fingerprint',return_value='different'):
   with self.assertRaises(ValueError):self.s.propose({'RECENCY_BAND':0.6,'LEX_W':0.6},'model')
 def test_cli_roundtrip(self):
  root=Path(__file__).resolve().parents[1]
  def run(*a):
   p=subprocess.run([sys.executable,'-m','mitra.harness_session',str(Path(self.t.name)/'c'),*a],cwd=root,capture_output=True,text=True);return p.returncode,json.loads(p.stdout)
  self.assertEqual(run('init','--max-trials','2')[0],0)
  rc,_o=run('propose','{"RECENCY_BAND":0.5,"LEX_W":0.6}','--by','model');self.assertEqual(rc,0)
  self.assertEqual(run('approve','--by','model')[0],1);self.assertEqual(run('status')[0],0)
class NegativeControl(unittest.TestCase):
 def test_judge_catches_a_deliberately_broken_search(self):
  """gbrain's 'forced probe': a judge that cannot fail proves nothing. Break scope isolation and the judge must flag it."""
  real=memory.MitraSQLProvider.search_all
  def broken(self,query,k=8,scope=None,**kw):return real(self,query,k,scope=None,**kw)   # drops the scope filter
  with mock.patch.object(memory.MitraSQLProvider,'search_all',broken):
   r=hl.judge(hl.DEFAULT)
  self.assertTrue(r['auto_fail']);self.assertFalse(hl.gate(hl.judge(hl.DEFAULT),r)[0])
if __name__=='__main__':unittest.main()
