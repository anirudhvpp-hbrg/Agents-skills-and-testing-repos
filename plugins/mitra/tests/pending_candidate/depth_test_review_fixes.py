# ruff: noqa
import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile,json,sqlite3,subprocess,sys,threading,time,copy
from pathlib import Path
from plugins.mitra.learning_ledger import Ledger
from plugins.mitra import ideas,depth,benchmark
from plugins.mitra.synthesis import save_packet,review_packet
from plugins.mitra.memory import MitraSQLProvider
W=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')
class Base(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(dir=W);self.l=Ledger(Path(self.t.name)/'l.db')
  self.s=self.l.add_source('Revenue grew 12 percent in 2024.','a','d1');self.c=self.l.propose_claim('Revenue grew 12 percent in 2024.','source_assertion',[{'source_id':self.s,'start':0,'end':31}],'a','builder')
 def tearDown(self):self.l.close();self.t.cleanup()
 def idea(self):return {'scope':'a','title':'x','proposer':'me','statements':[{'label':'sourced','text':'Revenue grew 12 percent.','claims':[self.c]},{'label':'speculation','text':'Loops might explain it.'},{'label':'inference','text':'So loops may apply.','from':[0,1]}]}
class Staleness(Base):
 def test_superseded_source_stales_beliefs_and_ideas(self):
  depth.add_belief(self.l,'rev','Revenue up',[self.c],'a',None);i=ideas.propose(self.idea(),self.l)
  e=self.l.record_experiment(self.c,{'prediction':'p','metric':'m','baseline':'b','target':'t'},None,'me');self.l.finish_experiment(e,{'measured':1,'artifact':'x'},'rev')
  self.l.supersede_source(self.s,'Revenue fell.')
  self.assertEqual(depth.beliefs_at(self.l,'rev'),[]);self.assertIn('[STALE]',ideas.render(i,self.l))
  with self.assertRaises(ValueError):ideas.settle(i,e,True,'rev',self.l)
 def test_belief_cannot_cite_bad_claims(self):
  self.l.review_claim(self.c,'rev','reject')
  with self.assertRaises(ValueError):depth.add_belief(self.l,'x','t',[self.c],'a',None)
  with self.assertRaises(ValueError):depth.add_belief(self.l,'x','t',[],'a',None)
 def test_revise_needs_claims_and_not_future(self):
  b=depth.add_belief(self.l,'x','t',[self.c],'a',None,valid_from=1.0,observed_at=1.0)
  with self.assertRaises(ValueError):depth.revise_belief(self.l,b,'u',[])
  with self.assertRaises(ValueError):depth.revise_belief(self.l,b,'u',[self.c],valid_from=time.time()+1e7)
 def test_duplicate_current_and_zero_time(self):
  b=depth.add_belief(self.l,'x','t',[self.c],'a',None,valid_from=0,observed_at=0)
  self.assertEqual(self.l._get('beliefs',b)['valid_from'],0)
  with self.assertRaises(ValueError):depth.add_belief(self.l,'x','not t',[self.c],'a',None)
 def test_recorded_by_keeps_what_was_known(self):
  b=depth.add_belief(self.l,'x','A',[self.c],'a',None,valid_from=1.0,observed_at=1.0);time.sleep(0.02);mid=time.time();time.sleep(0.02)
  depth.revise_belief(self.l,b,'B',[self.c],valid_from=time.time()-0.001)
  self.assertEqual(depth.beliefs_at(self.l,'x',at=time.time(),recorded_by=mid)[0]['text'],'A')
 def test_revised_belief_gets_new_observation_time(self):
  b=depth.add_belief(self.l,'x','A',[self.c],'a',None,'fast',valid_from=1.0,observed_at=1.0);b2=depth.revise_belief(self.l,b,'B',[self.c])
  self.assertNotIn(b2,depth.expired(self.l))
class IdeaChecks(Base):
 def bad(self,mut):
  i=self.idea();mut(i)
  with self.assertRaises(ValueError):ideas.propose(i,self.l)
 def test_unevidenced_hypothesis_cannot_back_a_fact(self):
  h=self.l.propose_claim('maybe 12','hypothesis',[],'a')
  self.bad(lambda i:i['statements'][0].update(claims=[h],text='Revenue grew 12 percent.'))
 def test_flipped_polarity_and_invented_inference_figure(self):
  self.bad(lambda i:i['statements'][0].update(text='Revenue did not grow 12 percent.'))
  self.bad(lambda i:i['statements'][2].update(text='So it will reach 99 percent.'))
 def test_missing_proposer_and_malformed(self):
  self.bad(lambda i:i.pop('proposer'))
  self.assertTrue(ideas.check([],self.l));self.assertTrue(ideas.check({'scope':'a','proposer':'p','statements':['x']},self.l))
  self.assertTrue(ideas.check({'scope':'a','proposer':'p','statements':[{'label':'sourced','text':'x','claims':[['y']]}]},self.l))
 def test_settle_binding_and_single_use(self):
  i=ideas.propose(self.idea(),self.l)
  other=self.l.add_source('Costs fell 3 percent.','a','d2');oc=self.l.propose_claim('Costs fell 3 percent.','source_assertion',[{'source_id':other,'start':0,'end':20}],'a')
  e_other=self.l.record_experiment(oc,{'prediction':'p','metric':'m','baseline':'b','target':'t'},None,'x');self.l.finish_experiment(e_other,{'measured':1,'artifact':'x'},'y')
  with self.assertRaises(ValueError):ideas.settle(i,e_other,True,'rev',self.l)
  e=self.l.record_experiment(self.c,{'prediction':'p','metric':'m','baseline':'b','target':'t'},None,'x');self.l.finish_experiment(e,{'measured':1,'artifact':'x'},'y')
  with self.assertRaises(ValueError):ideas.settle(i,e,'false',self.l and 'rev',self.l)
  with self.assertRaises(ValueError):ideas.settle(i,e,True,' ME ',self.l)
  ideas.settle(i,e,True,'rev',self.l)
  with self.assertRaises(ValueError):ideas.settle(i,e,False,'rev',self.l)
class Reviewers(Base):
 def test_case_and_space_do_not_make_a_new_person(self):
  for name in ('BUILDER','builder ',' Builder'):
   with self.assertRaises(ValueError):self.l.review_claim(self.c,name,'accept')
  self.l.review_claim(self.c,'rev','reject')
  with self.assertRaises(ValueError):self.l.review_claim(self.c,'rev2','accept')
 def test_packet_review_once_and_novelty_staleness(self):
  s2=self.l.add_source('Costs fell 3 percent.','a','d2');c2=self.l.propose_claim('Costs fell 3 percent.','source_assertion',[{'source_id':s2,'start':0,'end':20}],'a')
  nov=self.l.add_source('Prior art search log.','a','n1')
  for c in (self.c,c2):self.l.review_claim(c,'rev','accept')
  p={'scope':'a','proposer':'builder','problem':'p','domains':['x','y'],'premises':[self.c,c2],'bridge':{'status':'hypothesis','mechanism':'m','assumptions':['a'],'disanalogies':['d']},'novelty':{'scope':'searched corpus','searched_sources':[nov],'claim':'c'},'falsifier':'f','experiment':{'metric':'m','baseline':'b','procedure':'p','budget':'1'},'risks':['r'],'unknowns':['u']}
  pid=save_packet(p,self.l)
  with self.assertRaises(ValueError):review_packet(pid,'BUILDER','accept',self.l)
  self.l.supersede_source(nov,'Updated log.')
  with self.assertRaises(ValueError):review_packet(pid,'rev','accept',self.l)
  self.assertEqual(self.l.packet(pid)['status'],'stale')
class Provider(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(dir=W);self.p=MitraSQLProvider(self.tmp.name);self.p._embed=lambda q:None;self.p._query_vector=lambda q:None;self.p._store.vec_topk=lambda *a,**k:[]
 def tearDown(self):self.p.shutdown();self.tmp.cleanup()
 def call(self,**a):return json.loads(self.p.handle_tool_call('memory_search',a))
 def test_graph_edges_are_scoped(self):
  self.p.add('Zephyr kickoff.',embed=False,ref='r',scope='alpha');self.p.add('Marble approved.',embed=False,ref='r',scope='alpha')
  self.p.graph_relate('Zephyr','funds','Project Obsidian Bidco',scope='beta');self.p.graph_relate('Project Obsidian Bidco','owned_by','Marble',scope='beta')
  self.assertFalse(any(r['via'].startswith('graph:') for r in self.call(query='Zephyr',hops=3,scope='alpha')['results']))
  self.p.graph_relate('Zephyr','funds','Pearl',scope='alpha');self.p.graph_relate('Pearl','owned_by','Marble',scope='alpha')
  self.assertTrue(any(r['via'].startswith('graph:') for r in self.call(query='Zephyr',hops=3,scope='alpha')['results']))
 def test_budget_zero_and_malformed_fail_closed(self):
  for bad in ({'max_tokens':0},{'k':'abc'},{'hops':'two'},{'before':'yesterday'},{'max_tokens':'ten'}):
   self.assertIn('error',self.call(query='x',**bad),bad)
 def test_hops_are_capped(self):
  t=time.time();self.call(query='x',hops=10**9);self.assertLess(time.time()-t,5)
 def test_decay_visible_and_stale_belief_hidden(self):
  l=self.p.ledger();s=l.add_source('Meeting is Tuesday.','a','m');c=l.propose_claim('Meeting is Tuesday.','source_assertion',[{'source_id':s,'start':0,'end':19}],'a')
  depth.add_belief(l,'meeting','Tue 3pm',[c],'a',None,'fast',observed_at=1.0,valid_from=1.0)
  self.assertTrue(self.call(query='meeting',subject='meeting',scope='a')['beliefs'][0]['expired'])
  l.supersede_source(s,'Meeting cancelled.');self.assertEqual(self.call(query='meeting',subject='meeting',scope='a')['beliefs'],[])
 def test_correction_api_supersedes_row(self):
  self.p.add('Falcon price is 10.',embed=False,ref='r1');h=self.p.search('Falcon')[0]
  self.assertTrue(self.p.set_status('memories',h['id'],'superseded'));self.assertEqual(self.p.search('Falcon'),[])
 def test_ledger_usable_across_threads(self):
  self.p.ledger();err=[]
  def run():
   try:self.p.beliefs('x')
   except Exception as e:err.append(e)
  th=threading.Thread(target=run);th.start();th.join();self.assertEqual(err,[])
class BenchCli(unittest.TestCase):
 Q=[{'id':'a','question':'q1','gold':'x'}]
 def test_unchecked_citations_not_passed(self):
  r=benchmark.score(self.Q,{'a':{'answer':'x','citations':['FAKE']}});self.assertEqual(r['integrity_gate'],'not_checked')
  r=benchmark.score(self.Q,{'a':{'answer':'x','citations':'abc'}},resolve=lambda c:True);self.assertEqual(r['integrity_gate'],'fail')
 def test_malformed_responses_and_resolver_errors_count_against(self):
  self.assertEqual(benchmark.score(self.Q,{'a':'x'})['missing'],['a'])
  def boom(c):raise RuntimeError
  self.assertEqual(benchmark.score(self.Q,{'a':{'answer':'x','citations':['c']}},resolve=boom)['integrity_gate'],'fail')
 def test_leakage_catches_qa_pair(self):
  self.assertEqual(benchmark.leakage(self.Q,['q1 -> the answer is x']),['a']);self.assertEqual(benchmark.leakage(self.Q,['text about xylophones']),[])
 def test_cli_verify_fails_on_tamper_and_bad_evidence(self):
  root=Path(__file__).resolve().parents[1]
  with tempfile.TemporaryDirectory(dir=W) as t:
   db=str(Path(t)/'l.db')
   def run(*a):
    p=subprocess.run([sys.executable,'-m','mitra.cli','--db',db,*a],cwd=root,capture_output=True,text=True);return p.returncode,p.stdout,p.stderr
   rc,out,_=run('source','--text','abc def','--scope','a','--id','d');self.assertEqual(rc,0)
   rc,_out,err=run('claim','--text','x','--evidence','[1]','--scope','a');self.assertEqual(rc,1);self.assertNotIn('Traceback',err)
   c=sqlite3.connect(db);c.execute("update sources set body=replace(body,'abc','XYZ')");c.commit();c.close()
   self.assertEqual(run('verify')[0],1)
if __name__=='__main__':unittest.main()
