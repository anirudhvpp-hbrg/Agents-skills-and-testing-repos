# Book equation catalogue — index

792 entries extracted 2026-10-22 by ten parallel readers that read both books in full (pdftotext, Greek symbols lost; rebuilt equations are tagged in each entry: [R]/[RECON]/[AMBIG]/[MISSING]).

Books: Ronald T. Kneusel, *Math for Deep Learning* (No Starch, 347 pp., K1-K2); Zhang, Lipton, Li, Smola, *Dive into Deep Learning* (file 'Advanced Math.pdf', 1,149 pp., D1-D8; Appendix B and references not extracted).

| File | Covers | Entries |
|---|---|---|
| K1.md | Kneusel ch1-5 (probability, statistics, linear algebra) | 82 |
| K2.md | Kneusel ch6-11 (linear algebra, calculus, backprop, gradient descent) | 97 |
| D1.md | D2L ch2-3 (preliminaries, linear regression) | 83 |
| D2.md | D2L ch4-6 (classification, distribution shift, MLPs) | 77 |
| D3.md | D2L ch7-9 (CNNs, sequences, language models) | 74 |
| D4.md | D2L ch10-11 (RNNs, attention, transformers) | 67 |
| D5.md | D2L ch12-13 (optimisation, performance) | 71 |
| D6.md | D2L ch14-16 (vision, NLP pretraining/applications) | 61 |
| D7.md | D2L ch17-21 (RL, Gaussian processes, HPO, GANs, recommenders) | 75 |
| D8.md | D2L appendix A (math for DL) | 105 |

MITRA-use lines are the readers' proposals, not tested results.

