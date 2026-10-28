# ruff: noqa
import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,subprocess,sys,tempfile,json
from pathlib import Path
from plugins.mitra.benchmark import score,wilson,leakage,preflight
Q=[{'id':'a','question':'q1','gold':'x'},{'id':'b','question':'q2','gold':'y'},{'id':'c','question':'q3','gold':'z'}]
class B(unittest.TestCase):
 def test_missing_stays_in_denominator(self):
  r=score(Q,{'a':{'answer':'x'}});self.assertEqual((r['n'],r['correct']),(3,1));self.assertEqual(r['missing'],['b','c'])
 def test_unknown_and_duplicate_ids(self):
  with self.assertRaises(ValueError):score(Q,{'zzz':{'answer':'x'}})
  with self.assertRaises(ValueError):score(Q+[Q[0]],{})
 def test_fabricated_citation_fails_gate(self):
  r=score(Q,{'a':{'answer':'x','citations':['nope']}},resolve=lambda c:c=='ok');self.assertEqual(r['integrity_gate'],'fail');self.assertEqual(r['correct'],0)
 def test_wilson_and_leak(self):
  lo,hi=wilson(5,10);self.assertTrue(0.2<lo<0.5<hi<0.8);self.assertEqual(wilson(0,0),(0.0,1.0))
  self.assertEqual(leakage(Q,['the answer is x here']),['a'])
 def test_preflight_fail_closed(self):
  self.assertTrue(preflight('hindsight',budget_usd=5).startswith('NOT RUN'));self.assertTrue(preflight('mitra').startswith('NOT RUN'))
class CLI(unittest.TestCase):
 def test_roundtrip(self):
  root=Path(__file__).resolve().parents[1]
  with tempfile.TemporaryDirectory(dir=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')) as t:
   db=str(Path(t)/'l.db')
   def run(*a):
    p=subprocess.run([sys.executable,'-m','mitra.cli','--db',db,*a],cwd=root,capture_output=True,text=True);return p.returncode,json.loads(p.stdout)
   rc,o=run('source','--text','Systems use feedback.','--scope','alpha','--id','doc:1');self.assertEqual(rc,0);sid=o['result']
   rc,o=run('claim','--text','Systems use feedback.','--evidence',json.dumps([{'source_id':sid,'start':0,'end':21}]),'--scope','alpha');self.assertEqual(rc,0);cid=o['result']
   rc,o=run('review-claim',cid,'--reviewer','builder','--decision','accept');self.assertEqual(rc,1)
   rc,o=run('review-claim',cid,'--reviewer','rev','--decision','accept');self.assertEqual(rc,0)
   rc,o=run('claim','--text','x','--evidence','[]','--scope','alpha');self.assertEqual(rc,1)
   rc,o=run('verify');self.assertEqual(rc,0)
if __name__=='__main__':unittest.main()
