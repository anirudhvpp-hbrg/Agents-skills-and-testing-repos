import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile
from pathlib import Path
from plugins.mitra.learning_ledger import Ledger
from plugins.mitra import ideas,depth
class D(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(dir=_pl.Path(_tf.gettempdir(),'mitra-depth-tests'));self.l=Ledger(Path(self.t.name)/'l.db')
  self.s=self.l.add_source('Revenue grew 12 percent in 2024.','a','d1');self.c=self.l.propose_claim('Revenue grew 12 percent in 2024.','source_assertion',[{'source_id':self.s,'start':0,'end':31}],'a')
 def tearDown(self):self.l.close();self.t.cleanup()
 def idea(self,**k):
  i={'scope':'a','title':'x','proposer':'me','statements':[{'label':'sourced','text':'Revenue grew 12 percent.','claims':[self.c]},{'label':'speculation','text':'Feedback loops in control theory might explain it.'},{'label':'inference','text':'So loops may apply here.','from':[0,1]}]};i.update(k);return i
 def test_free_connection_allowed_without_review(self):
  i=ideas.propose(self.idea(),self.l);r=ideas.render(i,self.l);self.assertIn('[SPECULATION]',r);self.assertIn('[OPEN]',r)
 def test_invented_figure_and_source_rejected(self):
  bad=self.idea();bad['statements'][0]['text']='Revenue grew 40 percent.'
  with self.assertRaises(ValueError):ideas.propose(bad,self.l)
  bad=self.idea();bad['statements'][0]['claims']=['fake']
  with self.assertRaises(ValueError):ideas.propose(bad,self.l)
  bad=self.idea();bad['statements'][2]['from']=[]
  with self.assertRaises(ValueError):ideas.propose(bad,self.l)
 def test_promotion_needs_reported_experiment(self):
  i=ideas.propose(self.idea(),self.l)
  e=self.l.record_experiment(self.c,{'prediction':'p','metric':'m','baseline':'b','target':'t'},None,'me')
  with self.assertRaises(ValueError):ideas.settle(i,e,True,'rev',self.l)
  self.l.finish_experiment(e,{'measured':1,'artifact':'run1'},'rev')
  with self.assertRaises(ValueError):ideas.settle(i,e,True,'me',self.l)
  ideas.settle(i,e,True,'rev',self.l);self.assertIn('[SUPPORTED]',ideas.render(i,self.l))
 def test_beliefs_two_clocks_and_history(self):
  b=depth.add_belief(self.l,'framework','Uses React',[self.c],'a',None,valid_from=100.0,observed_at=100.0)
  depth.revise_belief(self.l,b,'Uses Vue',[self.c],valid_from=200.0)
  self.assertEqual(depth.beliefs_at(self.l,'framework')[0]['text'],'Uses Vue')
  self.assertEqual(depth.beliefs_at(self.l,'framework',at=150.0)[0]['text'],'Uses React')
  with self.assertRaises(ValueError):depth.revise_belief(self.l,b,'x',[self.c])
  self.assertTrue(self.l.verify_audit())
 def test_decay(self):
  b=depth.add_belief(self.l,'meeting','Tue 3pm',[self.c],'a',None,'fast',observed_at=1.0);self.assertEqual(depth.expired(self.l,now=1e9),[b])
 def test_pack_skips_not_stops_and_discloses(self):
  r=depth.pack([{'id':1,'text':'a'*40},{'id':2,'text':'b'*4000},{'id':3,'text':'c'*40}],30);self.assertEqual([x['id'] for x in r['items']],[1,3]);self.assertEqual(r['omitted'],[2])
 def test_spread_needs_three_hops(self):
  g={'a':['b'],'b':['c'],'c':['d'],'d':[]};self.assertNotIn('d',depth.spread({'a':1.0},lambda n:g[n],hops=2));self.assertIn('d',depth.spread({'a':1.0},lambda n:g[n],hops=3))
if __name__=='__main__':unittest.main()