| Id | Entry | Proposed MITRA use |
|---|---|---|
| K1-01 | Fixed-width integer ranges and silent wraparound | guard against counters (sync-event counts, correction tallies) or quantized 256-d vectors stored as uint8/uint16 wrapping silently. Assert `x.max() < … |
| K1-02 | p-value (informal definition as introduced in Ch.1) | A/B comparison of two recall-ranking formulas on probe scores. See K1-60/61 for the fuller treatment. |
| K1-03 | Random train/test split and accuracy baseline | the held-out set for evaluation probes P01–P22 is empty. Build one with a seeded permutation split and report accuracy against the chance or majority-… |
| K1-04 | Sample space, event, random variable | define each telemetry field's sample space explicitly in the Models registry (outcome ∈ {success, fail, null}; score ∈ [0,1]). |
| K1-05 | Probability bounds (axiom) | a validation test for every confidence field in the Models registry: assert it lies in [0,1] and label it either a probability or an uncalibrated scor… |
| K1-06 | Normalization over the sample space | router output over {grok-4.7, gpt-6.1-sol, opus, acharya, jobs, vajra, thresher} must sum to 1 before it is read as P(route). |
| K1-07 | Complement rule | because router outcome is usually null, P(fail) must not be inferred as 1 - P(success) from the labelled rows alone. |
| K1-08 | Probability by enumeration (classical/counting definition) | an exact-reference oracle for unit-testing probability code (validation test field in the Models registry). |
| K1-09 | Sum rule for mutually exclusive events | P(task routed to any Claude-family model) = the sum of the per-model route probabilities, since routes are exclusive. |
| K1-10 | Product rule for independent events | the expected rate of two independent failure sources coinciding (Dropbox sync storm AND console-window storm). A much higher observed co-occurrence su… |
| K1-11 | General sum rule (inclusion–exclusion, two events) | the incident rate "storm A or storm B" must subtract hours where both fired. Use the same idea when merging two recall candidate lists: /A ∪ B/ = /A/ … |
| K1-12 | Combinations ("m choose k") | naive all-pairs dedup of ~69,600 memory rows needs C(69600,2) = 2,422,045,200 comparisons. That justifies blocking/LSH before pairwise checks. |
| K1-13 | Birthday-paradox collision probability | choose ID/hash width for ~69,600 memory rows. With a 32-bit hash, C(69600,2)/2^32 ≈ 0.564, so P(collision) ≈ 1 - e^{-0.564} ≈ 43%. Use ≥ 64-bit conten… |
| K1-14 | Conditional probability (definition) | skill quality tracking. P(user correction / skill X used) is the per-skill error rate. Do not confuse it with P(skill X / correction), which is the sh… |
| K1-15 | Product rule for dependent events | P(route to opus AND succeed) = P(succeed/opus) · P(route=opus). |
| K1-16 | Law of total probability | system-wide task success = sum over routes of P(success/route)·P(route). Use it to forecast what a routing-policy change does to overall success. |
| K1-17 | Joint probability table and marginalization | a route × outcome × task-type contingency tensor from router telemetry. Marginalize to get per-model success rates, conditioning by division (K1-14). |
| K1-18 | Chain rule for probability | P(multi-step plan succeeds) = prod_k P(step k ok / earlier steps ok). Gives a planner-level risk estimate for agent chains (acharya -> vajra -> thresh… |
| K1-19 | Base-rate reasoning by natural frequencies (mammogram) | drift/incident alarms. If console-window storms are rare, a detector with a 7% false-alarm rate will mostly fire falsely. Report alarm precision, not … |
| K1-20 | Monty Hall (switching probability) | none direct. (General lesson: an action chosen by an informed process carries information, e.g. which candidates a filter removed.) |
| K1-21 | Histogram as an empirical probability distribution | empirical distribution of router scores or BM25 scores. Use it for score normalization and to detect drift as a histogram shape change. |
| K1-22 | Binomial distribution | with 22 probes and a believed pass rate p, P(observing ≤ k passes) shows whether a regression is real or noise. |
| K1-23 | Bernoulli distribution | model each router telemetry outcome (success/failure) as Bernoulli(p_route). Simulate exploration traffic. |
| K1-24 | Poisson distribution | baseline for console-window spawns or Dropbox sync events per hour. Flag a storm when P(K ≥ k_obs / λ_baseline) < 1e-4. |
| K1-25 | Sampling an arbitrary discrete distribution (Fast Loaded Dice Roller) | stochastic exploration in routing: occasionally route to non-argmax models in proportion to their estimated value, so the null-outcome telemetry gains… |
| K1-26 | Continuous distributions: probability as area; uniform [0,1] | interpret calibrated-confidence bins as interval probabilities (P(score ∈ [0.8,0.9])). |
| K1-27 | Normal (Gaussian) pdf and the 68% rule | a z-score drift detector under a normality assumption, valid only after checking the shape (box plot or histogram). |
| K1-28 | Gamma distribution pdf and gamma function | a model for positive skewed durations (task latency, time between incidents) instead of a normal. |
| K1-29 | Beta distribution pdf, beta function, mean | a natural density for rates in [0,1], such as per-skill success rates, probe pass rates and recall precision. (Using it as a Bayesian prior/posterior … |
| K1-30 | Central Limit Theorem | report mean probe or recall scores with Gaussian error bars only when each mean averages ≥ 30 runs. |
| K1-31 | Law of Large Numbers | reject per-model success-rate claims based on a handful of labelled telemetry rows. Track estimates against n. |
| K1-32 | Expected value of a discrete distribution (weighted mean of outcomes) | expected cost or latency of a routing policy = sum over routes of P(route)·cost(route). |
| K1-33 | Bayes' theorem | P(skill is degraded / correction observed) from P(correction / degraded), the base rate of degradation and the overall correction rate. |
| K1-34 | Bayes with the evidence expanded by total probability | alarm precision for drift/incident detectors given detector TPR/FPR and incident base rate; a decision formula for the Models registry. |
| K1-35 | Sequential Bayesian updating (posterior becomes the new prior) | incrementally update P(skill degraded) after each user correction. Use independent signals only (do not double-count duplicate corrections of the same… |
| K1-36 | Naive Bayes classifier: posterior per class | a lightweight router baseline. Classes = {grok-4.7, gpt-6.1-sol, opus, acharya, jobs, vajra, thresher}, features = task tokens, priors = historical ro… |
| K1-37 | Naive (conditional-independence) factorization | an incident classifier over log-line tokens (spam-filter style) to label console-storm vs sync-storm vs benign. |
| K1-38 | Naive Bayes for continuous features: binning or per-class Gaussian | use continuous router features (prompt length, BM25 max score) in a NB router. |
| K1-39 | Statistic (definition) | every telemetry dashboard number should declare its sample (window, filter, n). |
| K1-40 | Levels of measurement: nominal, ordinal, interval, ratio | the Models registry must declare each variable's level. Ordinal user ratings must not be averaged into ratio claims. A "confidence" tag like high/med/… |
| K1-41 | One-hot encoding of nominal data | encode agent/model/skill IDs as features for any learned router or quality model. |
| K1-42 | Arithmetic mean | mean probe score, mean latency (report the median too, K1-47). |
| K1-43 | Weighted mean | the current recall rank 0.6·lex + 0.4·overlap is a weighted mean. It is only meaningful if lex (BM25, unbounded) and overlap are put on a common scale… |
| K1-44 | Geometric mean | combine several [0,1] quality signals so a near-zero on any one drags the total down (veto behaviour), e.g. relevance × freshness × source trust. |
| K1-45 | Harmonic mean | average throughput rates (tokens/sec across equal-work tasks); the basis of F1. |
| K1-46 | Precision, recall, F1 (and why F1 misleads) | evaluate dedup/consolidation (is pair a duplicate?) and recall (is item relevant?). Report the full confusion matrix plus a TN-aware metric, not just … |
| K1-47 | Median | report median latency, median recall candidate length and median incident duration. Telemetry is usually long-tailed. |
| K1-48 | Range and mode | quick sanity bounds on telemetry fields; the mode of the route chosen. |
| K1-49 | Mean (absolute) deviation | none direct (prefer MAD, K1-52, for robust drift). |
| K1-50 | Biased and unbiased sample variance; standard deviation (Bessel's correction) | always use ddof=1 for probe/evaluation stats with small n (22 probes). |
| K1-51 | Standard error of the mean | report "mean accuracy ± SE" across repeated evaluation runs of a routing policy (the book's own suggestion for multiple model trainings). |
| K1-52 | Median Absolute Deviation (MAD) | robust drift/incident detection. Flag an hour when /count - median/ / MAD exceeds a threshold, so past storms don't inflate the baseline the way they … |
| K1-53 | Quantiles, percentiles, quartiles | set a recall cut-off at the 95th percentile of the score distribution; latency SLOs at p95/p99. |
| K1-54 | Interquartile range, box plot and the 1.5·IQR outlier rule | a first-pass storm detector on per-hour event counts; a review queue, not auto-deletion. |
| K1-55 | Missing-data detection and imputation (mean/median, per class) | router telemetry `outcome` is usually null. Do **not** impute it (it is the label), and treat missingness as possibly non-random (e.g. only failures g… |
| K1-56 | Pearson correlation coefficient | check whether router `score` is linearly related to outcome on labelled rows, i.e. whether the score carries signal at all (a calibration precondition… |
| K1-57 | Ranking (rank transform) | rank-normalize BM25 and vector scores before fusing (fixes the scale mismatch in 0.6·lex + 0.4·overlap). |
| K1-58 | Spearman rank correlation | agreement between the lexical and vector rankings of the 2,000 candidates. Also probe rank stability across ranking-formula versions. |
| K1-59 | Null and alternative hypotheses; two-sided tests; i.i.d. | the Models registry "validation test" should state H0/Ha explicitly for any claimed improvement (e.g. new recall weighting beats 0.6/0.4). |
| K1-60 | Interpreting p-values and choosing alpha | require p ≤ 0.001, or replication, before the evolution system adopts a behaviour change; with only 22 probes most changes will not reach it. |
| K1-61 | Welch's t-statistic (unequal variances) | compare per-query recall quality of two ranking formulas on a held-out query set. |
| K1-62 | Welch–Satterthwaite degrees of freedom | part of the A/B evaluation formula block in the registry. |
| K1-63 | Confidence interval for a difference of means (Welch) | report recall/probe deltas with CIs in evolution proposals instead of point estimates. |
| K1-64 | Cohen's d effect size | telemetry is large (e.g. 69,600 rows), so p-values will be tiny. Gate adoption on d or the absolute delta, not on p. |
| K1-65 | Mann-Whitney U test (Wilcoxon rank-sum) | compare skewed distributions (latency, number of user corrections per session) between two agent versions without a normality assumption. |
| K1-66 | Sample size vs detectability | size the held-out evaluation set. 22 probes can only detect large changes, so expand P01–P22 into many samples per probe. |
| K1-67 | Scalars, vectors, matrices, tensors (order) | the memory store as an N×256 float32 matrix (2,000 recall candidates = a 2000×256 slice); batched queries as a Q×256 matrix. |
| K1-68 | Feature space | the 256-d memory embedding space. Recall quality degrades for queries outside the region covered by the stored memories. |
| K1-69 | Element-wise operations and the Hadamard product | apply per-dimension weights or masks to embeddings; element-wise score blending across a candidate array. |
| K1-70 | Broadcasting | normalize all 2,000 candidate vectors in one call: `V / np.linalg.norm(V,axis=1,keepdims=True)`. |
| K1-71 | Vector magnitude (Euclidean / L2 norm) | detect degenerate (near-zero-norm) embeddings in memory consolidation. |
| K1-72 | Unit vector | pre-normalize stored embeddings so that dot product = cosine similarity. |
| K1-73 | Vector transpose and NumPy 1D vs row/column vectors | none direct (code-hygiene rule: assert shapes in scoring code). |
| K1-74 | Inner (dot) product | vector-recall score for each candidate = q·v. For 2,000 candidates, `V @ q`. |
| K1-75 | Angle between vectors; orthogonality (cosine similarity) | cosine similarity for semantic dedup of the ~69,600 short rows (threshold on cos θ). It is the same as the dot product of unit vectors. |
| K1-76 | Vector projection | remove a dominant "boilerplate/topic" direction from embeddings (a - proj_b a) before dedup, so near-duplicates aren't merged only for sharing a commo… |
| K1-77 | Outer product | a feature-interaction matrix between task-embedding and agent-embedding for a learned router (all pairwise interactions). |
| K1-78 | Cross product (3D only) | none direct. |
| K1-79 | Matrix multiplication: definition, shape rule, properties | score all 2,000 candidates for a batch of Q queries in one call, S = Q_emb (Q×256) @ V^T (256×2000). |
| K1-80 | Inner and outer products as matrix products | none direct (implementation correctness for scoring code). |
| K1-81 | Block matrices | none direct (possibly assembling a block adjacency matrix for KG entity-type subgraphs). |
| K1-82 | Kronecker (matrix direct) product | none direct. |
| K2-01 | Matrix as a linear map / 2D and 3D rotation matrices | none direct (geometry); the linear-map view underlies any linear projection of 256-d memory vectors. |
| K2-02 | Affine transformation and the augmented-matrix ("bias") trick | a linear scorer score = w·features + b (e.g., router or recall ranking) can be stored as one augmented weight vector with a constant-1 feature, simpli… |
| K2-03 | Transpose | none direct |
| K2-04 | Trace and its properties | trace of a covariance matrix = total variance of the 256-d memory embeddings — a one-number drift monitor for embedding distribution (compare week ove… |
| K2-05 | Matrix powers | A^k of a knowledge-graph adjacency matrix counts k-step paths between entities (multi-hop relation discovery). [This application is MITRA's, not the b… |
| K2-06 | Identity matrix and special matrices (zeros, ones, triangular, diagonal) | none direct (dtype note relevant to storing 69,600 × 256 vectors: float32 halves memory vs float64). |
| K2-07 | Determinant properties | none direct |
| K2-08 | Minor, cofactor and recursive cofactor expansion of the determinant | none direct |
| K2-09 | Determinant via LU (PLU) factorisation | none direct |
| K2-10 | Matrix inverse and its properties | inverse covariance for Mahalanobis drift scoring (K2-17) — must regularise because embedding covariance is often singular. |
| K2-11 | Symmetric, orthogonal, unitary and Hermitian matrices | none direct |
| K2-12 | Definiteness of a symmetric matrix | check that a learned similarity/covariance matrix used for scoring is PSD before treating x^T B x as a distance. |
| K2-13 | Eigenvalue/eigenvector definition and characteristic equation | dominant eigenvector of the entity-relation graph's adjacency matrix = centrality ranking of knowledge-graph entities [MITRA application, not from boo… |
| K2-14 | Lp norm (vector norm) | L2-normalise the 256-d memory vectors before cosine/dot ranking so vector score is length-independent. |
| K2-15 | Lp distance (Euclidean, Manhattan, Chebyshev) | near-duplicate detection for consolidation of ~69,600 rows: pairs with small L2 distance between normalised vectors are merge candidates (then apply t… |
| K2-16 | Covariance matrix (unbiased) | covariance of router telemetry features (score, latency, cost) or embedding dims, as input to Mahalanobis drift/incident detection. |
| K2-17 | Mahalanobis distance and nearest-centroid classifier | drift/incident detection — Mahalanobis distance of a new query embedding (or a day's router telemetry vector) from the historical mean; large D_M flag… |
| K2-18 | Kullback–Leibler divergence | drift detection — KL between this week's distribution of routed models/agents (or skill usage) and a baseline window; also compare distribution of pro… |
| K2-19 | Principal component analysis (eigen-decomposition algorithm) | reduce 256-d memory vectors to a few components for cheap first-stage candidate filtering or for visual drift dashboards; explained-variance curve tel… |
| K2-20 | Singular value decomposition | low-rank factorisation of a term–memory or entity–relation matrix (latent structure for dedup clustering). |
| K2-21 | PCA via truncated SVD | same as K2-19, numerically preferred route. |
| K2-22 | Moore–Penrose pseudoinverse via SVD | closed-form least-squares fit of a linear calibration map (e.g., router score → observed success) once outcome labels exist: w = A^+ y. |
| K2-23 | Slope of a line (slope-intercept form) | week-over-week slope of a telemetry series (e.g., user-correction rate per skill) as a simple trend/drift indicator. |
| K2-24 | Difference quotient and limit definition of the derivative | numerical derivative (finite difference) of any registered scoring formula to report its sensitivity to each input — required "sensitivity" section of… |
| K2-25 | Constant, power and sum (linearity) rules | none direct |
| K2-26 | Product rule | none direct |
| K2-27 | Quotient rule | derivative of a normalised score (e.g., lex/(lex+c)) with respect to its input when analysing ranking sensitivity. |
| K2-28 | Chain rule (single variable) | backbone of gradient-based fitting of any MITRA scoring pipeline (e.g., logistic calibration of confidence = sigmoid(w·features)). |
| K2-29 | Derivatives of trigonometric functions | none direct |
| K2-30 | Derivatives of exponentials | derivative of exponential time-decay recency weights w = exp(-lambda·age) in memory recall (dw/d lambda = -age·w) when tuning lambda. |
| K2-31 | Derivatives of logarithms | gradient of log-loss when fitting a calibration model for MITRA confidence scores (needs outcome labels that are currently mostly null). |
| K2-32 | Table 7-1: rules of differentiation (summary) | reference for hand-coding gradients in numpy-only fitters (no autograd in MITRA's pure-Python stack). |
| K2-33 | Extrema, stationary points and the derivative tests | choose a threshold (e.g., recall cut-off score) by finding the stationary point of a smooth objective fitted to evaluation data; check it is a max wit… |
| K2-34 | Partial derivatives | sensitivity of a multi-term ranking score (0.6·lex + 0.4·overlap) to each component: ∂score/∂lex = 0.6, ∂score/∂overlap = 0.4 — shows weight, not cali… |
| K2-35 | Mixed (second-order) partial derivatives | interaction term detection — a nonzero mixed partial of an outcome model in (model, task-type) features means routing effects interact. |
| K2-36 | Multivariable chain rule | credit assignment through a multi-stage pipeline (retrieval score → context selection → answer quality) when each stage is differentiable. |
| K2-37 | Gradient of a scalar field | gradient of a retrieval objective (e.g., recall@budget surrogate) with respect to ranking weights → direction to adjust weights. |
| K2-38 | Directional derivative and direction of steepest ascent | estimate how a ranking score changes if two weights are moved together (e.g., trade lex weight for overlap weight along u = [1,-1]/sqrt2). |
| K2-39 | Matrix-calculus derivative types and numerator layout | none direct (shape discipline for any hand-coded gradient) |
| K2-40 | Tangent vector: derivative of a vector function by a scalar | none direct |
| K2-41 | Derivative of a scalar function by a vector (gradient as row) | as K2-37 |
| K2-42 | Jacobian: derivative of a vector function by a vector | sensitivity matrix of a multi-output scorer (e.g., per-model routing scores vs task features) — reveals which features move which model's score. |
| K2-43 | Tangent matrix: derivative of a matrix function by a scalar | none direct |
| K2-44 | Gradient matrix: derivative of a scalar function by a matrix | gradient w.r.t. a weight matrix of a linear router (scores = W x) when fitting it to outcomes. |
| K2-45 | Scalar-by-vector identities (constant, sum, product, chain) | none direct |
| K2-46 | Derivatives of dot products w.r.t. a vector | gradient of a linear score w·x with respect to features is w — i.e., in 0.6·lex + 0.4·overlap each weight is the score's sensitivity. |
| K2-47 | Vector-by-scalar identities | none direct |
| K2-48 | Vector-by-vector identities and Jacobian chain rule | none direct |
| K2-49 | Scalar-by-matrix identities and chain rule | none direct |
| K2-50 | Autonomous ODE critical points classified by Jacobian eigenvalues | stability analysis of a feedback loop (e.g., skill-quality score updated from corrections that also change routing frequency): eigenvalues of the loop… |
| K2-51 | Newton's method (1D root finding) | solve for the threshold at which a fitted calibration curve hits a target precision (root of p(t) - target). |
| K2-52 | Newton's method in n dimensions (Jacobian inverse) | solving small nonlinear systems, e.g., two simultaneous calibration constraints (target precision and target recall) for two thresholds. |
| K2-53 | Hessian matrix | curvature of a fitted retrieval objective wrt ranking weights: flat directions (small eigenvalues) mean the weight is poorly identified by current dat… |
| K2-54 | Second-derivative test in n dimensions (Hessian eigenvalues) | confirm a tuned weight setting is a true optimum, not a saddle, before registering it as "validated". |
| K2-55 | Taylor series expansion (scalar), linear and quadratic approximations | quadratic approximation of an evaluation metric near the current weights to predict the effect of a small weight change before running the full probe … |
| K2-56 | Multivariate second-order Taylor expansion | same as K2-55 for multi-weight ranking formulas. |
| K2-57 | First-order (gradient-descent) update | see K2-80. |
| K2-58 | Newton's method for minimisation (second-order optimisation) | practical for MITRA's tiny models (2–10 weights, e.g., recall weights or a logistic calibrator) where the Hessian is cheap — fitting a calibration cur… |
| K2-59 | Jacobians of element-wise vector operations | none direct |
| K2-60 | Derivative of a single ReLU neuron w.r.t. weights and bias | none direct |
| K2-61 | Data representation: feature matrices and 4D minibatch tensors | router telemetry as an n×d feature matrix with an outcome label vector — the mostly-null outcome field means y is missing for most rows, so supervised… |
| K2-62 | Fully connected layer forward pass | a small MLP or logistic layer (sigmoid(w·x + b)) is the minimal learned router/confidence model; inference is a few lines of numpy. |
| K2-63 | Sigmoid (logistic) function | map router raw scores to [0,1] confidence — label "uncalibrated" until a reliability check against outcomes exists (Platt-style fit of a, b in sigmoid… |
| K2-64 | Continuous convolution | none direct |
| K2-65 | Discrete 1D convolution (deep-learning sense = cross-correlation), padding modes | smoothing/differencing time series of telemetry (e.g., kernel [-1,0,1] on daily correction counts highlights abrupt change → incident detection). |
| K2-66 | Discrete 2D convolution and stride | none direct |
| K2-67 | Convolutional layer (filters, channels, parameter count) | none direct |
| K2-68 | Pooling layers (max and average) | max-pooling over chunk-level similarities to score a whole document in memory recall (document score = max chunk score) — analogous operation, not fro… |
| K2-69 | Flatten + dense layers and CNN data-flow shapes; softmax output | the "learned representation + simple top classifier" pattern = embed task text (existing 256-d vectors) then a small classifier for routing. |
| K2-70 | Backpropagation definition and loss as a function of parameters | same separation for MITRA learning: "credit assignment" (which skill/agent/feature caused the user correction) vs "update" (change routing weights) — … |
| K2-71 | Tiny 2-2-1 network forward pass and squared-error loss | none direct |
| K2-72 | Derivative of the sigmoid | gradient for fitting a logistic confidence calibrator. |
| K2-73 | Hand-derived backprop partials for the 2-2-1 network | template for hand-deriving gradients of small MITRA scoring models; validate against finite differences. |
| K2-74 | Full-batch gradient-descent update (averaged gradients) | training loop shape for any MITRA fitted model; the before/after confusion table is the minimal admissible evaluation record. |
| K2-75 | Confusion matrix and accuracy (binary) | score probes P01–P22 and router decisions against user corrections as TP/FP/FN/TN once outcomes are labelled; requires the empty held-out set to be fi… |
| K2-76 | Layer-wise backpropagation of the error term (chain rule) | pipeline credit assignment pattern: propagate a final outcome/correction signal back through stages (answer → context → retrieval → routing) to attrib… |
| K2-77 | Backprop through an activation layer | none direct |
| K2-78 | Backprop through a fully connected layer | none direct |
| K2-79 | Gradients of weights and biases of a fully connected layer | gradient for a linear router W (models × features) from per-task outcome errors. |
| K2-80 | Minibatch gradient-descent update for layers | online update of a router/confidence model from small batches of newly labelled outcomes. |
| K2-81 | Layer-object backprop toolkit (ActivationLayer / FullyConnectedLayer / Network) | blueprint for a dependency-free numpy trainer for small MITRA models (router, calibrator) — forward/backward/step objects make each component testable… |
| K2-82 | MNIST benchmark result and multiclass confusion matrix | multi-class confusion matrix of router decisions (rows = best-in-hindsight agent: acharya/jobs/vajra/thresher; columns = routed agent) — off-diagonal … |
| K2-83 | Computational graphs and automatic differentiation | represent MITRA's scoring/decision formulas as small expression graphs in the Models registry so each node declares its inputs, units and local deriva… |
| K2-84 | Vanilla gradient descent update | tune continuous weights of MITRA formulas (e.g., lex/overlap weights, recency decay) against a differentiable surrogate of a held-out metric — require… |
| K2-85 | 1D gradient descent example and learning-rate effects | choose update rates for online score adjustments (e.g., skill-quality EMA from corrections) — same stability condition applies. |
| K2-86 | 2D gradient descent, ill-conditioned "canyon" functions | when tuning several MITRA weights at once, standardise feature scales first so the objective isn't a canyon (otherwise one weight converges and anothe… |
| K2-87 | Multiple minima and dependence on initialisation | when fitting any non-convex MITRA model, run multiple random restarts and keep the best on a validation split; report the spread across restarts. |
| K2-88 | Stochastic (minibatch) gradient descent | update MITRA learned components from small batches of new labelled outcomes as they arrive (online learning), instead of re-fitting on all 69,600 rows… |
| K2-89 | Momentum | smooth noisy weight updates from sparse user-correction signals so a single correction doesn't swing routing weights. |
| K2-90 | Momentum experiment: statistical comparison of training runs | the evaluation protocol for any MITRA change (new ranking weights, new router): ≥ 20 repeated runs per arm on held-out probes, report mean ± SE, Mann–… |
| K2-91 | Nesterov momentum | none direct (MITRA's tuning problems are small; plain momentum or Newton suffice) |
| K2-92 | RMSprop | nonstationary setting matches MITRA (user behaviour drifts) — RMS-normalised updates keep step sizes sane when correction volume swings. |
| K2-93 | RMSprop with Nesterov momentum | none direct |
| K2-94 | Adagrad | per-feature learning rates for sparse features (rarely-used skills get larger updates when they do occur). |
| K2-95 | Adadelta (described, no equation) | none direct |
| K2-96 | Adam (adaptive moment estimation) | default optimiser if MITRA ever fits a small neural re-ranker or router over 256-d embeddings. |
| K2-97 | Optimizer comparison (empirical) | record optimiser choice and its compute cost as declared assumptions in any registered learned model. |
| D1-01 | Tensor order, shape and size | check shapes of 256-d memory vector batches (N x 256) before computing similarity. Fail fast when an embedding row is the wrong length. |
| D1-02 | Elementwise lifting of scalar operators | vectorized score transforms over all 2000 recall candidates (normalize, exp, clip) without Python loops. |
| D1-03 | Broadcasting rule | subtract a per-query mean from a (queries x candidates) score matrix. Guard against the (N,) vs (N,1) mistake in the 0.6*lex + 0.4*overlap blend. |
| D1-04 | In-place update (memory saving) | update the in-memory vector index or the 69.6k-row dedup matrix without doubling RAM. Beware aliasing when a cached view is shared. |
| D1-05 | Missing-value handling: deletion vs imputation; one-hot with NaN category | router telemetry has a usually-null `outcome` field. Encode null as its own category ("unknown") rather than imputing it as a success or failure. |
| D1-06 | Scalar / vector / matrix / tensor notation and dimensionality | memory embedding v in R^256; candidate matrix in R^{2000 x 256}. |
| D1-07 | Transpose and symmetric matrix | a pairwise memory-similarity matrix should be symmetric. Asymmetry signals a bug, such as a non-symmetric overlap metric used for dedup. |
| D1-08 | Hadamard (elementwise) product | masking candidate scores, e.g. score ⊙ eligibility_mask over skills/agents. |
| D1-09 | Reduction: sum and mean along axes; keepdims; cumsum | turn per-route raw scores into a row-normalized distribution over models (grok-4.7 / gpt-6.1-sol / opus). Use a cumulative sum of memory char lengths … |
| D1-10 | Dot product, weighted sum, weighted average, cosine | (a) cosine similarity of 256-d memory vectors for recall and dedup; (b) the ranking blend 0.6*lex + 0.4*overlap is the dot product w^T s with w = [0.6… |
| D1-11 | Matrix–vector product | score all 2000 candidate vectors against a query in one op: scores = V q. |
| D1-12 | Matrix–matrix multiplication | an all-pairs similarity block V_i V_j^T for dedup of ~69,600 memory rows. Process it in blocks, because 69.6k^2 floats is about 19 GB at float32. |
| D1-13 | Norm axioms | a Models-registry validation test for any custom distance used in dedup (check the triangle inequality on random triples). |
| D1-14 | ℓ2 (Euclidean) norm | normalizing embeddings; L2 distance threshold for near-duplicate memories. |
| D1-15 | ℓ1 norm (Manhattan) | robust drift magnitude: the ℓ1 distance between today's and the baseline routing-share vectors (it equals 2 x total-variation distance for probability… |
| D1-16 | ℓp norm | none direct beyond D1-14/15. It could be a tunable aggregation of multi-probe error vectors. |
| D1-17 | Frobenius norm | size of the change between two router weight or confusion matrices (drift detection between snapshots). |
| D1-18 | Derivative (limit definition) and numerical check | (a) a gradient-check validation test for any differentiable decision formula in the Models registry; (b) sensitivity of the recall blend score to its … |
| D1-19 | Derivative notation and common derivatives | none direct. These are prerequisites for D1-20 to D1-25. |
| D1-20 | Differentiation rules (constant multiple, sum, product, quotient) | none direct (prerequisite). |
| D1-21 | Partial derivative | per-feature sensitivity of a routing score (e.g. how a unit change in task-length feature moves the opus score). |
| D1-22 | Gradient | the direction to adjust the ranking weights (lex/overlap/vector) to lower a recall loss on labelled probes. |
| D1-23 | Multivariate gradient identities | the gradient of the L2 penalty (D1-79) and of least squares (D1-53). |
| D1-24 | Chain rule (single variable) | back-propagating a loss through a calibration map applied after a raw router score (e.g. p = σ(a*s + b)). |
| D1-25 | Chain rule (multivariate, matrix form) | gradients through multi-stage scoring pipelines (feature extraction -> score -> blend). |
| D1-26 | Forward vs backward evaluation of the dependency graph | provenance/credit assignment in the knowledge graph. When a final answer is wrong, propagate blame backwards along recorded dependency edges (memory -… |
| D1-27 | Autograd worked example and gradient accumulation | a validation-test pattern for the registry: check analytic derivatives against numeric/autodiff on known inputs. Also a reminder that accumulated tele… |
| D1-28 | Backward for non-scalar outputs (Jacobian, vector–Jacobian product) | per-example loss vectors over a batch of telemetry rows. Total gradient = sum of per-row gradients. |
| D1-29 | Detaching computation (stop-gradient) | when tuning the recall ranker, treat the candidate pool (from BM25 top-2000) as a fixed constant rather than differentiating through retrieval. This k… |
| D1-30 | Gradients through control flow | router rules with thresholds (if score > τ use opus) have zero or undefined gradient with respect to τ. Tune thresholds by search or validation rather… |
| D1-31 | Probability vs statistic; estimator; consistency; sampling | estimate per-(model, task-type) success rates from router telemetry. Only rows with a non-null outcome count toward n, and the reported rate must carr… |
| D1-32 | Law of large numbers / 1/sqrt(n) error rate | minimum-sample rules before trusting a router success rate or a skill quality score from user corrections. Standard error ≈ sqrt(p(1-p)/n). Note that … |
| D1-33 | Sample space, events, Kolmogorov axioms | validation test for router outputs. If the router emits "probabilities" over {grok-4.7, gpt-6.1-sol, opus}, they must be non-negative and sum to 1. Cu… |
| D1-34 | Random variable; discrete vs continuous; density | treat latency or score as continuous and report interval probabilities, e.g. P(latency in [2s, 5s]), not point values. |
| D1-35 | Joint probability and its bound | sanity check on co-occurrence counts in the knowledge graph. An edge (entity1, entity2) count cannot exceed either entity's count; if it does, the ded… |
| D1-36 | Marginalization (sum rule) | overall success rate of a route = sum over task types of P(success / type) P(type). This also allows reweighting to a new task mix after drift. |
| D1-37 | Conditional probability | P(success / model = opus, agent = vajra) from telemetry joint counts. |
| D1-38 | Bayes' theorem | incident detection. P(real incident / alert) = P(alert / incident) P(incident) / P(alert). Also skill quality: P(skill bad / user correction). |
| D1-39 | Unnormalized Bayes and normalization over hypotheses | posterior over which model/agent best fits a task (hypotheses = {grok-4.7, gpt-6.1-sol, opus}, evidence = task features). Normalize prior × likelihood… |
| D1-40 | Independence and conditional independence | when combining several drift or incident signals (or several probe failures) by multiplying likelihoods, the signals must be conditionally independent… |
| D1-41 | Worked example: diagnostic test, base rate (single test) | drift/incident alerting. With rare incidents (base rate 0.15%) and a 1% false-positive detector, ~87% of alerts are false. Use this as a validation te… |
| D1-42 | Worked example: two conditionally independent tests | two independent detectors (e.g. a probe failure and a user-correction spike) firing together raise the incident posterior from 13% to 83%. This is a s… |
| D1-43 | Expectation | expected value of a routing choice = sum over outcomes of utility(outcome) × P(outcome / model). Encode the asymmetric cost of failures (rework) versu… |
| D1-44 | Variance and standard deviation | risk of a model choice. Prefer lower variance in success/latency for critical tasks, and track σ of probe scores for drift bands. |
| D1-45 | Covariance matrix and variance of a linear function | (a) the variance of the blended recall score 0.6·lex + 0.4·overlap is w^T Σ w with Σ estimated from candidate features, which shows whether one compon… |
| D1-46 | Aleatoric vs epistemic uncertainty | router confidence. Low-n success estimates carry epistemic uncertainty (collect outcomes), while tasks that are inherently noisy carry aleatoric uncer… |
| D1-47 | Chebyshev's inequality | distribution-free drift/incident threshold. Flag a metric when /x - μ/ >= kσ; k = sqrt(1/α) guarantees a false-alarm rate <= α with no normality assum… |
| D1-48 | Supervised regression vocabulary | router telemetry rows = examples; task features = covariates; outcome = label. The usually-null outcome means most rows are unlabelled. |
| D1-49 | Linear model (affine) — long form and vector form | an interpretable router score model: score_model(task) = w^T features + b. Each weight is an auditable registry variable with a unit (score per unit o… |
| D1-50 | Design matrix prediction | batch-score all 2000 candidates or all telemetry rows in one op. |
| D1-51 | Squared-error loss (per example) | loss for regressing continuous outcomes (latency, cost). For calibrating router scores to outcomes, outliers can dominate, so consider Huber (D1-68). |
| D1-52 | Empirical risk (average training loss) and minimization objective | fit router score weights on labelled telemetry rows (non-null outcomes only). |
| D1-53 | Normal equations / closed-form least squares | fit a linear router-score model or a linear score -> outcome calibration in one shot, without SGD. Registry validation test: recover known w from synt… |
| D1-54 | Gradient descent, SGD and minibatch SGD (algorithm) | online update of router weights as outcome-labelled telemetry trickles in (minibatches of new labelled rows). Also online learning of ranking weights … |
| D1-55 | Minibatch SGD closed-form update for linear regression | same as D1-54. This is the exact update to code in the router weight learner. |
| D1-56 | Hyperparameters, validation set, global minimum | the router's thresholds and the 0.6/0.4 blend weights are hyperparameters. They need a validation set, and MITRA's held-out set for probes P01–P22 is … |
| D1-57 | Vectorization speedup | score 2000 recall candidates and dedup 69.6k rows with vectorized numpy, never per-row Python loops. |
| D1-58 | Normal (Gaussian) density | a Gaussian baseline model for continuous telemetry metrics (latency, score), giving z-scores for drift. Apply a log transform first for positive quant… |
| D1-59 | Linear-Gaussian observation model and likelihood | likelihood-based model comparison for telemetry models. Telemetry rows from the same session are not independent, so the product likelihood overstates… |
| D1-60 | Negative log-likelihood ⇔ MSE (MLE equivalence) | choose the loss to match the outcome type in the Models registry. Binary success needs a Bernoulli NLL, counts a Poisson NLL, continuous latency a squ… |
| D1-61 | Linear regression as a single-layer fully connected network; artificial neuron | none direct. It shows that a linear router score is a 1-layer net, the baseline that any learned router must beat. |
| D1-62 | Exercise-stated distributions and losses (Laplace noise, Poisson) | model counts of user corrections per skill per week as Poisson(λ_skill). A spike well above λ is a quality incident. |
| D1-63 | Module / DataModule / Trainer decomposition | structure the router/ranker learners the same way (scorer, telemetry loader, trainer) so the registry can swap a scoring formula and keep the data and… |
| D1-64 | Synthetic data with known ground truth (recovery test) | the template for a Models-registry validation test. Every decision formula fitted from data must first recover planted parameters on synthetic telemet… |
| D1-65 | Minibatch data loader (shuffled train, ordered val) | train on telemetry in shuffled order, because raw telemetry is time-ordered and session-correlated. Keep the eval order fixed for reproducible probe r… |
| D1-66 | Training-loop algorithm (per epoch) | the update cycle for any learned router or ranker, with a per-epoch validation check as the drift and overfit monitor. |
| D1-67 | MSE (framework form, no 1/2) | the registry must state which convention (with or without 1/2, sum or mean) a stored loss uses, so thresholds can be compared. |
| D1-68 | Huber robust loss | fit router score -> outcome or latency models where a few pathological rows (timeouts, crashes) would dominate the squared loss. |
| D1-69 | IID assumption | drift detection exists precisely because telemetry is not IID over time. Any router success estimate is valid only for the task mix it was measured on… |
| D1-70 | Training (empirical) error | router accuracy measured on the same rows used to set its weights is optimistic. Never report it as the expected quality. |
| D1-71 | Generalization error (population risk) | the quantity MITRA's evaluation probes P01–P22 should estimate. With an empty held-out set, the generalization error is currently unestimated. |
| D1-72 | Generalization gap; underfitting vs overfitting diagnosis | diagnostic for skill/agent quality models fitted on user corrections. A big train/val gap means it has memorized past corrections. |
| D1-73 | Model complexity and falsifiability | the Models-registry rule. A decision formula must state what outcome would falsify it (its validation test). A formula that could fit any telemetry pa… |
| D1-74 | Polynomial regression as linear regression | none direct. It shows that "add more feature terms" to a router score raises training fit while risking overfit. |
| D1-75 | Dataset size vs complexity | with mostly null outcomes, keep router learners linear or few-parameter until the labelled rows reach the thousands. |
| D1-76 | Model selection with train / validation / test split | P01–P22 probes used for tuning are validation probes. MITRA needs a separate sealed held-out probe set (currently empty) before claiming generalizatio… |
| D1-77 | K-fold cross-validation (algorithm) | estimate router or skill-quality model error from the small set of non-null-outcome telemetry rows, given no held-out set. Group folds by session or d… |
| D1-78 | Number of monomials of degree k | warns against pairwise/triple feature crosses in router features. With 50 features, the degree-3 cross count is already C(52,49) = 22,100. |
| D1-79 | L2-regularized objective (weight decay / ridge) | regularize router weights learned from sparse labelled telemetry and the ranking-blend weights, so they shrink toward a neutral prior instead of chasi… |
| D1-80 | L2 (ridge) vs L1 (lasso) penalty behaviour | ℓ1 for choosing which few telemetry features matter for routing (cheaper logging). ℓ2 for robustness when features are noisy. |
| D1-81 | Weight-decay SGD update | online router or skill-quality score updates with built-in forgetting, so stale evidence decays toward zero (exponential shrinkage per update). |
| D1-82 | L2 penalty function and high-dimensional demo | telemetry with many features (200 here) and few labelled outcomes (20 here) is MITRA's regime. Without decay, the fitted router will overfit, so this … |
| D1-83 | Penalty as prior (Bayesian link — posed as an exercise) | interpret λ as the prior strength toward neutral routing weights. A larger λ means more prior trust until outcome evidence accumulates. |
| D2-01 | One-hot label encoding | encode router targets (grok-4.7 / gpt-6.1-sol / opus; acharya / jobs / vajra / thresher) as one-hot outcome vectors for any learned router or calibrat… |
| D2-02 | Affine multi-output (linear) model | a linear scorer over task features (lexical cues, length, tool needs) giving one logit per model or agent, i.e. a learnable replacement for hand-tuned… |
| D2-03 | Softmax function | turns raw router scores or recall scores into a distribution over candidates. This is a prerequisite for any calibration, and for entropy- or margin-b… |
| D2-04 | Argmax invariance under softmax | the router can take its top-1 route straight from raw scores. Softmax is only needed for confidence, entropy or abstention. |
| D2-05 | Probit alternative (noise-corrupted labels) | none direct. |
| D2-06 | Boltzmann / temperature form of softmax | temperature scaling of router or recall softmax. Fit one scalar T on logged outcomes, which is the cheapest way to calibrate the uncalibrated confiden… |
| D2-07 | Vectorized minibatch softmax regression | batch-score the 2000 recall candidates or a batch of router telemetry rows in one matrix op. |
| D2-08 | Likelihood of labels (i.i.d. factorization) | a likelihood score for comparing router models on logged outcomes. Correlated rows (repeated tasks) will overstate the evidence. |
| D2-09 | Negative log-likelihood = sum of cross-entropy losses | a proper scoring rule for evaluating router or confidence predictions (NLL / log-loss) whenever outcomes exist. Use it for evaluation probes rather th… |
| D2-10 | Cross-entropy loss (per example) | per-row loss for logged route decisions. Large losses flag confident-but-wrong routes, which are good incident or correction candidates. |
| D2-11 | Softmax-cross-entropy in logit form (log-sum-exp) | the numerically safe way to compute router NLL from raw scores. |
| D2-12 | Gradient of softmax-CE w.r.t. logits | the update rule for an online learned router. A positive residual (p − y) for a route that failed pushes its score down. It is also usable as a per-ro… |
| D2-13 | Soft-label cross-entropy (expected loss over label distribution) | train or evaluate against soft targets, e.g. aggregated user-correction votes over which agent should have handled a task. |
| D2-14 | Numerically stable softmax / log-softmax (max-subtraction, LogSumExp trick) | mandatory wherever the router or recall turns scores into probabilities. BM25 scores are unbounded and could overflow a naive exp. |
| D2-15 | Log-partition function and its properties | supporting identity for D2-14 and for fitting temperature. |
| D2-16 | RealSoftMax (smooth max) | a smooth aggregate of per-route or per-memory scores (soft best-candidate) when a differentiable objective is needed. |
| D2-17 | Entropy | (a) router uncertainty, where high entropy over routes should trigger an escalate or ask; (b) drift, where a rising entropy of the predicted-route dis… |
| D2-18 | Surprisal | per-event anomaly score for incident detection, e.g. the surprisal of an observed outcome or route under the historical frequency model. Spikes in mea… |
| D2-19 | Cross-entropy between distributions | drift between a reference window P (e.g. last month's route or label histogram) and the current window Q, computed as H(P,Q) − H(P) = KL. Also used to… |
| D2-20 | Fully connected layer cost | cost sizing for any learned projection over 256-d memory vectors (256×q). |
| D2-21 | Classification accuracy | the headline metric for P01–P22 probes and router top-1 correctness. Always pair it with NLL (D2-09) and a confidence interval (D2-24/26). |
| D2-22 | Bayes-optimal decision under a loss matrix (exercise) | route choice with asymmetric costs (opus is expensive; a wrong agent such as vajra on a sensitive task is costly). Pick the route that minimizes expec… |
| D2-23 | Exact validation loss from minibatch averages (exercise) | aggregate probe or telemetry metrics weighted by count, not as a mean of daily means. |
| D2-24 | Empirical (test) error | the error rate of the router or of each skill on a labeled held-out probe set. MITRA's held-out set is currently empty, so this quantity cannot be est… |
| D2-25 | Population error | the target quantity behind every "skill quality" number. Telemetry estimates it only if the logged tasks are representative. |
| D2-26 | CLT rate and Bernoulli-variance bound for test-error precision | size the held-out probe set. To tell two router configs apart by 5 percentage points at about 95%, each needs n ≈ (2·0.5/0.05)² = 400 labeled tasks. P… |
| D2-27 | Hoeffding finite-sample bound for test error | guaranteed error bars for skill or agent success rates and the probe pass rate, with no normality assumption. Gives n_min for any tolerance. |
| D2-28 | Test-set reuse: false discovery and adaptive overfitting | the P01–P22 probes are re-run after every MITRA change, which is adaptive overfitting by construction. Keep a sealed held-out split, rotate it, and ap… |
| D2-29 | Statistical learning theory: uniform convergence | conceptual. A router that memorizes past tasks (lookup table) has 0 training error and no guarantee. |
| D2-30 | VC generalization bound | rough sizing. A linear router over d features needs n ≫ d + 1 labeled outcomes. With most outcome fields null, even a 20-feature linear router is unde… |
| D2-31 | Distribution shift setup and non-identifiability | input-only drift monitors (task-text features) cannot catch a pure concept flip, such as users redefining what a good route is. Some labeled outcome s… |
| D2-32 | Covariate shift | new kinds of tasks arriving (a new domain, language or tool mix) while the best route for a given task stays the same. This is the most common router … |
| D2-33 | Label shift | the mix of task types or ideal routes changes (e.g. more coding tasks, so a larger opus/vajra share) while each type looks the same. Estimate it with … |
| D2-34 | Concept shift | user-correction patterns changing meaning (what "done" means for jobs/thresher), or a model upgrade (grok-4.7 → newer) changing which route is correct… |
| D2-35 | Nonstationary distributions and feedback loops | router telemetry is collected under the router's own choices. Agents never chosen never get outcomes, so learning from telemetry reinforces existing r… |
| D2-36 | Empirical risk vs. risk | the framing for every MITRA quality metric. A score from logged rows is an empirical risk, and it is only valid for the distribution the rows came fro… |
| D2-37 | Covariate-shift importance-weighting identity | re-estimate router or skill quality for this week's task mix using older labeled rows reweighted by p/q. |
| D2-38 | Importance weight and weighted ERM | weighted evaluation of probes or telemetry, which gives an expected success rate on the current workload from historical outcomes. |
| D2-39 | Density ratio via logistic-regression domain classifier | **the drift detector.** Train logistic regression to separate "reference window" from "current window" telemetry rows, or memory embeddings (256-d) by… |
| D2-40 | Covariate shift correction algorithm | a scheduled job that, after each window, recomputes router or skill quality estimates under the current workload. If the discriminator AUC passes a th… |
| D2-41 | Label-shift importance-weighting identity | reweight historical per-category outcomes when the task-category mix shifts. |
| D2-42 | Confusion-matrix (BBSE-style) estimate of target label distribution | estimate the true mix of task types or correct agents this week from the router's predicted-route histogram, without labeling. A changed μ(y) is a lab… |
| D2-43 | Concept-shift adaptation (warm-start fine-tuning) | update router weights or skill-quality priors incrementally from each new batch of user corrections. Use exponential decay of old evidence rather than… |
| D2-44 | Online learning cycle | the exact shape of the router loop. Every routed task should eventually record y_t (success, correction, retry) so the cycle can close. |
| D2-45 | Taxonomy: batch, online, bandits, control, RL | routing among a finite set {grok-4.7, gpt-6.1-sol, opus, acharya, jobs, vajra, thresher} is a contextual bandit. This motivates exploration plus prope… |
| D2-46 | Fairness / cost-sensitive decision note | see D2-22. Weight mis-routes to high-stakes agents more heavily in the evaluation score. |
| D2-47 | Limits of linearity (monotonicity) | a linear 0.6·lex + 0.4·overlap recall ranker assumes monotone, additive effects. Interaction effects (e.g. lexical match only matters when the vector … |
| D2-48 | One-hidden-layer MLP without activation collapses to linear | stacking linear score combinations (e.g. weighted sums of weighted sums in the recall ranker) adds no power. Interactions need a nonlinearity. |
| D2-49 | MLP with nonlinearity; deep stacking | a small learned reranker over recall features (BM25, cosine, recency, source) or a router once enough labeled outcomes exist. With only a few hundred … |
| D2-50 | Universal approximation (qualitative) | none direct (it justifies preferring a small deep reranker over a wide one only if data allows). |
| D2-51 | ReLU and its derivative | as the hidden activation in any small MLP reranker. The hinge max(0, s − τ) also works as a thresholded relevance score in recall. |
| D2-52 | Parametrized ReLU (pReLU) | none direct. |
| D2-53 | Sigmoid and its derivative | map an uncalibrated confidence score s to a probability by Platt-style fitting, p = sigmoid(a·s + b) on logged outcomes. Also the logistic domain clas… |
| D2-54 | Tanh and its derivative; tanh–sigmoid relation | squash signed scores (e.g. a correction delta) into [−1, 1] for bounded aggregation. |
| D2-55 | GELU and Swish | none direct. |
| D2-56 | Forward propagation (1-hidden-layer, with L2 regularization) | the reference computation for a tiny numpy reranker or router (no framework). |
| D2-57 | Chain rule ("prod" operator) | none direct (supporting identity). |
| D2-58 | Backpropagation equations (1-hidden-layer) | implementing and gradient-checking a numpy reranker (combine with D2-12 for the softmax output). |
| D2-59 | Training memory note | none direct. |
| D2-60 | Gradient as a product of layer Jacobians (vanishing/exploding) | the analogous risk in MITRA is multiplicative score chains, e.g. multiplying many confidences or decay factors across a reasoning chain. Combine in lo… |
| D2-61 | Sigmoid-induced vanishing gradient | none direct. |
| D2-62 | Symmetry breaking | when initializing per-route or per-agent priors identically (e.g. all skills start at 0.5 quality), purely shared updates can never differentiate them… |
| D2-63 | Variance propagation through a linear layer | the variance of a sum-of-many-features score grows linearly with the number of features. When combining many signals into a route or recall score, sca… |
| D2-64 | Xavier (Glorot) initialization | initialization for any numpy MLP reranker or router. |
| D2-65 | Custom mixture initialization (example distribution) | none direct. |
| D2-66 | Generalization gap; double descent; no-free-lunch | report every learned MITRA component (router, dedup threshold, reranker) as a train-vs-held-out pair, and treat a growing gap as an incident. This nee… |
| D2-67 | k-nearest neighbours as nonparametric baseline; 1-NN consistency | (a) a kNN router: route a new task like its nearest past tasks with known good outcomes, using the existing 256-d vectors. It is a strong baseline bef… |
| D2-68 | Early stopping with patience | user corrections are noisy labels, so any learned skill-quality or router model must use early stopping on a held-out split. The patience rule also wo… |
| D2-69 | Weight decay (L2/ridge, L1/lasso) in deep nets | regularize any linear router or calibration fit on small outcome sets (strong λ when n is in the hundreds). |
| D2-70 | Input-noise ⇔ Tikhonov regularization (Bishop) | robustness probe. Perturb task text or embeddings slightly, and treat a router or recall output that changes a lot as brittle. This could be an evalua… |
| D2-71 | Inverted dropout | none direct for training. See D2-72 for uncertainty. |
| D2-72 | Test-time dropout as an uncertainty heuristic | a confidence score by disagreement. Re-route or re-rank under perturbation (dropout over features or over the candidate subset in recall) and use agre… |
| D2-73 | Standardization (z-score) and mean imputation | normalize lex (BM25) and overlap scores before the 0.6/0.4 blend. BM25 is unbounded and per-query scaled, so blending raw values makes the 0.6 weight … |
| D2-74 | Log-RMSE (relative error metric) | evaluate predicted latency, cost or token counts per route (relative error matters). Also for the Models registry, as a units-aware validation metric … |
| D2-75 | k-fold cross-validation and ensemble averaging | the right protocol for MITRA's small labeled sets. Tune router weights (e.g. the 0.6/0.4 blend), dedup thresholds and calibration temperature by k-fol… |
| D2-76 | Module abstraction and parameter tying | the shared-parameter gradient-sum rule applies to one shared scorer used across agents or skills. Evidence from every agent accumulates into one estim… |
| D2-77 | Lazy initialization; device placement | none direct (it maps loosely to "batch telemetry writes, don't log per-row synchronously"). |
| D3-01 | Fully connected layer on 2-D inputs (fourth-order weight tensor) | none direct. It is the "no structural prior" baseline to cite when arguing for parameter sharing, e.g. one scoring function shared across all memory c… |
| D3-02 | Translation invariance → convolution | one detector applied at every position of a session sequence, e.g. a fixed "retry loop" pattern scored at any offset in a tool-call history. |
| D3-03 | Locality → convolutional layer | local-window features over session or telemetry sequences, e.g. errors within ±Δ turns of a tool call. |
| D3-04 | Mathematical convolution (continuous, discrete, 2-D) | smoothing kernels over time series in drift detection, e.g. a moving average of router score. |
| D3-05 | Multi-channel convolutional layer | multi-signal windows, e.g. a session timeline with channels {tool id, latency, error flag, user-correction flag} combined into detector maps. |
| D3-06 | 2-D cross-correlation (corr2d) | pattern matching over 2-D matrices, e.g. a (session × hour) activity heatmap. |
| D3-07 | Finite-difference edge kernel | change-point detection on telemetry, e.g. a step in success rate or score between adjacent days. Same idea as diff-based incident flags. |
| D3-08 | Output shape: no padding, padding, stride | window counts for sliding-window telemetry aggregation, i.e. how many windows of length k with stride s fit in n events. |
| D3-09 | Learning a kernel by gradient descent on squared error | fit a linear transform from logged inputs to outputs, e.g. recover router scoring weights from logged (features, score) rows when the scoring code has… |
| D3-10 | Strict convolution = cross-correlation with a flipped kernel | none direct. |
| D3-11 | Receptive field | the analogue of how far back in a session history a derived feature or summary can "see". Useful when choosing context-window and summary depth. |
| D3-12 | Multi-input-channel cross-correlation | combine per-signal detectors into one alarm score. |
| D3-13 | Multi-output channels; 1×1 convolution = per-pixel fully connected layer | a per-row linear projection applied uniformly, e.g. one projection of the 256-d memory vectors applied to every candidate. |
| D3-14 | Max-pooling and average-pooling | window aggregation of telemetry, e.g. max latency or mean score per 1-hour window before drift tests. |
| D3-15 | Pooling via ReLU (exercise identity) | none direct. |
| D3-16 | LeNet-5 architecture | none direct. Reference for the stem → body → head layout. |
| D3-17 | Classical pipeline vs. representation learning (principle) | decision record. Hand-tuned router features vs. learned routing; learned routing is only justified once labelled outcomes exist (the outcome field is … |
| D3-18 | ReLU vs. sigmoid gradient (AlexNet) | avoid saturating squashes (e.g. a sigmoid on raw scores) in confidence pipelines; saturated confidences give no ranking signal. |
| D3-19 | AlexNet architecture and cost | none direct. |
| D3-20 | Resolution limit for conv+pool stacks | hierarchical summarisation depth. Halving a session history at each level allows only log2(T) levels. |
| D3-21 | VGG block and family | parameterising a family of pipelines (e.g. retrieval stages) with one config tuple, so variants can be compared systematically. |
| D3-22 | NiN block and global average pooling | mean-pooling per-item scores into a single session- or query-level score without extra parameters. |
| D3-23 | Inception block (multi-branch) | parallel multi-route retrieval (BM25, vector, overlap) concatenated before ranking. Same pattern as the hybrid recall stage. |
| D3-24 | Data standardization (motivation for normalization) | normalise BM25 lex scores and vector-overlap scores before the 0.6·lex + 0.4·overlap blend. Without it, whichever signal has the larger raw scale domi… |
| D3-25 | Batch normalization (training mode) | per-batch standardisation of router scores within one routing decision across candidate models/agents (grok-4.7, gpt-6.1-sol, opus; acharya, jobs, vaj… |
| D3-26 | BN minibatch statistics | rolling-window mean and variance for z-scored drift alarms; include the ε floor so near-constant metrics don't produce infinite z. |
| D3-27 | BN placement in FC and conv layers | normalise per "channel" (per signal type) pooled over sessions and time, not per individual row. |
| D3-28 | Layer normalization | normalise each 256-d memory embedding or each query's candidate-score vector on its own. Stable for single-item scoring, with no dependence on batch c… |
| D3-29 | BN at prediction time: moving averages | exponential moving baseline (mean and variance) of router score, latency or error rate. Drift = current batch statistics far from the EMA. Freeze the … |
| D3-30 | Internal covariate shift critique (epistemic note) | Models-registry hygiene. Any model or rule entry must state a validation test; label untested mechanisms as hypotheses. |
| D3-31 | Nested function classes | when extending the router or ranker (new features or models), make the new version contain the old one (e.g. new weight initialised at 0) so it is no … |
| D3-32 | Residual block | update rules as "baseline + learned correction", e.g. new_score = old_score + δ(features) with δ initialised at 0. Safe incremental evolution of a rou… |
| D3-33 | ResNet-18 composition | none direct. |
| D3-34 | Grouped convolution / ResNeXt cost | block-diagonal or sharded similarity computation, e.g. split the 256-d vectors into g sub-spaces for cheaper scoring (cost / g). |
| D3-35 | DenseNet: Taylor analogy and concatenation | context-packet compilation that appends each stage's output (retrieved atoms, graph facts, summaries) rather than overwriting it, with a transition/co… |
| D3-36 | Dense block growth rate and transition layer | budget arithmetic for accumulating context. Each stage adds k chars; compress by half between stages to stay under the 24k cap. |
| D3-37 | AnyNet design space (stem/body/head, 17 parameters) | describe the MITRA routing/retrieval configuration as a design space (lex weight, vector dims, candidate count, budget, per-agent thresholds) and sear… |
| D3-38 | Design-space assumptions (multi-fidelity search) | evaluate routing or retrieval variants on a cheap probe subset first, but check rank correlation against the full P01–P22 suite and build a held-out s… |
| D3-39 | Error CDF of a design space; empirical CDF | compare two routing policies, retrieval configs or prompt variants by the ECDF of per-task error or failure over sampled seeds/tasks, instead of one h… |
| D3-40 | CDF dominance as a decision rule | accept/reject rule for evolution-propose. Ship a change only if the error ECDF dominates the incumbent's on the eval set. |
| D3-41 | Constraint-by-ablation steps (AnyNetA→B→C→D→E) | simplify MITRA config by tying parameters (e.g. one threshold for all agents) and keep each tie only if the ECDF of eval error doesn't degrade. |
| D3-42 | RegNet linear width rule | fit simple parametric rules (e.g. linear) to the top configs to get interpretable policies, such as the retrieval candidate count scaling with query c… |
| D3-43 | Scalability vs. inductive bias (principle) | decision record. With small telemetry, prefer strong priors (hand rules, n-grams) over high-capacity learned models. |
| D3-44 | Sequence data and sequence (density) modelling | session histories as sequences of {user turn, tool call, outcome}. Sessions are i.i.d. units, turns inside them are dependent, so split train/test by … |
| D3-45 | Autoregressive model | predict the next tool call, or the next router score or outcome, from the session history. |
| D3-46 | Fixed-window (τ-lag) autoregression and training-set construction | lag features for telemetry forecasting (daily routed-task counts, error rate) to set expected values for drift alarms. |
| D3-47 | Latent autoregressive model | a running session-state summary (e.g. a rolling "user frustration" or "task phase" state) updated per turn, for routing decisions. |
| D3-48 | Stationarity (definition) | drift detection is the test of this assumption on router and telemetry dynamics (compare fitted AR coefficients across windows). |
| D3-49 | Chain-rule factorisation of a sequence (language model) | score how typical a session's tool-call sequence is. Low likelihood means an anomalous session, which feeds incident detection. |
| D3-50 | Markov condition; first- and τ-th-order Markov models | tool/skill transition matrix P(next tool / current tool) from session histories, for next-step suggestions, routing priors and anomaly scoring. |
| D3-51 | Reverse-order factorisation and causal direction | model the forward direction (cause → effect) for incident chains, e.g. tool error → user correction. |
| D3-52 | k-step-ahead prediction and error accumulation | limit forecast horizons for capacity or drift baselines, and report error as a function of k before trusting long-range telemetry projections. |
| D3-53 | Text preprocessing pipeline: tokenise, vocabulary, indices | tokenising tool-call names and skill IDs in session logs into a vocabulary, with <unk> for new tools; the same choices apply to BM25 tokenisation of m… |
| D3-54 | Zipf's law | (a) fit α to tool-call, skill-use and memory-token frequencies to characterise the long tail; (b) dedup/consolidation of ~69,600 memory rows — expect … |
| D3-55 | Stop words and n-gram frequency observations | BM25 over memory rows. Stop words carry little IDF, and n-grams (bigrams/trigrams) of tool names are more diagnostic than single tools. |
| D3-56 | n-gram (unigram/bigram/trigram) approximations | baseline next-action models for session logs; also an evaluation baseline that any learned session model must beat. |
| D3-57 | Relative-frequency (maximum-likelihood) n-gram estimates | P(agent succeeds / task type) or P(next tool / tool) from logs. Flag cells with low counts. |
| D3-58 | Laplace (additive) smoothing for n-grams | **directly applicable** to sparse telemetry. Smoothed success rate per (agent, task-type) when the outcome field is mostly null: (successes + ε·global… |
| D3-59 | Cross-entropy per token (average negative log-likelihood) | the score for any next-action / next-tool predictor and for routing-probability models on held-out sessions. It is a proper scoring rule, so it penali… |
| D3-60 | Perplexity | eval metric for session/tool-sequence models with a hard sanity bound (PPL < number of distinct tools). Per-session PPL under a reference model is an … |
| D3-61 | Random-offset sequence partitioning and shifted targets | build next-action training pairs from long session logs; random offsets avoid fixed phase alignment. |
| D3-62 | Hidden-state latent-variable model | a fixed-size session embedding updated per event, as opposed to n-gram tables. |
| D3-63 | MLP without state (reference) | none direct. |
| D3-64 | RNN recurrence and output | a candidate learned session model (next tool, routing target) to compare against the n-gram baseline (D3-56/58) by perplexity. |
| D3-65 | Character-level RNN LM: one-hot, softmax, cross-entropy | categorical encoding of tool IDs / agents (one-hot or embedding, never the raw integer id) in any learned router. |
| D3-66 | Lipschitz bound on an objective change per step | bound per-update change for any online-updated weights (e.g. a skill-quality score updated from user corrections); cap step size times signal magnitud… |
| D3-67 | Gradient clipping (norm projection) | **directly applicable.** Cap the influence of any single event on online-updated quantities: skill/agent quality updates from user corrections, EMA te… |
| D3-68 | Decoding with prefix warm-up (greedy) | next-action suggestion given the current session prefix. Detect repetitive loops in agent behaviour (the same tool repeated) as a failure signature. |
| D3-69 | BPTT: simplified gradient decomposition | none direct (training mechanics). Conceptually, credit assignment of a session's final outcome back to early routing decisions. |
| D3-70 | Recurrence-unrolling lemma | the same closed form describes compounding in any multiplicative chain, e.g. confidence propagated through multi-hop knowledge-graph inference (a prod… |
| D3-71 | BPTT gradient strategies: full, truncated, randomized truncation | the ξ trick (keep with prob π, reweight by 1/π) is a general unbiased-subsampling estimator, usable to subsample the 2000 memory candidates or 69.6k r… |
| D3-72 | BPTT in detail: linear RNN gradients | stability check for any linear recurrent update in MITRA (e.g. score_t = a·score_{t−1} + b·signal_t). Require /a/ < 1 or the baseline diverges. The sp… |
| D3-73 | Power iteration alignment (exercise) | power iteration over a memory/knowledge graph (PageRank-style centrality) converges to the top eigenvector. Useful for entity importance ranking. |
| D3-74 | Modern RNN preview (LSTM, GRU, bidirectional) | none direct (pointer). |
| D4-01 | LSTM gates (input, forget, output) | none direct (pattern: learned soft gate ∈(0,1) for "admit / retain / surface" decisions on memory rows). |
| D4-02 | LSTM input node (candidate cell) | none direct. |
| D4-03 | LSTM memory-cell update | retention model for memory strength: s_t = f·s_{t-1} + i·new_evidence, with f = decay (forget), i = admission weight — a principled form for consolida… |
| D4-04 | LSTM hidden state | none direct (separation "stored strength" vs "surfaced in recall" is the analogue). |
| D4-05 | GRU reset and update gates | none direct. |
| D4-06 | GRU candidate hidden state | none direct. |
| D4-07 | GRU hidden-state update (convex combination) | skill/agent quality from user corrections: q_t = z·q_{t-1} + (1−z)·obs_t (obs = 1 accepted / 0 corrected); z fixed (e.g. 0.9) or made evidence-depende… |
| D4-08 | Deep (stacked) RNN layer | none direct. |
| D4-09 | Deep RNN output layer | none direct. |
| D4-10 | Bidirectional RNN states | none direct (note: bidirectional encoders = BERT-style, D4-55; appropriate for embedding memory rows, not for generation). |
| D4-11 | BiRNN concatenation and output | none direct. |
| D4-12 | Fixed-length batching: pad/truncate, valid length, <unk>, <bos>/<eos> | tokenizer/vocab for BM25: min-frequency cutoff + <unk>; valid_len concept = per-candidate real length used to mask padding when vectorizing 2000 candi… |
| D4-13 | Encoder–decoder architecture (definition) | none direct (conceptually: context packet compile = encoder; answer generation = decoder; budgeted packet is the bottleneck). |
| D4-14 | Teacher forcing | evaluation design: probes that grade each step with the gold prior step overstate end-to-end agent quality; P01–P22 should also be run free-running. |
| D4-15 | Encoder recurrence and context variable | none direct. |
| D4-16 | Decoder state and conditional distribution | none direct. |
| D4-17 | Masked cross-entropy loss | router telemetry: compute any accuracy/calibration metric only over rows with non-null `outcome` (mask), report the denominator Σm explicitly; never t… |
| D4-18 | Greedy decoding (prediction loop) | greedy routing = pick top-scoring model/skill each step; acceptable baseline for single-hop routing. |
| D4-19 | n-gram precision p_n (clipped) | near-duplicate test in consolidation (p1, p2 between two short memory rows); output-vs-reference comparison. |
| D4-20 | BLEU | cheap reference-comparison metric for probes P01–P22 and regression checks of agent outputs; use k=2 for short outputs, add smoothing (e.g. p_n=max(p_… |
| D4-21 | BLEU brevity-penalty example | guard against terse agent answers scoring well on overlap metrics. |
| D4-22 | Output search-space size | plan space over S skills/agents with depth D is S^D — e.g. 7 options (3 models + 4 agents) depth 5 = 16,807; exhaustive only for tiny D. |
| D4-23 | Most-likely sequence objective | plan scoring = product of per-step success probabilities; requires calibrated step probabilities — current router scores are uncalibrated, so calibrat… |
| D4-24 | Exhaustive search cost | justification for bounded beam instead of full plan enumeration. |
| D4-25 | Beam search (algorithm) | bounded planning: keep k partial plans (chains of skill/agent/model calls), expand by all next actions, score by cumulative log success-probability, p… |
| D4-26 | Beam final score with length normalization | compare plans of different depth fairly; α=0.75 default, tune on held-out plan outcomes once they exist. |
| D4-27 | Beam search cost | budget rule: expansions = k·/actions/·depth; e.g. k=3, 7 actions, depth 5 = 105 scored expansions. |
| D4-28 | Attention pooling (definition) | memory recall = attention over 2000 candidates: q = task, k_i = row embedding/BM25 doc, v_i = row text; weights decide what enters the 24,000-char bud… |
| D4-29 | Special cases of attention weights | top-K recall = hard 0/1 weights; softmax weights allow budget proportional allocation; uniform = no ranking baseline for ablation. |
| D4-30 | Weight normalization | normalizing raw nonnegative recall scores (e.g. BM25 ≥ 0) per query. |
| D4-31 | Softmax attention weights | convert ranking score s_i = 0.6·lex_i + 0.4·overlap_i into weights w_i = softmax(s_i/τ); τ (temperature) controls peakedness; s must be standardized f… |
| D4-32 | Gradient of softmax attention = covariance (exercise claim) | none direct (diagnostic: low covariance among recalled rows = query perturbation won't change recall — stable but possibly narrow). |
| D4-33 | Similarity kernels (Gaussian, Boxcar, Epanechikov, Constant) | kernel choice for "similar past tasks" in router telemetry: Gaussian on embedding distance = smooth; Boxcar = fixed-radius neighbour set (cosine thres… |
| D4-34 | Nadaraya–Watson kernel regression | predict outcome (success prob.) of routing a new task to grok-4.7 / gpt-6.1-sol / opus / an agent as kernel-weighted mean of outcomes of similar past … |
| D4-35 | Gaussian kernel with width σ (bandwidth) | σ ≡ temperature for recall/kernel-routing: equivalence τ = σ² when keys are unit-norm (see D4-37). Tune σ by leave-one-out on rows with outcomes. |
| D4-36 | Parzen window density estimate (exercise) | density of past telemetry near a new task = novelty signal; low p̂ ⇒ out-of-distribution task → route conservatively / flag for drift. |
| D4-37 | Gaussian score ⇒ dot product | L2-normalize the 256-d memory vectors; then cosine = dot product = Gaussian-kernel ranking, and dedup thresholds on cosine are distance thresholds (‖q… |
| D4-38 | Variance of dot product and 1/√d scaling rationale | for 256-d raw (unnormalized, unit-variance) vectors divide by √256 = 16; for cosine scores instead pick τ explicitly (e.g. τ≈0.05–0.1 makes softmax no… |
| D4-39 | Scaled dot-product scoring function | as D4-38. |
| D4-40 | Scaled dot-product attention weights | vector-route weights over 2000 candidates. |
| D4-41 | Masked softmax | exclude ineligible candidates (deleted/superseded rows, rows outside scope, rows already in packet) from recall softmax without changing array shapes;… |
| D4-42 | Batch matrix multiplication | score many queries (e.g. probe set) against their own candidate sets in one call. |
| D4-43 | Matrix form of scaled dot-product attention | one-shot scoring of query batch × 2000×256 candidate matrix. |
| D4-44 | Bilinear compatibility qᵀMk | map task-embedding space to memory-row or skill-description space if they use different encoders (fit M by least squares on known good pairs). |
| D4-45 | Additive attention scoring | none direct now (would need labeled relevance data); candidate learned reranker form once outcome labels exist. |
| D4-46 | Bahdanau attention context | re-run recall per sub-step of a multi-step task using the current working state as query (dynamic context compile) rather than one packet compiled at … |
| D4-47 | Multi-head attention: heads | multiple ranking "heads": lexical (BM25), vector, graph-neighbour, recency — each its own softmax over candidates, combined (D4-48) rather than a sing… |
| D4-48 | Multi-head attention: output projection | current 0.6·lex + 0.4·overlap is a hand-set W_o; to replace it, fit the mixing weights on probes/outcomes (none held out yet — create a held-out set f… |
| D4-49 | Head dimension choice | none direct. |
| D4-50 | Self-attention | dedup/consolidation: self-attention over a candidate cluster = each memory row's similarity distribution over others; rows whose weight mass concentra… |
| D4-51 | Complexity: CNN vs RNN vs self-attention | all-pairs similarity cost: 2000 candidates → 4×10^6 pairs × 256 ≈ 1.0×10^9 mult-adds (fine); 69,600 rows → 4.84×10^9 pairs (×256 ≈ 1.24×10^12) — do bl… |
| D4-52 | Sinusoidal positional encoding | time/recency features for memory rows: encode age (days) with sin/cos at multiple frequencies so similarity can reflect temporal proximity; also for g… |
| D4-53 | Relative position as linear rotation | none direct (justifies D4-52 time encoding: "Δt apart" is a fixed transform regardless of absolute date). |
| D4-54 | Positionwise feed-forward network | none direct. |
| D4-55 | Residual + layer normalization (Add & Norm, post-norm) | per-row (feature-wise) standardization vs per-column (across candidates) standardization of score features — for combining lex/vector/overlap, standar… |
| D4-56 | Transformer encoder block | none direct. |
| D4-57 | Embedding scaling before positional encoding | when adding auxiliary features (recency, D4-52) to normalized vectors, scale explicitly so neither term swamps the other. |
| D4-58 | Transformer decoder block and causal masking | evaluation/drift: a model scoring step t must only see information available at t — causal masking principle for backtests of the router on telemetry … |
| D4-59 | ViT patching | none direct (lesson: architecture with weaker priors needs more data — prefer simple fixed-form rankers until telemetry volume is large). |
| D4-60 | Pre-normalization block (ViT) and GELU MLP | none direct. |
| D4-61 | Encoder-only pretraining (BERT, masked LM) | embedding model for memory rows/skill descriptions should be encoder-style (bidirectional) — informs choice of embedding model behind the 256-d vector… |
| D4-62 | Encoder–decoder pretraining (T5 span corruption, text-to-text) | none direct (pattern: task-description prefix = skill routing header in prompts). |
| D4-63 | Decoder-only LM pretraining and in-context learning | routing among decoder-only LLMs (grok-4.7, gpt-6.1-sol, opus) — few-shot examples in prompt are a lever independent of model choice; measure per-model… |
| D4-64 | Transformer scaling laws (power law, qualitative) | model choice: scaling laws justify a prior "larger/more-compute model ⇒ lower loss" but give no per-task routing rule; route by measured per-task outc… |
| D4-65 | Sample efficiency of larger models | none direct. |
| D4-66 | Compute-optimal tradeoff (Chinchilla vs Gopher) and LLM data points | in the Models registry, don't rank models by parameter count; record training-data/compute where known and rely on measured outcomes. |
| D4-67 | Instruction tuning, RLHF/RLAIF, chain-of-thought (methods catalog) | self-consistency = sample k answers and majority-vote → also yields an empirical agreement rate usable as a confidence signal (addresses uncalibrated … |
| D5-01 | Empirical risk vs risk (optimization goal ≠ learning goal) | Router weight tuning on the P01–P22 probes is empirical-risk minimization on 22 points with an EMPTY held-out set → any tuned ranking weights (0.6/0.4… |
| D5-02 | Local vs global minimum (definition) | greedy/coordinate tuning of retrieval or routing weights may stop at a local optimum; use random restarts or noisy (resampled-probe) evaluation. |
| D5-03 | Saddle point (1-D and 2-D examples) | none direct (a stop criterion of "gradient/improvement ≈ 0" in any tuner does not prove optimality). |
| D5-04 | Hessian eigenvalue test for stationary points | none direct; useful if MITRA ever fits a multi-weight scoring model by Newton/quasi-Newton (check H before trusting). |
| D5-05 | Vanishing gradient (tanh example) | uncalibrated confidence scores passed through a saturating squash (sigmoid/tanh) lose all learning signal near 0/1 — corrections at 0.98 vs 0.99 barel… |
| D5-06 | Convex set | feasible sets for scoring weights: the probability simplex {w ≥ 0, Σw = 1} for blending lex/overlap is convex → grid/convex search is well-posed; the … |
| D5-07 | Intersection of convex sets is convex; union need not be | stacking AND-constraints on a calibration problem (weights ≥0, sum=1, budget-share ≤ c) keeps it convex; "either-or" routing rules do not. |
| D5-08 | Convex function | scoring design — a convex loss (squared error, log-loss) on calibration of confidence scores has no spurious local minima (D5-11); prefer convex calib… |
| D5-09 | Jensen's inequality |  |
| D5-10 | Jensen bound for latent-variable log-likelihood (variational bound) | consolidation/dedup of ~69,600 rows via latent cluster labels (Y = duplicate-cluster id) could be scored by this bound; none direct today. |
| D5-11 | Local minima of convex functions are global (theorem + proof) | choose convex calibration losses for confidence scores and ranking-weight fitting so a single run of GD is trustworthy; still check existence (e.g. se… |
| D5-12 | Below (sub-level) sets of convex functions are convex | an acceptance region "loss ≤ b" for drift detection or Models-registry validation tests is convex in parameters if the loss is convex → acceptable par… |
| D5-13 | Second-derivative / Hessian test for convexity | Models-registry validation test: for any registered scoring/loss model claim "convex", verify numerically that the finite-difference Hessian is PSD on… |
| D5-14 | Lemma: convexity along lines | cheap randomized convexity check for a multi-weight scoring function: sample pairs of weight vectors and test convexity along the segment. |
| D5-15 | Constrained convex optimization (problem form) | memory recall packing = maximize relevance s.t. Σ len_i·z_i ≤ 24,000 chars; its LP relaxation (0 ≤ z_i ≤ 1) is convex; the true problem is a 0/1 knaps… |
| D5-16 | Lagrangian (saddle-point formulation) | the 24,000-char budget's multiplier α = marginal relevance per char at the cutoff; a nonzero α tells whether the budget is binding (diagnostic for rai… |
| D5-17 | Penalties (soft constraints; weight decay) | regularize learned scoring weights toward the current defaults (penalty λ//w − w0//²) when fitting on few corrections — prevents wild swings from spar… |
| D5-18 | Projection onto convex set (incl. gradient clipping) | clip the per-event update to any running quality estimate (/Δq/ ≤ θ) so one anomalous user correction cannot swing a skill/agent rating; project blend… |
| D5-19 | First-order Taylor justification of gradient descent (1-D) | generic rule for any iterative estimate update: new = old − step × (error signal). |
| D5-20 | Learning-rate too small / too large (divergence threshold) | an EMA quality update q ← q + η(y − q) is GD on ½(q − y)² (∂/∂q = q − y): it is stable iff 0 < η < 2, monotone (no overshoot) iff η ≤ 1; η = 1 means "… |
| D5-21 | Gradient descent can land in poor local minima (nonconvex) | none direct (warning for tuning weights with large steps). |
| D5-22 | Multivariate gradient and gradient descent | fitting the retrieval blend weights (w_lex, w_overlap, …) against relevance labels. |
| D5-23 | Newton's method | fitting a small (2–5 parameter) calibration model (e.g., Platt scaling of confidence scores) by Newton is cheap and fast; guard with /H/ / damping. |
| D5-24 | Newton convergence analysis (quadratic rate) | none direct. |
| D5-25 | Diagonal preconditioning |  |
| D5-26 | Gradient descent with line search | tuning a single scalar (e.g., the recall budget cut-off, a confidence threshold, or the lex/overlap mix α ∈ [0,1]) against a held-out convex-ish metri… |
| D5-27 | Finite-sum objective and its gradient | aggregated router/route quality over all telemetry rows; recomputing from scratch each time is O(n) → use incremental (stochastic/EMA) updates. |
| D5-28 | Stochastic gradient descent and unbiasedness | each new telemetry outcome is a single-sample unbiased estimate of route quality; a constant-rate EMA therefore never converges, it tracks with noise … |
| D5-29 | Dynamic learning-rate schedules (piecewise constant, exponential, polynomial) |  |
| D5-30 | SGD distance recursion (convex convergence analysis, step 1) | none direct (analysis basis for D5-31). |
| D5-31 | SGD convergence bound for convex objectives |  |
| D5-32 | Sampling with vs without replacement (0.63 / 0.37) | (a) consolidation/dedup passes over 69,600 rows must use permutation (without replacement) batches — random-with-replacement sampling would leave ~37%… |
| D5-33 | Minibatch gradient and variance reduction | evaluation precision — the standard error of a mean probe score falls as 1/sqrt(n_probes): 22 probes give SE ≈ σ/4.7; to halve SE need 88. Same for ro… |
| D5-34 | Vectorization/caching cost model for matrix multiply | compute BM25/vector scores for all 2000 candidates as one matrix op (2000×256 @ 256), never a Python loop per candidate; batch dedup similarity in blo… |
| D5-35 | GD vs SGD vs minibatch: time-to-loss trade-off | batch telemetry updates (e.g., recompute route estimates every k=10–100 outcomes) rather than per-row Python loops; keeps within the ~180 s foreground… |
| D5-36 | Leaky average / velocity (momentum accumulator) | DO NOT use this un-normalized form for quality estimates — it is a sum, not a mean, and its magnitude depends on β and on how many events arrived. For… |
| D5-37 | Ill-conditioned quadratic example | same dilemma when one global update rate is used for both frequently-used routes (opus, many outcomes) and rare ones (thresher): per-key rates (D5-43)… |
| D5-38 | Momentum method | none direct for estimates; conceptually: trend term for drift detection (a momentum on residuals flags sustained degradation while cancelling noise). |
| D5-39 | Effective sample weight of leaky average |  |
| D5-40 | Quadratic convex function: minimizer and eigen-decoupling theorem | none direct; justifies analysing each independent estimate (per-route) separately. |
| D5-41 | Scalar GD convergence on λ/2·x² and momentum stability range |  |
| D5-42 | Count-based per-feature learning rate (Adagrad motivation) |  |
| D5-43 | Condition number and diagonal rescaling | compute κ of the feature covariance of the recall features [lex, overlap, vector-sim]; large κ ⇒ the 0.6/0.4 blend is ill-posed and small data changes… |
| D5-44 | Adagrad | per-route adaptive update rate where s_r accumulates squared residuals (y − q̂)² of the route's outcomes. Rationale: decay is automatic and evidence-w… |
| D5-45 | RMSProp | running second-moment s_r of route outcomes → running variance var_r = s_r − q_r² (with both EMAs on same γ); feeds drift/incident detection (z = (y −… |
| D5-46 | Adadelta | none direct; idea of self-scaling update (step ∝ RMS of recent estimate changes) could auto-tune EMA rate for drift trackers, but unvalidated. |
| D5-47 | Adam: EMA of first and second moments |  |
| D5-48 | Adam bias correction |  |
| D5-49 | Adam update rule | signal-to-noise ratio v̂/sqrt(ŝ) is a ready-made "confidence that this route's trend is real" statistic for drift alarms (/v̂//sqrt(ŝ) of residuals); … |
| D5-50 | Adam as innovation form; Yogi update | variance tracker for route outcomes that are SPARSE and bursty (most outcomes null; corrections arrive in bursts): Yogi-style sign update makes the va… |
| D5-51 | Square-root scheduler | default schedule for per-route quality update rate keyed on t_obs (see D5-29, D5-42). |
| D5-52 | Factor (multiplicative) scheduler with floor | drift-aware estimate: decay the update rate as evidence accumulates but floor at η_min (e.g. 0.02 ⇒ window ≈ 50 outcomes) so a model change (e.g., gro… |
| D5-53 | Multi-factor (piecewise constant) scheduler | "reduce on plateau" for estimates: keep a higher rate until the EMA stabilizes (no significant change over a window), then halve. |
| D5-54 | Cosine scheduler (Loshchilov & Hutter) | for a FIXED-length calibration job (e.g., one-off refit of ranking weights over k epochs on labelled recall data) use cosine; not suited to open-ended… |
| D5-55 | Linear warmup |  |
| D5-56 | Imperative vs symbolic (compiled) execution | always benchmark claimed speedups (Benchmark/Timer pattern) before adopting; trust measurements over prose. |
| D5-57 | Asynchronous frontend/backend execution | long jobs (consolidation of 69,600 rows) under the ~180 s foreground limit: enqueue work in a background process, checkpoint/synchronize per batch so … |
| D5-58 | Automatic parallelism & overlapping compute/communication | pipeline recall: fetch/score candidate batch i+1 while packing batch i; run independent probes P01–P22 concurrently. |
| D5-59 | Memory latency vs burst bandwidth | store vectors for 2000 candidates / 69,600 rows as one contiguous float32 array (69,600×256×4 B ≈ 71 MB) and scan sequentially rather than per-row loo… |
| D5-60 | Storage IOPS (HDD vs SSD vs NVMe) | SQLite brain with 69,600 rows — batch writes in transactions (large blocks), avoid per-row commits; append-only logs rather than random rewrites. |
| D5-61 | CPU vectorization / SIMD and cache hierarchy | use numpy vectorized ops (they use SIMD) for scoring; avoid multi-threaded writers to shared counters (false sharing analogue = lock contention on tel… |
| D5-62 | Training vs inference precision | store 256-d recall vectors as float16/int8 for scoring (inference) but accumulate running sums (EMA states, Σy, Σy², counts) in float64 to avoid drift… |
| D5-63 | Interconnect bandwidths | none direct (local single machine); conceptual: batch API calls to remote models rather than many small calls. |
| D5-64 | Latency numbers table | drift/incident detection for performance: register expected latencies per operation (recall query, SQLite batch, model API round trip) and alarm when … |
| D5-65 | Parallelization strategies (network, layerwise, data) | parallelize agents (acharya, jobs, vajra, thresher) over DIFFERENT data shards (data parallelism) of the 69,600-row consolidation with a single merge … |
| D5-66 | Data-parallel minibatch SGD on k GPUs | when sharding work, the merge must be a SUM of sufficient statistics (counts, Σy, Σy²) — mathematically identical to sequential processing; EMA states… |
| D5-67 | Allreduce (naive: gather to device 0, broadcast) | merging per-agent telemetry counters into the central registry, then redistributing the merged snapshot. |
| D5-68 | Parameter-synchronization cost comparison (4-GPU server) | none direct; principle: shard the reduction (each worker owns a key-range of counters) instead of one aggregator. |
| D5-69 | Ring synchronization (ring allreduce) | none direct (single host). |
| D5-70 | Multi-machine parameter server scaling | if multiple agents write telemetry, a single SQLite writer is the O(m) bottleneck; partition by key or batch writes. |
| D5-71 | Commutative gradient reduction and key-value push/pull |  |
| D6-01 | Image augmentation (train-only randomness) | evaluation probes P01–P22 must run deterministically (no sampling/temperature jitter) for the same "definitive results" reason. Label-preserving parap… |
| D6-02 | Per-channel standardization | when scores from several sources are fused (BM25 lexical and 256-d vector overlap in the 0.6·lex + 0.4·overlap ranker), standardize each with constant… |
| D6-03 | Fine-tuning / transfer learning procedure | none direct (MITRA does not train networks). By analogy: when a skill/agent quality model is updated from user corrections, update only a small calibr… |
| D6-04 | Bounding-box representations | the 1-D analogue is a memory or text span as [start, end) versus (center, length), used for span overlap (see D6-06). |
| D6-05 | Anchor box generation (scales × ratios) | none direct. Conceptually this is the "propose many candidates, then filter" stage, the same shape as MITRA's 2000-candidate recall pool. |
| D6-06 | Jaccard index / Intersection over Union (IoU) | the **primary dedup similarity** for consolidating the ~69,600 memory rows. Represent each memory as a set. For the 53,911 rows under 120 chars, use c… |
| D6-07 | Greedy assignment of ground-truth boxes to anchors | **consolidation clustering**. Rows = incoming/candidate memories, columns = existing canonical memories (or cluster heads). (1) Greedily pair each can… |
| D6-08 | Anchor offset encoding (box regression targets) | none direct. The pattern "regress a relative, log-ratio correction to a prior rather than an absolute value" applies if MITRA learns corrections to un… |
| D6-09 | Background class, positive/negative anchors, and loss masks | router telemetry rows have a **usually-null outcome**. Treat null as "masked", not as negative: compute losses and metrics as Σ(ℓ·m)/Σm over rows with… |
| D6-10 | Inverse offset transform (decode predictions) | none direct. |
| D6-11 | Non-Maximum Suppression (NMS) | **recall-hit dedup under the 24,000-char budget**. (1) Score the 2000 candidates (0.6·lex + 0.4·overlap). (2) Sort descending. (3) Greedily keep the t… |
| D6-12 | Detection post-processing: confidence floor and background confidence | apply a score floor to recall candidates *before* the O(n²) suppression of D6-11 to cut cost on 2000 candidates. Treat thresholds on uncalibrated scor… |
| D6-13 | Multiscale anchors and receptive fields | none direct. Analogy: recall at several granularities (session summary → memory row → span) with fewer candidates at coarse levels. |
| D6-14 | SSD: prediction-layer layout, scale schedule, anchor count, loss | none direct. The "sum of two task losses with a mask on the regression part" maps to D6-09. |
| D6-15 | Smooth L1 and focal loss | if a router or skill-quality scorer is fitted from user corrections, the focal weighting (1−p)^γ emphasizes the misrouted or hard tasks over the domin… |
| D6-16 | R-CNN family (R-CNN → Fast → Faster → Mask) | the structure of MITRA recall: a cheap proposer (BM25 + 256-d vectors → 2000 candidates), then NMS dedup (D6-11), then an expensive re-scorer on few i… |
| D6-17 | RoI pooling / RoI align | analogy only. A fixed-size summary (k bins × max) of variable-length memories or sessions makes them comparable or concatenable. Otherwise none direct… |
| D6-18 | Semantic vs image vs instance segmentation; label encoding | none direct. The "never interpolate categorical labels" rule applies to memory type or entity ids. |
| D6-19 | Transposed convolution (basic op, padding, stride, shape) | none direct. |
| D6-20 | Convolution as a matrix; transposed conv = Wᵀ | none direct. |
| D6-21 | Fully Convolutional Network (FCN) upsampling rule and bilinear init | none direct. The tile-cover-average rule generalizes to scoring long documents in fixed-size windows and averaging the overlapping window scores per t… |
| D6-22 | Neural style transfer: content loss | none direct. |
| D6-23 | Gram matrix and style loss | a Gram/co-occurrence matrix of feature channels is a position-free "profile". For skill/agent quality, a normalized co-occurrence matrix of correction… |
| D6-24 | Total variation loss | drift/incident detection. The 1-D TV of a metric series, Σ/x_t − x_{t+1}/, is a noise or volatility statistic. A windowed TV jump flags instability. A… |
| D6-25 | Style-transfer total loss and optimization | none direct. This is the generic weighted multi-objective pattern; MITRA's 0.6/0.4 blend has the same "hand-set weights on unnormalized terms" risk (s… |
| D6-26 | Stratified train/validation split with minimum one per class | directly addresses the **empty held-out set for probes P01–P22**. For each probe category (or task/skill class), reserve max(⌊n·0.1⌋, 1) examples as h… |
| D6-27 | Step learning-rate decay | none direct. |
| D6-28 | One-hot vectors and cosine similarity | the **vector half of recall** (256-d). Pure lexical BM25 is the one-hot analogue: synonyms score 0, which is why the 0.4·overlap vector term is needed… |
| D6-29 | Skip-gram conditional probability (softmax of dot products) | the conceptual model for learning memory/entity embeddings from co-occurrence (memories in the same session or entity mentions in the same row act as … |
| D6-30 | Skip-gram likelihood and loss | none direct beyond D6-29. |
| D6-31 | Skip-gram gradient w.r.t. the center vector | none direct. The pattern "gradient = observed − expected" also underlies any calibration update from outcomes. |
| D6-32 | CBOW model | averaging member vectors to represent a set, e.g. a cluster/canonical memory vector = mean of its members' 256-d vectors after consolidation (re-norma… |
| D6-33 | Negative sampling | (a) **Training or adapting the 256-d recall embeddings** from MITRA's own data: positive = (query, memory that the user actually used or did not corre… |
| D6-34 | Noise distribution and sampler for negative sampling | when sampling negative memories or skills (D6-33), weight them by usage_count^0.75, so very common rows do not dominate as negatives and rare rows sti… |
| D6-35 | Hierarchical softmax | **hierarchical routing**. Organize models, skills and agents as a binary or category tree (e.g. code vs non-code → language → skill). P(skill / task) … |
| D6-36 | Subsampling of frequent words | (a) **Consolidation sampling**: when building embedding or co-occurrence statistics from ~69.6k rows dominated by many near-identical short rows (53,9… |
| D6-37 | Dynamic context window extraction | building co-occurrence edges for the knowledge graph from memory streams: entities co-mentioned within a randomly sized window of rows or turns, which… |
| D6-38 | Masked binary cross-entropy with padding normalization | for router telemetry with a usually-null outcome, compute per-skill metrics as Σ(ℓ·m)/Σm over observed outcomes only. Report Σm (the count of observed… |
| D6-39 | Word similarity by cosine kNN | the vector side of memory recall (top-k over 2000 candidates by 256-d cosine), and **entity-merge candidates** for the knowledge graph (pairs with cos… |
| D6-40 | Word analogy by vector offset | a weak heuristic for knowledge-graph link completion (relation offset r ≈ vec(tail) − vec(head) from known pairs, used to propose tails for new heads)… |
| D6-41 | Skip-gram rewritten with global co-occurrence counts | the knowledge graph's co-occurrence counts x_ij (entity i with entity j in the same memory or session) are exactly these statistics; p_ij = x_ij/x_i i… |
| D6-42 | GloVe loss and weighting function | **knowledge-graph edge weighting**. Weight an edge by h(x_ij) = min(1, (x_ij/100)^0.75), so frequent pairs saturate and do not dominate while 1–2 co-m… |
| D6-43 | Ratio of co-occurrence probabilities (GloVe interpretation) | contradiction or disambiguation support. To tell two entities apart (e.g. two people with the same name), rank context terms by p(term/e1)/p(term/e2).… |
| D6-44 | fastText subword embedding | for the 53,911 short memory rows (<120 chars), the **shingle set G_w with 3–6-grams and boundary markers** is a good basis both for Jaccard dedup (D6-… |
| D6-45 | Byte Pair Encoding (BPE) — learning merges | a learned, corpus-specific tokenizer for MITRA's lexical index, giving recurring identifiers, path fragments and jargon in memory rows single tokens. … |
| D6-46 | BPE greedy longest-match segmentation | tokenize queries with the same learned vocabulary as the memory index (consistency between query and index). |
| D6-47 | Context-independent vs context-sensitive representations | MITRA's 256-d memory vectors are context-independent per row. The same row ("bank", a person's name) has one vector regardless of the query. Contradic… |
| D6-48 | BERT input representation | the packing format for a pair scorer of (query, memory) or (memory_A, memory_B) for re-ranking or contradiction (D6-58/D6-60). |
| D6-49 | Masked language modeling (MLM) corruption scheme | **self-supervised probe generation for an empty held-out set**. Mask a field of a stored memory (an entity, date, value) and check whether recall plus… |
| D6-50 | Next sentence prediction (NSP) | cheap training or eval pairs for relatedness: (memory, next memory in the same session) = positive; (memory, random memory) = negative. These are easy… |
| D6-51 | BERT pretraining loss and padding-weighted MLM | the Σ(ℓ·w)/(Σw + ε) form for metrics over rows with an observed outcome (D6-38). Sum separate objectives only after checking their scales (here MLM ≫ … |
| D6-52 | Context-sensitive token and pair encoding with pretrained BERT | none direct beyond D6-47 (MITRA uses fixed 256-d vectors). |
| D6-53 | Sentiment classification with a BiRNN and frozen GloVe | none direct. |
| D6-54 | One-dimensional cross-correlation (single and multi-channel) | n-gram pattern detectors over token sequences of short memory rows (cheap feature extraction for type classification). Optional. |
| D6-55 | Max-over-time pooling and the textCNN model | none direct. |
| D6-56 | Natural Language Inference (NLI) task and SNLI | **the label space for contradiction detection between memories**. For memories A and B: run NLI(A→B) and NLI(B→A). Contradiction in either direction →… |
| D6-57 | Decomposable attention — Attend step | **token-level contradiction evidence**. For memories A and B, compute e_ij from their token vectors (untrained: f = identity on the 256-d or word vect… |
| D6-58 | Decomposable attention — Compare and Aggregate steps | the full **attend → compare → aggregate contradiction detector** between memory pairs. Training-free approximation: compare features c_i = [a_i, β_i, … |
| D6-59 | BERT fine-tuning patterns (sequence-level and token-level) | the cross-encoder form for (query, memory) re-ranking (pair regression → relevance score) and (memory, memory) NLI. A text-pair regression head traine… |
| D6-60 | Extractive question answering: span start/end scoring | **budget-efficient recall packing**. Instead of inserting a whole long memory into the 24,000-char budget, extract the highest-scoring span (i ≤ j max… |
| D6-61 | NLI by fine-tuning BERT: pair truncation and stale parameters | **fair budget allocation when packing two texts**, such as two memories into a contradiction check or a query plus memory into a re-ranker. Shrink the… |
| D7-01 | Markov Decision Process (MDP) tuple | routing as an MDP — state = task features (+ context), action = {grok-4.7, gpt-6.1-sol, opus, acharya, jobs, vajra, thresher, skill X}, reward = task … |
| D7-02 | Transition function | P(next conversation state / state, chosen agent). Not needed for one-shot routing; needed if routing chains (agent hand-offs) are modelled. |
| D7-03 | Reward function | map user-correction events and probe pass/fail to r; also define an explicit reward for "no correction within N turns" (an implicit-feedback proxy, se… |
| D7-04 | Trajectory | a session = a trajectory of (context, routed agent, outcome) rows. Telemetry should log these as ordered tuples keyed by session. |
| D7-05 | Return of a trajectory | none direct (use the discounted version). |
| D7-06 | Discounted return | single-step routing means γ=0 (a contextual bandit). Multi-turn agent chains need γ>0 so that a cheap first hop that leads to an expensive fix gets pe… |
| D7-07 | Markov property / state augmentation | router state must include history features (prior agent used, prior correction, retry count). Otherwise routing outcomes look non-stationary. |
| D7-08 | Stochastic policy | the router's per-task-type distribution over agents. A stochastic policy gives the exploration data needed for unbiased evaluation. |
| D7-09 | Value function V^π | the expected outcome of a task-type state under the current routing policy, which is the baseline for judging a proposed policy change. |
| D7-10 | Two-stage (DP) decomposition | credit assignment for multi-hop agent chains. |
| D7-11 | Bellman expectation equation for V^π | offline policy evaluation if a transition model of agent chains is estimated. |
| D7-12 | Action-value function Q^π | **Q(task_state, agent)** is exactly the router's score table. The current router `score` should be read as an uncalibrated Q estimate. |
| D7-13 | Bellman expectation equation for Q^π | policy evaluation of a proposed router without deploying it, given a dynamics model. |
| D7-14 | Optimal policy | the target of routing optimisation. Per owner rule, π* may only be *proposed*, never auto-deployed. |
| D7-15 | Greedy (deterministic) optimal action | route = argmax over agents of (expected immediate quality − cost + γ·downstream value). |
| D7-16 | Principle of dynamic programming (Bellman optimality) | consistency check for any learned router table: V(s) should equal max_a Q(s,a). |
| D7-17 | Value Iteration (state-value form) + convergence | if a small explicit model of agent-chain transitions is estimated from telemetry, VI gives the optimal routing table at negligible cost. |
| D7-18 | Value Iteration (action-value form) | same as D7-17. This is the form Q-learning approximates. |
| D7-19 | Policy evaluation (iterative) | evaluate the *current* router against a *proposed* one before seeking owner approval. |
| D7-20 | Model-based vs model-free requirement | with sparse outcomes, a small explicit model (counts over task-type × agent) plus VI/bandits beats model-free Q-learning on raw rows. |
| D7-21 | Q-learning objective (empirical Bellman residual) | offline fitting of router Q from logged (state, agent, reward, next_state) rows. **Only rows with a non-null outcome contribute**, so the dataset is t… |
| D7-22 | Q-learning update rule | online update of router Q after each scored outcome (one-step: γ=0 gives `Q ← (1−α)Q + α·r`, an exponential moving average of agent quality per task t… |
| D7-23 | Terminal-state handling and unseen pairs | task completion = terminal. For a new agent/skill with no data, the router must not treat −∞ as "bad". Use an optimistic or GP prior instead (D7-43). |
| D7-24 | Greedy policy extraction from Q̂ | the router's exploit decision. |
| D7-25 | ε-greedy exploration policy | route a small fraction ε of low-stakes tasks to non-incumbent agents so that every (task-type, agent) cell gets data. Log the propensity for off-polic… |
| D7-26 | Softmax (Boltzmann) exploration policy | route with probabilities ∝ exp(score/T) once router scores are calibrated. Log π_e(a/s) as a propensity. |
| D7-27 | Periodic re-solving with exploration | batch router re-fits (e.g. nightly) produce a *proposal* diff, not an auto-promotion. |
| D7-28 | Self-correcting property / convergence of Q-learning | the strongest argument for making outcome capture (user correction / acceptance) mandatory in router telemetry. |
| D7-29 | Online tabular Q-learning (algorithm, from book code) | simulate the router on replayed telemetry before proposing. |
| D7-30 | Gaussian process (definition) | model "quality of agent/skill as a function of task embedding" (256-d vectors) to get a mean and an **uncertainty** from few labelled outcomes. |
| D7-31 | Weight-space view: linear-in-parameters models are GPs | Bayesian linear regression on hand-built task features (an n×d problem rather than n×n) for agent-quality estimates. Cheaper than a full GP if n is la… |
| D7-32 | Simple linear GP example | none direct (teaching example). The ±2√var band is the pattern for confidence displays. |
| D7-33 | RBF (squared-exponential) kernel | similarity kernel over task embeddings: quality(task, agent) is correlated between nearby tasks. |
| D7-34 | RBF as the limit of infinitely many radial basis functions | justification for using a GP on small labelled outcome sets. |
| D7-35 | Neural-network (Neal) kernel | none direct. |
| D7-36 | Stationarity | test it by fitting separate length-scales per task family. If they differ a lot, the stationary assumption is violated. |
| D7-37 | Ornstein–Uhlenbeck (exponential) kernel | an alternative kernel if quality changes abruptly across task types. |
| D7-38 | Noise-free GP posterior (conditioning) | see D7-43 (noisy version is the one to use). |
| D7-39 | Single-point conditioning: worked numbers (verified) | an intuition check. One correction event on a similar task (ρ≈0.9) still leaves ~44% of the prior sd. Do not demote or promote a skill on one sample. |
| D7-40 | Additive observation noise in the kernel | user-correction-based quality labels are noisy, so always include σ². |
| D7-41 | GP regression observation model | binary "corrected / not corrected" outcomes are **not** Gaussian. Either treat the per-task-cluster correction *rate* as approximately Gaussian, or no… |
| D7-42 | Joint prior over training targets and test function values | as D7-43. |
| D7-43 | GP predictive posterior (noisy, with mean function) | **quality estimation with few samples.** For each agent, fit a GP over task embeddings to observed quality labels. a_* = predicted quality for a new t… |
| D7-44 | Log marginal likelihood | choose the kernel length-scale over task embeddings and the noise level of quality labels from data, rather than hand-set weights like 0.6/0.4. |
| D7-45 | Two-step GP workflow (hyperparameter learning, then prediction) | the Models-registry entry for "agent quality GP" must record variables (task embedding, label), units, assumptions (Gaussian noise, stationary RBF), a… |
| D7-46 | Epistemic vs aleatoric uncertainty; credible-set types | report agent quality as "estimate ± epistemic band (n labels)" and keep it separate from inherent task-outcome noise. Never display an unlabelled conf… |
| D7-47 | GP computational cost and numerical conditioning | an exact GP over all ~69,600 memory rows is infeasible (69,600³ operations). Use one GP per agent on ≤ few thousand labelled task outcomes, which is f… |
| D7-48 | Length-scale/noise trade-off (MLL local optima) | when fitting quality GPs, run ≥2 initialisations and compare LML. Report which regime was selected; it says whether quality varies smoothly across tas… |
| D7-49 | HPO as global optimisation | tuning prompt/skill variants or the recall-ranking weights (0.6·lex + 0.4·overlap) as x, with f = error on evaluation probes P01–P22. **The held-out s… |
| D7-50 | Configuration space and priors | for recall weights use w_lex ∈ [0,1] linear with w_overlap = 1 − w_lex. For the candidate count (2000) and budget-related thresholds use a log scale. |
| D7-51 | Random search | the baseline for searching recall-ranking weights or prompt-template knobs offline. The cheapest defensible first step. |
| D7-52 | Grid search (baseline) | acceptable only for 1–2 knobs (e.g. w_lex alone). |
| D7-53 | Searcher / Scheduler / Tuner decomposition | the shape for an "evolution-propose" harness. A Searcher proposes skill/prompt variants, a Scheduler allocates probe budget, and the Tuner logs result… |
| D7-54 | Incumbent and any-time performance | track the best skill variant over time and cost (tokens/$) for each improvement campaign. It also gives a stopping signal when the curve flattens. |
| D7-55 | Comparing HPO algorithms over seeds | when comparing two routing/recall variants on probes, repeat across seeds or probe orderings, and with LLM sampling noise, before claiming a win. |
| D7-56 | Bayesian optimisation (framing only) | combine D7-43 (GP over configs) with an acquisition rule from another source to pick the next prompt/weight variant to evaluate. |
| D7-57 | Local searcher (exercise algorithm) | a natural search operator for skill/prompt variants: mutate one section of the best prompt at a time, so attribution is clean. |
| D7-58 | Synchronous vs asynchronous parallel HPO | run probe evaluations of candidate variants asynchronously across model backends (grok-4.7, gpt-6.1-sol, opus have different latencies, a classic stra… |
| D7-59 | Multi-fidelity objective | **r = number of probes evaluated** (e.g. 2 → 4 → 8 → all 22 of P01–P22, or number of replayed tasks). Low r is cheap and noisy; high r is expensive an… |
| D7-60 | Successive Halving (SH) | **eliminate weak prompt/skill variants cheaply.** With η=2: 8 variants on 2 probes → top 4 on 4 probes → top 2 on 8 probes → top 1 on all 22 (truncate… |
| D7-61 | SH implementation details (rung arithmetic, queue) | the probe-budget rung schedule for 22 probes: r_min=2, η=2 gives rungs 2,4,8,16,22 (K=3, so 16 is included before 22 is appended; 16 configs at the bo… |
| D7-62 | Asynchronous Successive Halving (ASHA) | continuous variant evaluation where probe runs finish at different times across models. Promote a skill variant to a larger probe set once η peers hav… |
| D7-63 | ASHA stopping variant vs pause-and-resume | probe evaluation is naturally resumable. Score probes incrementally per variant and stop when the variant fails its rung. No re-running is needed. |
| D7-64 | Hyperband — NOT PRESENT | (would hedge SH's r_min choice by running several SH brackets with different r_min. Source this from elsewhere.) |
| D7-65 | Discriminator: sigmoid output and cross-entropy loss | none direct. (A learned "is this memory/answer from distribution A or B" classifier is a two-sample test, see D7-69.) |
| D7-66 | Generator objective (saturating form) | none direct. |
| D7-67 | Generator objective (non-saturating, used in practice) | none direct. |
| D7-68 | GAN minimax objective | none direct. |
| D7-69 | Two-sample test (the GAN principle) | **drift detection**: train a cheap classifier (e.g. logistic regression on 256-d embeddings) to separate last week's router inputs from this week's. A… |
| D7-70 | Linear-Gaussian data example (covariance AᵀA) | none direct. |
| D7-71 | Leaky ReLU | none direct. |
| D7-72 | Transposed-convolution output size (DCGAN generator block) | none direct. |
| D7-73 | Collaborative filtering (CF) taxonomy | **task-type × agent (or task-type × skill) matrix** of outcomes. Item-based CF answers "agents that do well on task type X also do well on Y". A laten… |
| D7-74 | Explicit vs implicit feedback | **user corrections = explicit negative feedback** (sparse, high-value). Absence of correction, re-asks, abandonment, or accepting output = implicit fe… |
| D7-75 | Recommendation task types (incl. cold start) | routing = top-1 ranking of agents per task. Memory recall = top-n ranking of 2000 candidates under a 24,000-char budget. A new skill/agent is the cold… |
| D8-01 | Dot product and angle between vectors | angle/cosine between 256-d memory vectors in recall and dedup. |
| D8-02 | Cosine similarity | the vector half of memory recall (256-d). Dedup thresholds for ~69,600 memory rows. Calibrate thresholds against the empirical cosine distribution of … |
| D8-03 | Hyperplane and half-spaces (decision plane) | linear router decision on feature vectors (e.g. one model vs another). Mean-difference baseline classifier for skill/agent quality labels. |
| D8-04 | Matrix as transformation of basis vectors | none direct. Background for projections of 256-d embeddings. |
| D8-05 | Linear dependence | detecting redundant feature columns in router telemetry before fitting a model. |
| D8-06 | Rank | effective dimensionality of a memory-embedding set or telemetry feature matrix. |
| D8-07 | Matrix inverse and the 2×2 formula | none direct. |
| D8-08 | Solve Ax=b; do not invert | any least-squares fit in the Models registry (e.g. calibrating score→outcome). |
| D8-09 | Determinant as signed area/volume scale | none direct. Underlies the Jacobian in D8-36 and the Gaussian normalizer. |
| D8-10 | Tensor contraction and Einstein notation | batched similarity, e.g. the query × candidate score matrix for 2000 candidates. |
| D8-11 | Eigenvalue/eigenvector definition | spectral analysis of the knowledge-graph adjacency/Laplacian (centrality, clusters). |
| D8-12 | Eigendecomposition A = WΣW⁻¹ | none direct. |
| D8-13 | Powers, inverse and determinant via eigenvalues | none direct. |
| D8-14 | Symmetric matrices: orthogonal eigendecomposition | PCA of a covariance matrix of memory embeddings. Spectrum of a symmetric similarity graph for dedup clusters. |
| D8-15 | Gershgorin circle theorem | quick stability or conditioning check on a learned transition or score matrix. |
| D8-16 | Power iteration and the principal eigenvalue | PageRank-style centrality of knowledge-graph nodes. Its main eigenvector is a ranking prior. |
| D8-17 | Normalizing by the principal eigenvalue (iterated-map stability) | stability check for any iterated score propagation over the graph (spreading activation): normalize by the spectral radius. |
| D8-18 | Derivative definition and finite difference | sensitivity of a recall metric to a single knob (e.g. the 0.6 lexical weight) via a finite difference. |
| D8-19 | First-order (linear) approximation | predicting the effect of a small parameter change in before/after comparisons. |
| D8-20 | Common derivatives | none direct. |
| D8-21 | Sum, product and chain rules | none direct. |
| D8-22 | Second derivative and curvature | drift detection. A positive or negative second difference of a metric time series flags acceleration or deceleration. |
| D8-23 | Taylor series / polynomial approximation | none direct. Justifies local quadratic models in Newton-style tuning. |
| D8-24 | Partial derivative and gradient approximation | tuning the recall ranking weights (0.6/0.4) and BM25 parameters by gradient or finite difference. |
| D8-25 | Steepest descent direction / gradient descent | fitting the confidence-calibration parameters (Platt scaling) on router scores against outcomes. |
| D8-26 | Critical points and necessary condition for an optimum | sanity-checking optimizer outputs when tuning thresholds. |
| D8-27 | Multivariate chain rule | credit assignment through a multi-stage pipeline (retrieve → rank → answer): the sensitivity of the final score to each stage. |
| D8-28 | Backpropagation (reverse-mode accumulation) | none direct (we don't train nets). Conceptual model for propagating blame from an outcome back to the router, retriever and skill. |
| D8-29 | Hessian and symmetry of mixed partials | none direct. |
| D8-30 | Second-order Taylor (quadratic) approximation | local quadratic surrogate when tuning 2–3 recall knobs from a few evaluations. |
| D8-31 | Matrix calculus: gradient of a linear form | none direct. |
| D8-32 | Gradient of a quadratic form | none direct. |
| D8-33 | Gradient of matrix-factorization loss | low-rank factorization of a task×model outcome matrix to fill sparse router outcomes (the outcome field is usually null); only if enough outcomes exis… |
| D8-34 | Definite integral as area; Riemann sum | area under a recall@k or ROC curve for evaluation probes. |
| D8-35 | Fundamental theorem of calculus | none direct. |
| D8-36 | Change of variables (1-D and multi-D) | transforming a score distribution, e.g. the density of a logit-transformed confidence. |
| D8-37 | Signed-area convention | none direct. |
| D8-38 | Fubini's theorem (iterated integrals) | none direct. |
| D8-39 | Gaussian integral via polar coordinates | none direct. |
| D8-40 | Probability density function (pdf) | density model of router scores per outcome class. Density of memory similarity scores for dedup thresholds. |
| D8-41 | Cumulative distribution function (cdf) | empirical CDF of scores. Percentile thresholds. KS-style drift comparison of score CDFs before and after. |
| D8-42 | Mean (expectation) | mean outcome / success rate per route. |
| D8-43 | Variance | per-probe variance of scores across reruns. Noise floor for before/after comparisons. |
| D8-44 | Standard deviation | report score spread in native units (chars, ms, points). |
| D8-45 | Chebyshev's inequality | distribution-free incident/drift alarm. A metric beyond kσ of baseline happens with probability ≤ 1/k² under no change. Safe default when score distri… |
| D8-46 | Continuous uniform on [0,1]: mean and variance | null model for uniformly random scores or ranks (e.g. under H0, p-values are U(0,1)). |
| D8-47 | Cauchy distribution (heavy tails: no mean or variance) | latency/cost/length telemetry can be heavy-tailed. Use medians and quantiles, not means. |
| D8-48 | Joint density | joint distribution of (lexical score, vector score) for recall fusion. |
| D8-49 | Marginalization | per-model success marginal from a joint (model, task-type, outcome) table. |
| D8-50 | Covariance | does a router score co-vary with outcome? Co-movement of probe scores. |
| D8-51 | Variance of a sum | variance of a before−after difference on paired probes: Var(A−B) = VarA + VarB − 2Cov. Pairing reduces variance when Cov > 0, so run P01–P22 paired. |
| D8-52 | Correlation coefficient | is confidence score correlated with correctness (a minimum calibration check)? Correlation between the lexical and vector rankers (redundancy of the 0… |
| D8-53 | Correlation as weighted cosine | centred cosine of embeddings equals Pearson correlation. Use it for dedup when embeddings have a common offset. |
| D8-54 | Maximum likelihood principle (from Bayes with a flat prior) | estimating per-route success rates from telemetry outcomes. Fitting Models-registry parameters. |
| D8-55 | Bernoulli/coin likelihood and MLE | success rate of each agent (acharya/jobs/vajra/thresher) and model from the non-null outcome rows. Error rate of a skill from user corrections. |
| D8-56 | Log-likelihood and negative log-likelihood (NLL) | scoring a calibrated router-confidence model (mean NLL / log-loss) on outcome-labelled rows. Comparing models before and after. |
| D8-57 | Gradient of the NLL is linear time | none direct. |
| D8-58 | Average NLL as cross-entropy (model performance metric) | the eval metric for any probabilistic predictor (router confidence, classifier). |
| D8-59 | MLE for continuous variables (densities) | fitting a Gaussian or exponential model of score or latency distributions for drift baselines. |
| D8-60 | Bernoulli | the outcome of one routed task (success/fail). User-correction event per skill invocation. |
| D8-61 | Discrete uniform on {1,…,n} | null model for a random choice among k routes/agents (chance baseline). |
| D8-62 | Continuous uniform U(a,b) | null distribution of p-values under H0. Random tie-breaking. |
| D8-63 | Binomial | exact tests of "k successes out of n" on probe sets. Interval for a route's success rate (see D8-74). |
| D8-64 | Poisson (law of rare events) | drift/incident detection. Under a baseline rate λ, P(count ≥ k) flags anomalous counts of errors, corrections or incidents per day. Check variance ≈ m… |
| D8-65 | Central limit theorem / Gaussian | normal approximation for mean probe scores and success rates, giving z-tests and confidence intervals (D8-80, D8-81). |
| D8-66 | Exponential family | sufficient statistics let telemetry be stored as running sums (count, Σx, Σx²) per route instead of raw rows, which is enough for the mean, variance a… |
| D8-67 | Bayes-optimal classification rule | routing as classification. Choose the agent or model maximizing p(success / task features). |
| D8-68 | Conditional independence factorization (naive Bayes) | cheap baseline router or skill classifier from binary task features (keywords present). Do not trust its posteriors as calibrated confidence. |
| D8-69 | Bernoulli naive Bayes parametrization | as D8-68. |
| D8-70 | Training by counting + Laplace smoothing | smoothed success rates for sparse routes or agents: (successes+1)/(trials+2), so a 1/1 record does not read as 100%. Smoothed skill error rate from fe… |
| D8-71 | Log-space naive Bayes (underflow fix) | any product of many small probabilities (multi-evidence memory scoring, chained route probabilities). Always sum logs. |
| D8-72 | Posterior normalization (softmax of log scores) | turning router class scores into confidences, which then need calibration. |
| D8-73 | Estimator | every metric in the evaluation stack is an estimator. Declare its bias and variance in the Models registry. |
| D8-74 | Mean squared error of an estimator | comparing estimators of route success (raw proportion vs Laplace-smoothed) in simulation. |
| D8-75 | Statistical bias; unbiased / asymptotically unbiased | the router outcome field is usually null, so success rates computed only on rows with outcomes are biased if missingness depends on outcome (e.g. only… |
| D8-76 | Variance / standard error of an estimator | error bars on every reported eval number. With 22 probes, SE = sd/√22. |
| D8-77 | Bias–variance decomposition of MSE | choosing smoothing strength (Laplace pseudo-counts, consolidation thresholds). Trade bias for variance with small samples. |
| D8-78 | Hypothesis test: null and alternative | before/after comparison of any change (router weights, recall budget, skill edits). H0: no change in probe scores. |
| D8-79 | Significance level (type I error), power (type II error) | size the P01–P22 probe set and declare minimum detectable effects. 22 probes can only detect large effects. Also motivates building the empty held-out… |
| D8-80 | Test statistic | the mean paired difference in probe scores as T. |
| D8-81 | p-value and decision rule | before/after gate for changes. Probe-level drift alarms. |
| D8-82 | One-sided vs two-sided tests | "is the new router better?" is one-sided; "did anything change (drift)?" is two-sided. |
| D8-83 | General steps of hypothesis testing | the template for every evolution-propose / before-after experiment record. Pre-register α, effect size and n. |
| D8-84 | Confidence interval: definition and interpretation | report every probe or route metric as an interval. Compare changes by interval overlap plus a test. |
| D8-85 | Gaussian-mean CI via Student's t | CIs on mean probe scores (N = 22, so use t*), per-route success-rate CIs, before/after deltas (apply to paired differences). |
| D8-86 | Estimators for uniform θ (exercise) | none direct. Illustrates the bias–variance choice. |
| D8-87 | Self-information | novelty of a memory item. Low-probability (surprising) events or outcomes as drift signals. |
| D8-88 | Shannon entropy axioms (informal) | justification for using entropy as a redundancy and uncertainty measure. |
| D8-89 | Entropy (discrete) and differential entropy | router uncertainty: the entropy of the route distribution per task type (low = deterministic routing). Diversity of a recalled memory set. Entropy of … |
| D8-90 | Gibbs inequality / entropy as minimum code length | compression-based redundancy: memories that add few bits given existing memories are redundant. |
| D8-91 | Maximum entropy: uniform | normalized route entropy H/log(#routes), comparable across task types. Normalized entropy of confidence output as an abstain signal. |
| D8-92 | Joint entropy and its bounds | total information in (task type, chosen route). |
| D8-93 | Conditional entropy | H(outcome / route): how much outcome uncertainty remains after the routing decision (lower = more predictive router). H(label / features) for a skill … |
| D8-94 | Mutual information | memory redundancy: MI or overlap between memory rows or clusters for consolidation. Feature selection for the router: I(feature; outcome). Is the conf… |
| D8-95 | Properties of mutual information | an exact duplicate (invertible mapping) has I = H, meaning full redundancy. Gives the normalized redundancy score I/min(H(X), H(Y)) for dedup. |
| D8-96 | Pointwise mutual information (PMI) | knowledge-graph edge weighting from entity co-occurrence in memories. Term-association expansion for BM25 queries. Disambiguating entity mentions. |
| D8-97 | KL divergence | drift detection: D_KL(current score/route histogram ‖ baseline). Before/after comparison of route distributions. Measuring how a memory cluster's term… |
| D8-98 | KL properties; MI as KL | as D8-97 and D8-94. |
| D8-99 | Binary cross-entropy from log-likelihood | the proper scoring rule for router confidence vs binary outcome. Use it with the Brier score to evaluate calibration. |
| D8-100 | Cross-entropy: definition and decomposition | comparing two predictors on the same labels: the difference in CE equals the difference in KL to the truth, since H(P) is fixed. |
| D8-101 | Equivalence: max likelihood ⇔ min CE ⇔ min KL | justifies a single log-loss objective for fitting and evaluating any probabilistic router or classifier. |
| D8-102 | Multi-class cross-entropy with one-hot labels | evaluating a multi-way router (k routes: grok-4.7 / gpt-6.1-sol / opus / agents) against the observed best route. |
| D8-103 | Multinoulli (categorical) distribution and its log-likelihood | the route-choice distribution model. Category frequencies for memory types. |
| D8-104 | Perplexity (from exercise) | comparing language or retrieval models on held-out text. The effective number of choices for router confidence (2^H). |
| D8-105 | KL between Gaussians (exercise only) | drift between two Gaussian-fitted score baselines in O(1) from the stored sufficient statistics (D8-66). |
