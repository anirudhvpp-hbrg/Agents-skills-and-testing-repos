import math,os
def wilson(k,n,z=1.96):
 if n==0:return (0.0,1.0)
 p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return (max(0.0,c-h),min(1.0,c+h))
def leakage(questions,corpus_texts):
 """Flags any question whose gold answer appears as a whole word/phrase in the corpus the system may read."""
 import re
 bad=[]
 for q in questions:
  a=str(q.get('gold','')).strip().lower()
  if a and any(re.search(r'(?<!\w)'+re.escape(a)+r'(?!\w)',str(t).lower()) for t in corpus_texts):bad.append(q['id'])
 return bad
def score(questions,responses,resolve=None):
 ids=[q['id'] for q in questions]
 if len(set(ids))!=len(ids):raise ValueError('duplicate question ids')
 unknown=sorted(set(responses)-set(ids))
 if unknown:raise ValueError(f'unknown response ids: {unknown}')
 ok=0;unsupported=[];missing=[];wrong=[];unchecked=[]
 for q in questions:
  r=responses.get(q['id'])
  if not isinstance(r,dict) or not isinstance(r.get('answer'),str):missing.append(q['id']);continue
  cites=r.get('citations',[])
  if not isinstance(cites,list):unsupported.append(q['id']);continue
  if resolve is not None:
   try:good=bool(cites) and all(resolve(c) for c in cites)
   except Exception:good=False
   if not good:unsupported.append(q['id']);continue
  elif cites:unchecked.append(q['id'])
  if r['answer'].strip().lower()==str(q['gold']).strip().lower():ok+=1
  else:wrong.append(q['id'])
 n=len(ids);lo,hi=wilson(ok,n)
 return {'n':n,'correct':ok,'accuracy':ok/n if n else 0.0,'ci95':[lo,hi],'missing':missing,'unsupported_or_fabricated_citation':unsupported,'wrong':wrong,'citations_unchecked':unchecked,'integrity_gate':'fail' if unsupported else ('not_checked' if unchecked else 'pass')}
def preflight(adapter,endpoint=None,budget_usd=None):
 if adapter=='hindsight' and not (endpoint or os.environ.get('HINDSIGHT_ENDPOINT')):return 'NOT RUN: no authorized endpoint'
 if budget_usd is None:return 'NOT RUN: no fixed budget'
 return 'ready'

def clopper_pearson(k,n,alpha=0.05):
 """Exact binomial interval for k successes in n trials. Use it instead of a bare percentage."""
 import math
 if n<=0 or not 0<=k<=n:raise ValueError('need 0 <= k <= n and n > 0')
 def cdf_ge(p):return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
 def cdf_le(p):return sum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
 def solve(f,target,increasing):
  lo,hi=0.0,1.0
  for _ in range(80):
   mid=(lo+hi)/2
   if (f(mid)<target)==increasing:lo=mid
   else:hi=mid
  return (lo+hi)/2
 lower=0.0 if k==0 else solve(cdf_ge,alpha/2,True)
 upper=1.0 if k==n else solve(cdf_le,alpha/2,False)
 return (lower,upper)
def describe(k,n):
 lo,hi=clopper_pearson(k,n);return f'{k}/{n} questions (95% interval {lo*100:.0f}-{hi*100:.0f}%)'
def mrr(ranked_lists,golds):
 """Mean reciprocal rank of the first gold item in each ranked list (0 if absent)."""
 rr=[]
 for r,g in zip(ranked_lists,golds):
  rr.append(next((1/(i+1) for i,x in enumerate(r) if x in g),0.0))
 return sum(rr)/len(rr) if rr else 0.0
def precision_at_k(ranked,gold,k):
 top=ranked[:k];return sum(1 for x in top if x in gold)/k if k>0 else 0.0
