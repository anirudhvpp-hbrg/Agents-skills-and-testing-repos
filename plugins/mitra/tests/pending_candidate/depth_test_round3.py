# ruff: noqa
import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile,json,sqlite3,subprocess,sys,random,itertools,math
from pathlib import Path
from unittest import mock
from plugins.mitra.learning_ledger import Ledger
from plugins.mitra.shred import KeyVault
from plugins.mitra import ideas,depth,anchor,smt,sequential,conformal,tsq,review_queue as rq,memory,harness_session as hs
from plugins.mitra.memory import MitraSQLProvider
W=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')
ROOT=Path(__file__).resolve().parents[1]
def db_text(l):
    """Every stored byte a reader of the database could see: all table bodies and the raw file."""
    l.conn.execute('pragma wal_checkpoint(FULL)');rows=[]
    for t in ('events','sources','claims','packets','experiments','ideas','beliefs'):rows+=[str(r) for r in l.conn.execute(f'select * from {t}')]
    return ' '.join(rows)+' '+Path(l.path).read_bytes().decode('latin-1')
class Shred(unittest.TestCase):
 SECRET='Client Zephyr budget is 9 million.'
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(dir=W);d=Path(self.t.name);self.vault=KeyVault(d/'keys');self.l=Ledger(d/'l.db',self.vault)
  self.s=self.l.add_source(self.SECRET,'a','doc',subject='client-zephyr')
  self.c=self.l.propose_claim(self.SECRET,'source_assertion',[{'source_id':self.s,'start':0,'end':len(self.SECRET)}],'a')
 def tearDown(self):self.l.close();self.t.cleanup()
 def idea(self):return {'scope':'a','proposer':'me','title':'t','statements':[{'label':'sourced','text':'Zephyr budget is 9 million.','claims':[self.c]}]}
 def test_database_never_holds_the_plaintext(self):
  blob=db_text(self.l);self.assertNotIn('Zephyr',blob);self.assertNotIn('9 million',blob)
  self.l.add_source('Open note about Boreal.','a','open');self.assertIn('Boreal',db_text(self.l))   # control: unsealed text is visible, so the check can fail
  self.assertEqual(self.l.claim(self.c)['text'],None);self.assertEqual(self.l.quote_of(self.l.claim(self.c)['evidence'][0]),self.SECRET)
 def test_sealed_evidence_still_drives_the_fact_check(self):
  self.assertEqual(ideas.check(self.idea(),self.l),[]);bad=self.idea();bad['statements'][0]['text']='Zephyr budget is 4 million.'
  self.assertTrue(ideas.check(bad,self.l))
 def test_destroying_the_key_erases_content_but_the_chain_still_verifies(self):
  r=self.l.erase_subject('client-zephyr');self.assertEqual(r,{'key_destroyed':True,'claims_erased':1})
  self.assertTrue(self.l.verify_audit());self.assertFalse(self.vault.has('client-zephyr'))
  p=subprocess.run([sys.executable,str(ROOT/'mitra'/'verify_standalone.py'),str(self.l.path)],capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stdout)
  self.assertEqual(self.l.claim(self.c)['status'],'erased')
  with self.assertRaises(ValueError):self.l.quote_of(self.l.claim(self.c)['evidence'][0])
  with self.assertRaises(ValueError):self.l.evidence([{'source_id':self.s,'start':0,'end':5}],'a')
  self.assertTrue(ideas.check(self.idea(),self.l))
  fresh=Ledger(self.l.path,KeyVault(Path(self.t.name)/'keys'))
  with self.assertRaises(ValueError):fresh.quote_of(fresh.claim(self.c)['evidence'][0])
  fresh.close()
 def test_derived_rows_on_sealed_claims_are_refused_so_no_plaintext_outlives_the_key(self):
  with self.assertRaises(ValueError):ideas.propose(self.idea(),self.l)
  with self.assertRaises(ValueError):depth.add_belief(self.l,'budget','Nine million',[self.c],'a')
  self.assertNotIn('Zephyr',db_text(self.l))
 def test_ciphertext_is_bound_to_its_subject(self):
  self.vault.seal('other-client','x');sealed=dict(self.l._get('sources',self.s)['sealed']);sealed['subject']='other-client'
  with self.assertRaises(ValueError):self.vault.open(sealed)
 def test_superseded_sealed_source_stays_sealed_and_mixing_is_refused(self):
  n=self.l.supersede_source(self.s,'Client Zephyr budget is 11 million.');self.assertNotIn('11 million',db_text(self.l));self.assertTrue(self.l._get('sources',n)['sealed'])
  open_s=self.l.add_source('Open note about Boreal.','a','open2')
  with self.assertRaises(ValueError):self.l.propose_claim('mix','source_assertion',[{'source_id':n,'start':0,'end':6},{'source_id':open_s,'start':0,'end':4}],'a')
