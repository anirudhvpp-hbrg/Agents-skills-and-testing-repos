"""Split-conformal threshold for an entailment scorer. Given scores for statements known to be entailed by their quotes
(calibration set), pick tau so that a new truly-entailed statement scores below tau with probability at most alpha
(marginal over the calibration draw, assuming exchangeability). A statement scoring below tau is rejected.
This module supplies only the calibration arithmetic and the plug-in point in ideas.propose. NO entailment model is included
or run here: the scorer is whatever callable you pass, and without one the check is simply off."""
import math
def threshold(calibration_scores,alpha=0.05):
    """Largest-k rule: tau is the k-th smallest calibration score, k=floor(alpha*(n+1)). Returns None when n is too small to
    give any guarantee (needs n >= 1/alpha - 1)."""
    s=sorted(calibration_scores);n=len(s);k=math.floor(alpha*(n+1))
    if k<1:return None
    return s[k-1]
def min_calibration_size(alpha=0.05):return math.ceil(1/alpha-1)
