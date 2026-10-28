# Possible errors in the source books

Flagged by the readers on 2026-10-22 and listed in their reports. Each one comes from pdftotext output, so check
the printed page before citing it as a book error. Where the engine implements the formula, it follows the
standard form (noted).

## Kneusel, Math for Deep Learning

- K1 Mann-Whitney U: printed n(n-1)/2; the standard form is n(n+1)/2. Engine `mann_whitney` uses n(n+1)/2.
- K1-78 cross product: the middle component shows a0b2 - a2b0, the negative of the standard a2b0 - a0b2.
- K1-82 Ch.1: the prose gives p = 0.027 while the printed output is 0.0218.
- K1 beta distribution: "a = b is uniform" holds only for a = b = 1.
- K1 quantiles: the description is imprecise.
- K1 birthday simulation: draws from 364 values, not 365.
- K1 Kronecker and block-matrix examples: too garbled to reproduce.
- K1-02 / K1-60: treats a large p-value as confidence that two samples share a process; it is only lack of evidence.
- K2-97: "the product of two symmetric matrices commutes (AB = BA)" is false in general.
- K2-52 Listing 8-2: the inverse-Jacobian signs in the code do not match the inverse derived from Eq. 8.17.
- K2 Adam: the timestep is said to start at 0, which divides by zero in the bias correction; it must start at 1.
  Engine `ewma(bias_correct=True)` starts t at 1.

## Zhang et al., Dive into Deep Learning

- D5-24 Newton's method: called "linear" convergence; it is quadratic near the optimum.
- D5-40 completing the square: prints (x - Q^-1 c) while x* = -Q^-1 c; the consistent form is (x + Q^-1 c).
- D5-45/46 RMSProp/Adadelta: the 1/(1-gamma) window is called a "half-life"; at gamma = 0.9 the half-life is about 6.6 steps.
- D5-56 torchscript benchmark: prints a slowdown (4.05 s vs 2.14 s) while the text claims a speedup.
- D6-05 anchor boxes: the prose width/height formula does not match the code (scale is relative to image height).
- D6 text CNN: says max-over-time pooling, the code averages.
- D6 decomposable attention: padding tokens are not masked.
- D6 analogy code: does not exclude the query words.
- D6 BPE merge code: an edge case.
- D7-16 Bellman optimality: argmax written where max belongs (the code uses max).
- D7-18: max placed before the sum in (17.2.12); (17.3.1) has the correct form.
- D7-22 Q-learning: the prose update shows a minus; the book's own code uses plus. Engine `q_learning_update` uses plus.
- D7-33 `rbfkernel`: divides by 2*ls, not 2*ls^2, so `ls` acts as l^2. Engine `gp_posterior` uses l^2.
- D7-66 GAN: attributes the vanishing gradient to the discriminator; it is the generator's.
- D8-13: "rank = number of nonzero eigenvalues" holds only for diagonalizable matrices.
- D8-16: the printed eigenvalue list disagrees with the measured growth ratio 1.974.
- D8-30: the quadratic-approximation code has a coefficient of 2 where the text correctly has 1.
- D8-61: `randint(1, n)` never returns n.
- D8-77: the bias-variance derivation assumes independence, and the demo measures per-sample MSE instead.
- D8-79: "significance = 1 - alpha" is non-standard wording.
- D8-93: the conditional-entropy example's joint distribution sums to 1.1.
- D8-94: the mutual-information example's marginals do not match its joint.
- D8-97: the KL demo applies `.abs()` and runs on raw sorted samples, so its numbers are not KL values.
