# ruff: noqa
import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile,json
from pathlib import Path
from plugins.mitra import harness_loop as h, memory
W=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')
BAD={'RECENCY_BAND':1.0,'LEX_W':0.6}
def fixed(*seq):
    it=iter(seq);return lambda p,hist:next(it)
class Loop(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory(dir=W);self.log=Path(self.t.name)/'trials.jsonl'
 def tearDown(self):self.t.cleanup()
 def entries(self):return [json.loads(l)['entry'] for l in self.log.read_text(encoding='utf-8').splitlines()]
 def test_recovers_from_degraded_policy_and_restores_constants(self):
  before=(memory.RECENCY_BAND,memory.LEX_W)
  out=h.run_loop(BAD,fixed({'RECENCY_BAND':0.6,'LEX_W':0.6}),self.log,max_trials=1)
  self.assertEqual(out['RECENCY_BAND'],0.6);self.assertEqual((memory.RECENCY_BAND,memory.LEX_W),before)
  e=self.entries();self.assertEqual(e[1]['kind'],'accepted');self.assertEqual(e[-1]['kind'],'budget_exhausted');self.assertTrue(h.TrialLog(self.log).verify())
 def test_tie_is_rejected_so_policy_does_not_drift(self):
  out=h.run_loop(h.DEFAULT,fixed({'RECENCY_BAND':0.6,'LEX_W':0.0}),self.log,max_trials=1)
  self.assertEqual(out,h.DEFAULT);self.assertEqual(self.entries()[1]['reason'],'no strict dev improvement')
 def test_regression_on_one_question_is_rejected(self):
  out=h.run_loop(h.DEFAULT,fixed({'RECENCY_BAND':0.8,'LEX_W':0.6}),self.log,max_trials=1)
  self.assertEqual(out,h.DEFAULT);self.assertIn('regressed',self.entries()[1]['reason'])
 def test_integrity_failure_blocks_even_a_higher_score(self):
  base=h.judge(h.DEFAULT);cand=dict(base,dev=base['dev']+4,auto_fail=[13])
  self.assertFalse(h.gate(base,cand)[0])
  cand=dict(base,dev=base['dev']+4,dev_by_q={**base['dev_by_q'],1:0});self.assertFalse(h.gate(base,cand)[0])
  cand=dict(base,dev=base['dev']+4,hold=base['hold']-1);self.assertFalse(h.gate(base,cand)[0])
  cand={'ok':False,'error':'boom'};self.assertFalse(h.gate(base,cand)[0])
 def test_out_of_bounds_and_unknown_knobs_never_evaluated(self):
  calls=[];real=h.judge
  def spy(p):calls.append(p);return real(p)
  h.run_loop(h.DEFAULT,fixed({'RECENCY_BAND':5,'LEX_W':0.6},{'RECENCY_BAND':0.6,'LEX_W':0.6,'EVIL':1}),self.log,max_trials=2,judge_fn=spy)
  self.assertEqual(len(calls),1);self.assertEqual([e['kind'] for e in self.entries()[1:3]],['rejected_unevaluated']*2)
 def test_proposer_crash_is_logged_and_budget_end_visible(self):
  def boom(p,hist):raise RuntimeError('x')
  h.run_loop(h.DEFAULT,boom,self.log,max_trials=2);k=[e['kind'] for e in self.entries()]
  self.assertEqual(k,['baseline','proposer_error','proposer_error','budget_exhausted'])
 def test_log_tamper_detected(self):
  h.run_loop(h.DEFAULT,fixed({'RECENCY_BAND':0.6,'LEX_W':0.0}),self.log,max_trials=1)
  self.assertIn('no strict dev improvement',self.log.read_text(encoding='utf-8'))
  self.log.write_text(self.log.read_text(encoding='utf-8').replace('"reason": "no strict dev improvement"','"reason": "fine"'),encoding='utf-8')
  self.assertFalse(h.TrialLog(self.log).verify())
 def test_proposer_sees_only_accept_reject(self):
  seen=[]
  def prop(p,hist):seen.append(list(hist));return {'RECENCY_BAND':0.7,'LEX_W':0.6}
  h.run_loop(h.DEFAULT,prop,self.log,max_trials=2);self.assertEqual(seen,[[],[False]])
if __name__=='__main__':unittest.main()
