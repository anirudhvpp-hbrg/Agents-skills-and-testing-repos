"""Anytime-valid evidence for 'candidate is better than baseline' from paired question outcomes.
Wins and losses are counted per question (ties dropped). Under the null the chance of a win is 1/2; the mixture e-value uses a
uniform prior on the win probability: E = Beta(w+1,l+1) / 0.5^(w+l). By Ville's inequality, rejecting when E >= 1/alpha keeps the
false-positive rate at or below alpha however often it is checked. This is STRICTER than 'strict improvement on a small bank':
one win and no losses gives E=1.0, so small banks cannot justify a change. It speaks to generalisation beyond the bank."""
import math
def e_value(wins,losses):
    if wins<0 or losses<0:raise ValueError('counts must be non-negative')
    n=wins+losses
    return math.exp(math.lgamma(wins+1)+math.lgamma(losses+1)-math.lgamma(n+2)+n*math.log(2))
def paired(base_by_q,cand_by_q):
    """Wins/losses per question, matching ids as strings (JSON may have turned ints into strings)."""
    b={str(k):v for k,v in base_by_q.items()};c={str(k):v for k,v in cand_by_q.items()}
    w=sum(1 for k in b if c.get(k,0)>b[k]);l=sum(1 for k in b if c.get(k,0)<b[k]);return w,l
def significant(e,alpha=0.05):return e>=1/alpha
def wins_needed(losses=0,alpha=0.05):
    """Smallest number of wins that reaches 1/alpha for a given number of losses."""
    w=0
    while not significant(e_value(w,losses),alpha):
        w+=1
        if w>10000:return None
    return w
