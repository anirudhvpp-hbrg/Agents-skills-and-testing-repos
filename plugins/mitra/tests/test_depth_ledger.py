import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile
from pathlib import Path
try:
 from plugins.mitra.learning_ledger import Ledger
except ImportError: Ledger=None
class LedgerTests(unittest.TestCase):
 def setUp(self):
  self.assertIsNotNone(Ledger,'Evidence ledger has not been implemented')
  self.tmp=tempfile.TemporaryDirectory(dir=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')); self.l=Ledger(Path(self.tmp.name)/'ledger.db')
 def tearDown(self):
  if hasattr(self,'l'):self.l.close(); self.tmp.cleanup()
 def source(self):return self.l.add_source('Orchid needs 12 hours.','alpha','doc:1')
 def claim(self,s,**kw):return self.l.propose_claim('Orchid needs 12 hours.','source_assertion',[{'source_id':s,'start':0,'end':21}],scope='alpha',proposer='builder',**kw)
 def test_span_and_review(self):
  s=self.source(); c=self.claim(s)
  with self.assertRaises(ValueError):self.l.review_claim(c,'builder','accept')
  self.l.review_claim(c,'reviewer','accept'); self.assertEqual(self.l.claim(c)['status'],'reviewed'); self.assertTrue(self.l.verify_audit())
 def test_fake_and_wrong_scope(self):
  s=self.source()
  for e,scope in [([{'source_id':'fake','start':0,'end':2}],'alpha'),([{'source_id':s,'start':0,'end':999}],'alpha'),([{'source_id':s,'start':0,'end':5}],'beta')]:
   with self.assertRaises(ValueError): self.l.propose_claim('Bad','source_assertion',e,scope=scope)
  self.assertEqual(self.l.count('claims'),0)
 def test_source_change_invalidates(self):
  s=self.source(); c=self.claim(s); self.l.review_claim(c,'reviewer','accept'); new=self.l.supersede_source(s,'Orchid needs 15 hours.'); self.assertNotEqual(new,s); self.assertEqual(self.l.claim(c)['status'],'stale')
  with self.assertRaises(ValueError):self.l.review_claim(c,'reviewer','accept')
  self.assertTrue(self.l.verify_audit())
 def test_hypothesis_not_fact(self):
  with self.assertRaises(ValueError):self.l.propose_claim('Claimed fact','verified',[],scope='alpha')
  h=self.l.propose_claim('Maybe useful','hypothesis',[],scope='alpha'); self.assertEqual(self.l.claim(h)['kind'],'hypothesis')
 def test_restore_and_tamper(self):
  s=self.source(); self.claim(s); dest=Path(self.tmp.name)/'backup.db'; self.l.backup(dest); other=Ledger(dest); self.assertEqual(other.count('claims'),1); self.assertTrue(other.verify_audit()); other.close()
  self.l.conn.execute("update sources set body=replace(body,'Orchid','Tampered')"); self.l.conn.commit(); self.assertFalse(self.l.verify_audit())
 def test_prediction_precedes_outcome(self):
  s=self.source(); c=self.claim(s); eid=self.l.record_experiment(c,{'prediction':'faster','metric':'seconds','baseline':10,'target':8},None,'builder'); self.l.finish_experiment(eid,{'measured':9,'artifact':'fixture:run'},'reviewer'); self.assertTrue(self.l.verify_audit())
 def test_two_connections_preserve_events(self):
  self.source(); other=Ledger(Path(self.tmp.name)/'ledger.db'); other.add_source('Other evidence','alpha','doc:2'); other.close(); self.assertTrue(self.l.verify_audit()); self.assertEqual(self.l.count('sources'),2)
if __name__=='__main__':unittest.main()

