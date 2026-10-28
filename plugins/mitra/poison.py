"""Write-time poisoning detectors that need no model: a CUSUM on the write rate and a Mahalanobis-style outlier score on
embedding vectors. Both only RAISE A FLAG; the provider quarantines the row, and a person decides. Limits: the outlier score uses a
diagonal covariance (a full covariance in several hundred dimensions needs far more rows than a personal store has), so it catches
vectors far from the usual region and will miss a poisoned row placed inside it; the rate CUSUM catches a change in rate and will
miss poisoning delivered at a normal, steady rate. Thresholds are untuned defaults, not calibrated on real traffic."""
import math
class RunningStats:
    """Welford mean and variance per dimension (or for a scalar when dim=1)."""
    def __init__(self,dim):self.n=0;self.mean=[0.0]*dim;self.m2=[0.0]*dim
    def add(self,x):
        self.n+=1
        for i,v in enumerate(x):
            d=v-self.mean[i];self.mean[i]+=d/self.n;self.m2[i]+=d*(v-self.mean[i])
    def var(self,i):return self.m2[i]/(self.n-1) if self.n>1 else 0.0
class OutlierGuard:
    """Flags a vector whose squared standardised distance from the running mean is far above its expectation (about d for d dimensions)."""
    def __init__(self,min_samples=30,k=4.0,eps=1e-6):self.stats=None;self.min=min_samples;self.k=k;self.eps=eps
    def score(self,vec):
        s=self.stats
        if s is None or s.n<self.min or len(vec)!=len(s.mean):return None
        d2=sum((v-s.mean[i])**2/(s.var(i)+self.eps) for i,v in enumerate(vec));d=len(vec)
        return (d2-d)/math.sqrt(2*d)          # roughly standard-normal for in-distribution vectors when d is large
    def is_outlier(self,vec):
        z=self.score(vec);return z is not None and z>self.k
    def update(self,vec):
        if self.stats is None:self.stats=RunningStats(len(vec))
        if len(vec)==len(self.stats.mean):self.stats.add(vec)
class RateCusum:
    """One-sided CUSUM on writes per time bin. The baseline mean and spread are learned from quiet bins and frozen while an alarm is
    active. Alarm when the standardised cumulative excess passes h."""
    def __init__(self,bin_seconds=10.0,k=0.5,h=8.0,warmup_bins=20,min_sd=1.0):
        self.bin=bin_seconds;self.k=k;self.h=h;self.warm=warmup_bins;self.min_sd=min_sd
        self.cur=None;self.count=0;self.stats=RunningStats(1);self.s=0.0;self.alarm=False
    def _sd(self):
        """Spread used for standardising: never below 1 write or below the Poisson spread sqrt(mean), so a short quiet history cannot
        make the detector over-sensitive."""
        return max(self.min_sd,math.sqrt(max(self.stats.mean[0],0.0)),self.stats.var(0)**0.5)
    def _close(self,x):
        sd=self._sd();mu=self.stats.mean[0]
        if self.stats.n>=self.warm:
            self.s=max(0.0,self.s+(x-mu)/sd-self.k);self.alarm=self.s>self.h
        if not self.alarm:self.stats.add([x])
    def observe(self,t):
        """Record one write at time t (seconds). Returns True while the rate is in alarm."""
        b=int(t//self.bin)
        if self.cur is None:self.cur=b
        while self.cur<b:                      # close finished bins, including empty ones, in order (cap the catch-up)
            self._close(self.count);self.count=0;self.cur+=1
            if b-self.cur>1000:self.cur=b
        self.count+=1
        if self.stats.n>=self.warm:           # a bin still being filled can already be far above baseline
            sd=self._sd();live=max(0.0,self.s+(self.count-self.stats.mean[0])/sd-self.k)
            return self.alarm or live>self.h
        return False