class Merkle(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory(dir=W);d=Path(self.t.name);self.db=d/'l.db';self.k=d/'k.pem';self.pub=d/'k.pub';self.a=d/'a.jsonl'
  anchor.generate_key(self.k,self.pub);self.l=Ledger(self.db);s=self.l.add_source('abc def','a','d');self.s=s
  self.c=self.l.propose_claim('abc','source_assertion',[{'source_id':s,'start':0,'end':3}],'a')
 def tearDown(self):self.l.close();self.t.cleanup()
 def body(self,t,i):return self.l.conn.execute(f'select body from {t} where id=?',(i,)).fetchone()[0]
 def test_inclusion_and_non_inclusion_proofs(self):
  tree=smt.from_ledger(self.db);root=tree.root();k=smt.key_of('claims',self.c)
  self.assertTrue(smt.verify(root,k,self.body('claims',self.c),tree.prove(k)))
  self.assertFalse(smt.verify(root,k,self.body('claims',self.c)+' ',tree.prove(k)))              # altered body
  ghost=smt.key_of('claims','not-a-real-id');self.assertTrue(smt.verify(root,ghost,None,tree.prove(ghost)))   # proof of absence
  self.assertFalse(smt.verify(root,k,None,tree.prove(k)))                                         # cannot claim a present row is absent
  self.assertFalse(smt.verify(root,k,self.body('claims',self.c),tree.prove(k)[:-1]))
 def test_absence_at_anchor_time_survives_later_additions(self):
  before=smt.from_ledger(self.db);anchor.write_anchor(self.db,self.a,self.k,with_smt=True)
  later=self.l.propose_claim('def','source_assertion',[{'source_id':self.s,'start':4,'end':7}],'a');k=smt.key_of('claims',later)
  rec=json.loads(self.a.read_text(encoding='utf-8').splitlines()[0]);self.assertEqual(rec['smt_root'],before.root())
  self.assertTrue(smt.verify(rec['smt_root'],k,None,before.prove(k)));self.assertNotEqual(smt.from_ledger(self.db).root(),rec['smt_root'])
 def test_root_is_signed_and_standalone_accepts_it(self):
  rec=anchor.write_anchor(self.db,self.a,self.k,with_smt=True);self.assertEqual(anchor.verify_anchors(self.db,self.a,self.pub),[])
  p=subprocess.run([sys.executable,str(ROOT/'mitra'/'verify_standalone.py'),str(self.db),'--anchors',str(self.a),'--pub',str(self.pub)],capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stdout)
  forged=dict(rec,smt_root='00'*32);self.a.write_text(json.dumps(forged)+chr(10),encoding='utf-8')
  self.assertTrue(any('bad signature' in x for x in anchor.verify_anchors(self.db,self.a,self.pub)))
class Sequential(unittest.TestCase):
 def test_known_values(self):
  self.assertAlmostEqual(sequential.e_value(0,0),1.0);self.assertAlmostEqual(sequential.e_value(1,0),1.0);self.assertAlmostEqual(sequential.e_value(7,0),16.0);self.assertAlmostEqual(sequential.e_value(8,0),256/9)
  self.assertEqual(sequential.wins_needed(0),8);self.assertEqual(sequential.wins_needed(1),11)
  self.assertEqual(sequential.paired({1:0,2:1,3:2},{'1':2,'2':1,'3':1}),(1,1))
 def test_false_positive_rate_stays_below_alpha_under_continuous_peeking(self):
  rng=random.Random(3);hits=0
  for _ in range(2000):
   w=l=0
   for _ in range(200):
    if rng.random()<0.5:w+=1
    else:l+=1
    if sequential.significant(sequential.e_value(w,l)):hits+=1;break
  self.assertLessEqual(hits/2000,0.06,hits/2000)
 def test_power_when_the_candidate_really_is_better(self):
  rng=random.Random(4);hits=0
  for _ in range(300):
   w=l=0
   for _ in range(60):
    if rng.random()<0.8:w+=1
    else:l+=1
    if sequential.significant(sequential.e_value(w,l)):hits+=1;break
  self.assertGreater(hits/300,0.9)
 def test_session_logs_the_evidence_and_can_require_it(self):
  with tempfile.TemporaryDirectory(dir=W) as t:
   a=hs.Session(Path(t)/'a');a.init(max_trials=3,start={'RECENCY_BAND':1.0,'LEX_W':0.6})
   self.assertEqual(a.propose({'RECENCY_BAND':0.6,'LEX_W':0.6},'model'),'awaiting_approval')
   e=[json.loads(l)['entry'] for l in (Path(t)/'a'/'trials.jsonl').read_text(encoding='utf-8').splitlines()][-1]['evidence'];self.assertGreaterEqual(e['wins'],1);self.assertLess(e['e_value'],20)
   b=hs.Session(Path(t)/'b');b.init(max_trials=3,start={'RECENCY_BAND':1.0,'LEX_W':0.6},require_evidence=True)
   self.assertEqual(b.propose({'RECENCY_BAND':0.6,'LEX_W':0.6},'model'),'rejected')
   last=[json.loads(l)['entry'] for l in (Path(t)/'b'/'trials.jsonl').read_text(encoding='utf-8').splitlines()][-1];self.assertIn('anytime-valid',last['reason'])
class Packing(unittest.TestCase):
 def test_optimal_beats_greedy_on_a_crafted_case_and_keeps_rank_order(self):
  items=[{'id':'A','text':'6','value':10},{'id':'B','text':'5','value':7},{'id':'C','text':'5','value':7}];c=lambda t:int(t)
  g=depth.pack(items,10,c);o=depth.pack_optimal(items,10,c)
  self.assertEqual([x['id'] for x in g['items']],['A']);self.assertEqual([x['id'] for x in o['items']],['B','C']);self.assertEqual(o['omitted'],['A']);self.assertEqual(o['total_value'],14.0)
  with self.assertRaises(ValueError):depth.pack_optimal(items,0,c)
 def test_matches_exhaustive_search_on_random_instances(self):
  rng=random.Random(9)
  for _ in range(200):
   n=rng.randint(1,8);items=[{'id':i,'text':str(rng.randint(1,9)),'value':rng.randint(1,20)} for i in range(n)];B=rng.randint(1,20);c=lambda t:int(t)
   best=max(sum(items[i]['value'] for i in sub) for r in range(n+1) for sub in itertools.combinations(range(n),r) if sum(int(items[i]['text']) for i in sub)<=B)
   self.assertEqual(depth.pack_optimal(items,B,c)['total_value'],best)
 def test_tool_option_reports_omissions(self):
  with tempfile.TemporaryDirectory(dir=W) as t:
   p=MitraSQLProvider(t);p._embed=lambda q:None;p._query_vector=lambda q:None;p._store.vec_topk=lambda *a,**k:[]
   for i in range(6):p.add(f'Orchid note {i} '+'filler '*(10*i),embed=False,ref='r')
   r=json.loads(p.handle_tool_call('memory_search',{'query':'Orchid','max_tokens':150,'pack':'optimal'}));self.assertIn('omitted',r);self.assertTrue(r['results']);p.shutdown()
class Graph(unittest.TestCase):
 G={'a':['b'],'b':['a','c'],'c':['b','d'],'d':['c']}
 def test_ppr_decays_with_distance_sums_to_one_and_respects_hops_and_mask(self):
  p=depth.ppr({'a':1.0},lambda n:self.G[n],hops=3);self.assertAlmostEqual(sum(p.values()),1.0,6);self.assertTrue(p['b']>p['c']>p['d']>0 and p['a']>p['c'])   # beyond the seed's neighbourhood scores fall with distance; a degree-2 neighbour can outscore the seed itself
  self.assertNotIn('d',depth.ppr({'a':1.0},lambda n:self.G[n],hops=2))
  m=depth.ppr({'a':1.0},lambda n:self.G[n],hops=3,allow=lambda n:n!='c');self.assertNotIn('c',m);self.assertNotIn('d',m)
 def test_provider_ppr_mode_reaches_two_hops_only_when_asked_and_stays_in_scope(self):
  with tempfile.TemporaryDirectory(dir=W) as t:
   p=MitraSQLProvider(t);p._embed=lambda q:None;p._query_vector=lambda q:None;p._store.vec_topk=lambda *a,**k:[]
   p.add('Zephyr kickoff happened.',embed=False,ref='r',scope='alpha');p.add('Quartz budget approved in March.',embed=False,ref='r',scope='alpha')
   p.graph_relate('Zephyr','funds','Marble',scope='alpha');p.graph_relate('Marble','owned_by','Quartz',scope='alpha')
   call=lambda **a:json.loads(p.handle_tool_call('memory_search',{'query':'Zephyr','graph_mode':'ppr','scope':'alpha',**a}))['results']
   self.assertTrue(any('Quartz' in r['text'] and r['via'].startswith('graph:') for r in call(hops=2)));self.assertFalse(any('Quartz' in r['text'] for r in call(hops=1)))
   p.graph_relate('Zephyr','funds','Pearl',scope='beta');p.graph_relate('Pearl','owned_by','Quartz',scope='beta')
   self.assertFalse(any(r['via'].startswith('graph:') for r in json.loads(p.handle_tool_call('memory_search',{'query':'Zephyr','graph_mode':'ppr','scope':'gamma','hops':3}))['results']));p.shutdown()
class Fusion(unittest.TestCase):
 def cands(self):return [{'id':'A','lex':1.0,'sim':0.0},{'id':'B','lex':0.9,'sim':0.0},{'id':'C','lex':0.05,'sim':0.95},{'id':'D','lex':0.04,'sim':0.9}]
 def test_zsum_does_not_let_a_sparse_vector_arm_dominate_while_rrf_does(self):
  c=self.cands();depth.fuse_zsum(c);order=[x['id'] for x in sorted(c,key=lambda x:-x['score'])];self.assertLess(order.index('A'),order.index('C'))
  cs=self.cands();lex={x['id']:i for i,x in enumerate(sorted(cs,key=lambda x:-x['lex']))};vec={x['id']:i for i,x in enumerate(sorted([x for x in cs if x['sim']>0],key=lambda x:-x['sim']))}
  rrf={x['id']:1/(60+lex[x['id']]+1)+(1/(60+vec[x['id']]+1) if x['id'] in vec else 0) for x in cs};self.assertGreater(rrf['C'],rrf['A'])   # rank fusion promotes the sparse arm's top row
 def test_zsum_degrades_to_lexical_when_no_vectors_exist(self):
  c=[{'id':i,'lex':v,'sim':0.0} for i,v in (('a',1.0),('b',0.5),('c',0.2))];depth.fuse_zsum(c);self.assertEqual([x['id'] for x in sorted(c,key=lambda x:-x['score'])],['a','b','c'])
 def test_provider_runs_in_zsum_mode(self):
  with tempfile.TemporaryDirectory(dir=W) as t:
   p=MitraSQLProvider(t);p._embed=lambda q:None;p._query_vector=lambda q:[1.0,0.0];p._store.vec_topk=lambda *a,**k:[]
   p.add('Orchid exact note.',embed=False,ref='r')
   with mock.patch.object(memory,'FUSION','zsum'):self.assertEqual(len(p.search('Orchid exact')),1)
   p.shutdown()
class Entailment(unittest.TestCase):
 def test_threshold_arithmetic_and_empirical_coverage(self):
  self.assertIsNone(conformal.threshold([0.9]*18,0.05));self.assertIsNotNone(conformal.threshold([0.9]*19,0.05));self.assertEqual(conformal.min_calibration_size(0.05),19)
  miss=[]
  for seed in range(5):
   rng=random.Random(seed);cal=[min(1,max(0,rng.gauss(0.8,0.1))) for _ in range(200)];tau=conformal.threshold(cal,0.05)
   test=[min(1,max(0,rng.gauss(0.8,0.1))) for _ in range(20000)];miss.append(sum(1 for x in test if x<tau)/len(test))
  self.assertLessEqual(sum(miss)/len(miss),0.06,miss)
 def test_scorer_plugs_into_propose_and_is_off_by_default(self):
  with tempfile.TemporaryDirectory(dir=W) as t:
   l=Ledger(Path(t)/'l.db');txt='Revenue grew 12 percent in 2024.';s=l.add_source(txt,'a','d');c=l.propose_claim(txt,'source_assertion',[{'source_id':s,'start':0,'end':len(txt)}],'a')
   idea={'scope':'a','proposer':'p','title':'x','statements':[{'label':'sourced','text':'Revenue grew 12 percent.','claims':[c]}]}
   score=lambda st,q:len(set(st.lower().split())&set(q.lower().split()))/len(set(st.lower().split()))
   self.assertEqual(ideas.check(idea,l),[]);self.assertTrue(ideas.check(idea,l,scorer=score))                         # scorer without a threshold is refused
   self.assertEqual(ideas.check(idea,l,scorer=score,threshold=0.5),[]);self.assertTrue(ideas.check(idea,l,scorer=lambda a,b:0.1,threshold=0.5))
   ideas.propose(idea,l,scorer=score,threshold=0.5)
   with self.assertRaises(ValueError):ideas.propose(idea,l,scorer=lambda a,b:0.0,threshold=0.5)
   l.close()
class Timestamp(unittest.TestCase):
 def test_request_bytes_match_the_rfc3161_structure(self):
  d='ab'*32;der=tsq.build_tsq(d,nonce=0x1234)
  exp=bytes.fromhex('020101')+bytes.fromhex('3031'+'300d'+'0609608648016503040201'+'0500'+'0420'+d)+bytes.fromhex('02021234'+'0101ff')
  self.assertEqual(der,bytes([0x30,len(exp)])+exp);tag,_=tsq.parse(der);self.assertEqual(tag,0x30)
  with self.assertRaises(ValueError):tsq.build_tsq('abcd')
  self.assertIn('application/timestamp-query',tsq.curl_command('https://tsa.example/ts','q.tsq','r.tsr'))
 def test_a_large_nonce_keeps_the_integer_positive(self):
  der=tsq.build_tsq('00'*32,nonce=(1<<63)-1);self.assertEqual(der[-8-2-3:-3][0:1],b'\x02')
class Calibration(unittest.TestCase):
 def test_platt_improves_brier_on_a_miscalibrated_score(self):
  rng=random.Random(1);s=[rng.random() for _ in range(3000)];y=[1 if rng.random()<x**3 else 0 for x in s]
  a,b=rq.platt_fit(s[:1500],y[:1500]);self.assertGreater(a,0)
  cal=[1/(1+math.exp(-(a*x+b))) for x in s[1500:]];self.assertLess(rq.brier(cal,y[1500:]),rq.brier(s[1500:],y[1500:]))
if __name__=='__main__':unittest.main()
