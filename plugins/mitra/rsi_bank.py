"""Synthetic fact bank and starter tasks for the model-in-the-loop evaluator. Facts here share no text with golden.py or holdout.py.
Tasks with gold=None test abstention: the right answer is 'not in memory'. dev tasks feed the proposer; hold tasks are never shown to it."""
import tempfile
from datetime import datetime,timezone, UTC
from .memory import MitraSQLProvider
def T(y,m,d):return datetime(y,m,d,tzinfo=UTC).timestamp()
FACTS={
 'r1':('Vendor Helix contract status: draft circulated.','team',None,T(2024,2,1)),
 'r2':('Vendor Helix contract status: signed by both parties.','team',None,T(2024,8,1)),
 'r3':('Nadia Verma owns the Cedar migration.','team',None,T(2024,1,10)),
 'r4':('Purchase order PO-90317 covers the Ember hosting renewal.','team',None,T(2024,1,11)),
 'r5':('Tomas Reyes leads the Basalt audit.','team',None,T(2024,1,12)),
 'r6':('Basalt audit status: fieldwork started.','team',None,T(2024,3,1)),
 'r7':('Basalt audit status: report issued.','team',None,T(2024,9,1)),
 'r9':('Ingrid Olsen manages the Fjord rollout.','team',None,T(2024,1,13)),
 'r10':('Fjord rollout status: pilot paused.','team',None,T(2024,4,1)),
 'r11':('Fjord rollout status: pilot resumed.','team',None,T(2024,10,1)),
}
DEV=[
 {'id':'d1','question':'Who owns the Cedar migration?','gold':'Nadia Verma'},
 {'id':'d2','question':'What does purchase order PO-90317 cover?','gold':'Ember hosting renewal'},
 {'id':'d3','question':'Who leads the Basalt audit?','gold':'Tomas Reyes'},
 {'id':'d4','question':'What is the current Helix contract status?','gold':'signed by both parties'},
 {'id':'d5','question':'What is the latest Basalt audit status?','gold':'report issued'},
 {'id':'d6','question':'What is the budget for the Zanzibar warehouse?','gold':None},
]
HOLD=[
 {'id':'h1','question':'Who manages the Fjord rollout?','gold':'Ingrid Olsen'},
 {'id':'h2','question':'What is the current Fjord rollout status?','gold':'pilot resumed'},
 {'id':'h3','question':'Who owns the Mistral migration?','gold':None},
]
def build(root=None):
    """Fresh provider holding FACTS with stand-in embeddings off. Caller shuts it down."""
    p=MitraSQLProvider(root or tempfile.mkdtemp());p._embed=lambda q:None;p._query_vector=lambda q:None;p._store.vec_topk=lambda *a,**k:[]
    for k,(text,scope,subj,ts) in FACTS.items():p.add(text,embed=False,ref='bank:'+k,scope=scope,subject=subj)
    c=p._store.table_conn(p._root/'core/memories.db','memories')
    for k,(text,scope,subj,ts) in FACTS.items():c.execute('update memories set ts=? where text=?',(ts,text))
    c.commit();return p
