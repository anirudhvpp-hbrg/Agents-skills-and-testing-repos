import tempfile as _tf, pathlib as _pl
_pl.Path(_tf.gettempdir(),'mitra-depth-tests').mkdir(exist_ok=True)
import unittest,tempfile,random,sqlite3,time
from pathlib import Path
from plugins.mitra.learning_ledger import Ledger
from plugins.mitra import review_queue as rq
W=_pl.Path(_tf.gettempdir(),'mitra-depth-tests')
TIERS=['user_confirmed','operator_curated','tool_observed','agent_written','unknown','external_untrusted']
def build(path,n,rule,seed=1,pending=0):
    """n decided claims then `pending` undecided ones, created in time order through the real Ledger API."""
    rng=random.Random(seed);l=Ledger(path)
    text=' '.join(f'Fact {i} holds with value {i*3}.' for i in range(400))
    s=l.add_source(text,'a','doc')
    def make(i):
        a=rng.randrange(0,len(text)-80);b=a+rng.choice([8,20,40,70]);tier=rng.choice(TIERS);who=rng.choice(['alice','bot'])
        claim=text[a:b] if rng.random()<0.8 else 'Claim without words from the quote '+str(i)
        c=l.propose_claim(claim,rng.choice(['source_assertion','inference']),[{'source_id':s,'start':a,'end':b}],'a',proposer=who,tier=tier)
        return c,tier,who
    for i in range(n):
        c,tier,who=make(i);rej=rule(rng,tier,who);l.review_claim(c,'reviewer','reject' if rej else 'accept');time.sleep(0.0005)
    ids=[make(i)[0] for i in range(pending)]
    return l,ids
structured=lambda rng,tier,who:(rng.random()<0.9) if (TIER_BAD(tier) or who=='bot') else (rng.random()<0.08)
def TIER_BAD(t):return t in ('agent_written','unknown','external_untrusted')
class RQ(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory(dir=W);self.db=Path(self.t.name)/'l.db'
 def tearDown(self):self.t.cleanup()
 def test_cold_start_says_so_and_uses_fixed_rule(self):
  l,ids=build(self.db,8,structured,pending=5);l.close();r=rq.rank(rq.load(self.db))
  self.assertEqual(r['model'],'heuristic');self.assertIn('cold start',r['note']);self.assertEqual(sorted(q['id'] for q in r['queue']),sorted(ids))
 def test_learns_a_real_pattern_on_later_decisions(self):
  l,_ids=build(self.db,160,structured,pending=0);l.close();e=rq.evaluate(rq.load(self.db))
  self.assertGreater(e['auc'],0.8,e)
 def test_negative_control_random_labels_do_not_produce_signal(self):
  l,_ids=build(self.db,160,lambda rng,t,w:rng.random()<0.4,seed=7);l.close();e=rq.evaluate(rq.load(self.db))
  self.assertLess(e['auc'],0.68,e);self.assertGreater(e['auc'],0.32,e)
 def test_learned_ranking_puts_risky_pending_first(self):
  l,ids=build(self.db,160,structured,pending=40);l.close();d=rq.load(self.db);r=rq.rank(d);self.assertEqual(r['model'],'learned')
  tier={i:d['claims'][i]['tier'] for i in ids};top=[tier[q['id']] for q in r['queue'][:10]];bottom=[tier[q['id']] for q in r['queue'][-10:]]
  self.assertGreater(sum(TIER_BAD(t) for t in top),sum(TIER_BAD(t) for t in bottom))
 def test_ranks_only_never_drops_or_changes_anything(self):
  l,ids=build(self.db,60,structured,pending=12);before=l.conn.execute('select count(*) from events').fetchone()[0];l.close()
  self.db.read_bytes() if False else None
  d=rq.load(self.db);r=rq.rank(d);self.assertEqual(sorted(q['id'] for q in r['queue']),sorted(ids))
  l=Ledger(self.db);self.assertEqual(l.conn.execute('select count(*) from events').fetchone()[0],before);self.assertTrue(l.verify_audit());l.close()
  c=rq.connect_ro(self.db)
  with self.assertRaises(sqlite3.OperationalError):c.execute("update claims set body='x'")
  c.close()
 def test_aging_stops_old_low_risk_items_starving(self):
  l,_ids=build(self.db,160,structured,pending=30);l.close();d=rq.load(self.db);now=time.time()
  low=min(rq.rank(d,now)['queue'],key=lambda q:q['base_risk'])['id']
  pos=lambda dd:[q['id'] for q in rq.rank(dd,now)['queue']].index(low)
  before=pos(d);d['claims'][low]['recorded_at']=now-300*86400    # same item, but it has been waiting 300 days
  self.assertLess(pos(d),before);self.assertLessEqual(rq.rank(d,now)['queue'][pos(d)]['score']-rq.rank(d,now)['queue'][pos(d)]['base_risk'],rq.AGING_CAP+1e-9)
 def test_label_leak_guard_proposer_rate_excludes_self(self):
  hist=[{'id':'a','proposer':'p','state':'reject'},{'id':'b','proposer':'p','state':'accept'}]
  self.assertEqual(rq._prior(hist,skip='a')['p'],(1/3,1));self.assertEqual(rq._prior(hist)['p'],(2/4,2))
 def test_wording_is_not_a_feature(self):
  self.assertFalse(any('word' in f or 'token' in f for f in rq.FEATURES))
if __name__=='__main__':unittest.main()
