# ruff: noqa
import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile,json,threading
from pathlib import Path
from unittest import mock
from plugins.mitra import benchmark,memory,golden,holdout,harness_session as hs,harness_loop as hl,review_queue as rq
W=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')
class Stats(unittest.TestCase):
 def test_clopper_pearson_known_values(self):
  lo,hi=benchmark.clopper_pearson(6,6);self.assertAlmostEqual(lo,0.541,3);self.assertEqual(hi,1.0)
  lo,hi=benchmark.clopper_pearson(3,6);self.assertAlmostEqual(lo,0.118,3);self.assertAlmostEqual(hi,0.882,3)
  self.assertEqual(benchmark.clopper_pearson(0,6)[0],0.0)
  with self.assertRaises(ValueError):benchmark.clopper_pearson(7,6)
 def test_reports_questions_with_interval_not_bare_points(self):
  g=golden.run(W);self.assertEqual((g['questions_passed'],g['questions_run']),(13,13));self.assertIn('95% interval',g['summary'])
  h=holdout.run();self.assertIn('6/6 questions (95% interval 54-100%)',h['summary'])
 def test_mrr_and_precision(self):
  self.assertEqual(benchmark.mrr([['a','b'],['x','a'],['q']],[['a'],['a'],['a']]),0.5);self.assertEqual(benchmark.precision_at_k(['a','b','c'],['a','c'],2),0.5)
  g=golden.run(W);self.assertEqual(g['mrr'],1.0);self.assertEqual(g['mrr_questions'],7)
class Session(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory(dir=W);self.root=Path(self.t.name)/'s';hs.Session(self.root).init(max_trials=5,start={'RECENCY_BAND':1.0,'LEX_W':0.6})
 def tearDown(self):self.t.cleanup()
 def test_concurrent_proposers_cannot_corrupt_or_double_spend(self):
  out=[]
  def go(i):
   try:out.append(hs.Session(self.root).propose({'RECENCY_BAND':0.6,'LEX_W':0.6},f'model{i}'))
   except ValueError as e:out.append('refused:'+str(e))
  th=[threading.Thread(target=go,args=(i,)) for i in range(3)]
  [x.start() for x in th];[x.join() for x in th]
  self.assertEqual(sum(1 for o in out if o=='awaiting_approval'),1,out)
  for name in ('state.json','policy.json','rejected.json','pending.json'):json.loads((self.root/name).read_text(encoding='utf-8'))
  self.assertTrue(hs.Session(self.root).status()['log_ok']);self.assertFalse((self.root/'.lock').exists())
 def test_status_shows_questions_with_intervals(self):
  st=hs.Session(self.root).status();self.assertIn('95% interval',st['dev_questions']);self.assertIn('95% interval',st['holdout_questions'])
 def test_changing_the_judge_ends_the_session(self):
  with mock.patch.object(hs,'judge_fingerprint',return_value='x'):
   with self.assertRaises(ValueError):hs.Session(self.root).propose({'RECENCY_BAND':0.6,'LEX_W':0.6},'m')
class Ranker(unittest.TestCase):
 def test_proposer_feature_is_capped(self):
  self.assertEqual(rq.PROPOSER_CAP,(0.2,0.8))
  claims={};it={'type':'claim','body':{'tier':'unknown','kind':'source_assertion','origin':'live','evidence':[],'text':'t'},'proposer':'p','id':'i','t':0}
  hi=dict(zip(rq.FEATURES,rq.featurize(it,claims,{'p':(0.99,50)})));lo=dict(zip(rq.FEATURES,rq.featurize(it,claims,{'p':(0.001,50)})))
  self.assertEqual(hi['proposer_reject_rate'],0.8);self.assertEqual(lo['proposer_reject_rate'],0.2)
class Recency(unittest.TestCase):
 def judged(self,lam):
  with mock.patch.object(memory,'RECENCY_MODE','decay'),mock.patch.object(memory,'RECENCY_LAMBDA',lam):return golden.run(W),holdout.run()
 def test_decay_mode_passes_only_in_a_narrow_window_so_band_stays_default(self):
  # measured sweep: both banks fully pass for lambda in about [0.002, 0.005]; 0.001 is too weak to reorder, 0.05 buries a relevant older row
  for lam in (0.002,0.003,0.005):
   g,h=self.judged(lam);self.assertEqual((g['questions_passed'],h['questions_passed']),(13,6),lam)
  g,h=self.judged(0.001);self.assertLess(g['questions_passed'],13)
  g,h=self.judged(0.05);self.assertLess(h['questions_passed'],6)
  self.assertEqual(memory.RECENCY_MODE,'band')
 def test_band_mode_has_a_wide_plateau_then_a_cliff(self):
  for b in (0.3,0.5,0.6,0.65):
   with mock.patch.object(memory,'RECENCY_BAND',b):self.assertEqual(golden.run(W)['questions_passed'],13,b)
 def test_band_cliff_at_high_values(self):
  with mock.patch.object(memory,'RECENCY_BAND',0.8):self.assertLess(golden.run(W)['questions_passed'],13)
if __name__=='__main__':unittest.main()
