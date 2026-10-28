# Domain Archetypes & Causal Decomposition Models

This reference outlines proven, deeply formalized structural decompositions for adapting the Ei-chan empirical diagnostic framework to specific enterprise, architectural, and commercial arenas.

Each archetype integrates:
1. **Mathematical Formalization (Mathize):** Explicit typed variables, physical/business units, governing structural equations, sensitivity matrices, and falsifiable kill conditions.
2. **Networked Node Architecture (Better Notes):** Atomic Quick Note extractions, bidirectional semantic relations (`depends_on`, `contradicts`, `refines`, `implements`), and inline transclusions.
3. **The Anti-Pointer Doctrine:** Complete inline deconstruction of all critical data structures, equations, and code blocks—zero deferred references.

---

## 1. Enterprise Solutioning & L&D Capability Design

When diagnosing enterprise capability briefs, RFPs, cohort telemetry, or workforce transformation curricula.

### Layer 1: Population Baseline & Environmental Telemetry
- **Demographics & Distribution:** Total headcount $N_{total}$, distribution across seniority tiers $\{L_1, L_2, L_3, L_4\}$.
- **Operating Capacity:** Available live learning hours per week $H_{avail}$ vs. billable project delivery pressures $B_{util} \in [0.0, 1.0]$.
- **Baseline Skill Index:** Diagnostic pre-assessment scores $S_{pre} \in [0, 100]$ across target technical competencies.

### Layer 2: Mathematical Formalization (Learning Velocity & Margin Model)
- **Governing Equations:**
  $$V_{learn} = \frac{\Delta S}{\Delta t} = \alpha \cdot H_{live} + \beta \cdot H_{lab} \cdot e^{-\lambda_{decay} \cdot \Delta t}$$
  $$M_{margin} = \frac{R_{gross} - \left( C_{trainer} \cdot H_{live} + C_{cloud} \cdot N_{learners} + C_{platform} 
ight)}{R_{gross}}$$
- **Variable Table:**
  | Symbol | Variable | Unit | Domain | Operational Meaning |
  |---|---|---|---|---|
  | $V_{learn}$ | Competency Acquisition Velocity | $\text{score} \cdot \text{week}^{-1}$ | $[0, 50]$ | Rate of measurable skill progression |
  | $H_{lab}$ | Hands-on Sandbox Lab Hours | $\text{hours} \cdot \text{week}^{-1}$ | $[0, 20]$ | Time spent debugging broken systems |
  | $\lambda_{decay}$ | Skill Atrophy Constant | $\text{week}^{-1}$ | $[0.05, 0.40]$ | Rate of decay without deliberate practice |
  | $M_{margin}$ | Enterprise Delivery Gross Margin | $\text{dimensionless}$ | $[-0.20, 0.85]$ | Net profitability of client engagement |
- **Sensitivity Matrix:**
  $$\frac{\partial M_{margin}}{\partial H_{live}} = -\frac{C_{trainer}}{R_{gross}} \quad \left[-0.85\% \text{ margin per added live lecture hour}
ight]$$

### Layer 3: Causal Friction & Behavioral Anti-Patterns
- **Passive Consumption Bias:** Learners default to watching video lectures rather than engaging in terminal environments.
- **Cognitive Overload Cascades:** Introducing distributed orchestration (e.g., Kubernetes/LangGraph) before learners have mastered basic async concurrency.
- **Commercial Conflation:** Blaming instructional design for poor adoption when root cause is lack of dedicated client sprint allocation ($H_{avail} < 1.0 \text{ hr/wk}$).

### Layer 4: Better Notes Relational Structure
```markdown
**Relations:**
- `depends_on`: [[curriculum-foundational-python-concurrency]]
- `refines`: [[qn-client-budget-ceiling-20261015]]
- `implements`: [[blueprint-titan-ai-academy-phase1]]
```

### Layer 5: Deterministic Enablement Runbook & Micro-Drills
- `IF [Diagnostic pre-score S_pre < 40] THEN [Mandate 8-hour asynchronous prerequisite lab before Cohort Kickoff]`.
- `IF [Delivery margin M_margin < 45%] THEN [Transition secondary mentor Q&A hours from 1:1 live sync to async community ticket queue]`.
- **Diagnostic Micro-Drill:** Injected Pipeline Bug—require learners to locate and repair an unhandled schema change in a streaming data pipeline under 20 minutes with zero instructor intervention.

---

## 2. Technical Post-Mortems & Infrastructure Incidents

When diagnosing production outages, security vulnerabilities, or catastrophic latency regressions.

### Layer 1: Environmental Metrics & Telemetry Baselines
- **Incident Coordinates:** Start timestamp $t_0$, Time to Detect ($TTD$), Time to Mitigate ($TTM$), Full Recovery ($TTR$).
- **Traffic Dynamics:** Peak request rate $\lambda_{peak}$ vs. baseline $\lambda_{base}$.
- **Resource Saturation:** CPU $U_{cpu}$, memory footprint $M_{rss}$, network I/O wait, active thread pool depth.

### Layer 2: Mathematical Formalization (Queueing & Saturation Invariants)
- **Governing Equations:**
  $$W_{queue} = \frac{
ho}{\mu \cdot (1 - 
ho)} \quad \text{where } 
ho = \frac{\lambda}{c \cdot \mu}$$
  $$\frac{dQ_{pool}}{dt} = \lambda(t) - \mu_{service}(t) \quad \text{for } 
ho \ge 1.0$$
- **Variable Table:**
  | Symbol | Variable | Unit | Domain | Operational Meaning |
  |---|---|---|---|---|
  | $\lambda$ | Request Arrival Rate | $\text{req} \cdot \text{s}^{-1}$ | $[0, 50000]$ | Ingress traffic volume |
  | $\mu$ | Component Service Rate | $\text{req} \cdot \text{s}^{-1} \cdot \text{worker}^{-1}$ | $[10, 500]$ | Mean service capacity per worker thread |
  | $
ho$ | Traffic Intensity / Utilization | $\text{dimensionless}$ | $[0.0, \infty)$ | System load ratio ($
ho \ge 1.0$ indicates overload) |
  | $W_{queue}$ | Mean Wait Time in Queue | $\text{milliseconds}$ | $[0, \infty)$ | Latency delay before processing starts |
- **Kill Condition Ledger:**
  - *Target Invariant:* $W_{queue} \le 50 \text{ ms}$ for all $\lambda \le 2500 \text{ req/s}$.
  - *Refutation Threshold:* $W_{queue} > 500 \text{ ms}$ observed on $> 3$ consecutive 10-second metric windows.
  - *Action:* Automatic shedding of non-critical RPC endpoints; trigger gateway circuit breaker.

### Layer 3: Mechanical vs. Systemic Root-Cause Taxonomy
- **Mechanical Code Defect:** Unindexed SQL join querying 14M rows inside a high-frequency polling loop.
- **Architectural Boundary Failure:** Ingress reverse proxy lacked request queue caps, permitting incoming sockets to consume all available file descriptors.
- **Process Failure:** Canary deployment bypassed to meet an executive launch deadline without running load verification tests.

### Layer 4: Better Notes Inlined Evidence Block
Never write "See Grafana snapshot". Inline the exact offending code and the telemetry trace:
```python
# BROKEN INVARIANT: Unbounded synchronous query execution in HTTP request path
# File: api/controllers/order_summary.py (Lines 112-118)
def get_order_history(user_id: str):
    # Offending unindexed query locking table under concurrent read load
    return db.session.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()

# PATCHED IMPLEMENTATION: Read replica routing + strict keyset pagination
def get_order_history_patched(user_id: str, cursor: int, limit: int = 50):
    return db.replica_session.query(Order).filter(Order.user_id == user_id, Order.id < cursor).limit(limit).all()
```

### Layer 5: Deterministic Mitigation & Chaos Verification Runbook
- `IF [Dependency latency > 400ms on 5 consecutive probes] THEN [Trip circuit breaker and serve stale cache with ETag]`.
- **Chaos Verification Drill:** Inject 500ms network latency onto the primary database connection pool in staging; assert that ingress gateway sheds load cleanly with HTTP 429 rather than cascading into HTTP 504 thread exhaustion.

---

## 3. High-Stakes Negotiations & Commercial Strategy

When diagnosing executive negotiation transcripts, contract disputes, or multi-party partnership structures.

### Layer 1: Commercial Coordinates & Environmental Constraints
- **Financial Stakes:** Contract Total Contract Value ($TCV$), Annual Recurring Revenue ($ARR$), gross margins.
- **Time Pressure & Deadlines:** Quarter-end deadlines, fiscal year expiration dates, impending board presentations.
- **BATNA Landscape:** Concrete alternative options for both parties (in-house build vs. competitor vendor vs. status quo).

### Layer 2: Mathematical Formalization (Surplus & Elasticity Model)
- **Governing Equations:**
  $$S_{total} = V_{perceived} - C_{delivery}$$
  $$S_{buyer} = V_{perceived} - P_{contract}, \quad S_{seller} = P_{contract} - C_{delivery}$$
  $$\epsilon_{price} = \frac{\Delta \text{Scope} \%}{\Delta P \%}$$
- **Variable Table:**
  | Symbol | Variable | Unit | Domain | Operational Meaning |
  |---|---|---|---|---|
  | $V_{perceived}$ | Buyer Perceived Valuation | $\text{USD}$ | $[0, \infty)$ | Maximum value attributed to solution by buyer |
  | $P_{contract}$ | Agreed Contract Price | $\text{USD}$ | $[C_{delivery}, V_{perceived}]$ | Settled commercial transaction point |
  | $C_{delivery}$ | True Operational Cost to Deliver | $\text{USD}$ | $[0, \infty)$ | Comprehensive labor, tooling, and overhead cost |
  | $\epsilon_{price}$ | Scope Concession Elasticity | $\text{dimensionless}$ | $[0.0, \infty)$ | Ratio of scope removed per dollar discounted |

### Layer 3: Behavioral Tells & Negotiation Dynamics
- **Unstated Drivers vs. Stated Objections:** Counterpart states "Your price is 30% above budget" [observed], but behavioral analysis reveals their real anxiety is personal reputational risk if implementation stalls past Q2 [inferred].
- **Premature Concessions:** Offering price discounts without demanding reciprocal concessions (e.g., longer multi-year lock-in, upfront billing, or relaxed SLA penalties).
- **Authority Bifurcation:** The technical sponsor has high enthusiasm but zero purchasing authority; the procurement officer has veto authority and zero interest in technical elegance.

### Layer 4: Better Notes Transclusion & Link Relations
```markdown
**Relations:**
- `depends_on`: [[pricing-governance-discount-approval-matrix]]
- `contradicts`: [[memo-procurement-stated-competitor-rate-card]]
- `implements`: [[commercial-playbook-phase2-expansion]]
```

### Layer 5: Deterministic Negotiation Response Playbook
- `IF [Counterpart demands a flat 20% discount on total contract value] THEN [Refuse discount on current scope; offer Tiered Structure where 20% savings requires transitioning from live bespoke instruction to standardized cohort tracks]`.
- `IF [Procurement introduces non-standard indemnity liability > 2x contract value] THEN [Counter with liability capped strictly at 12 months fees paid, or require mutual indemnity with identical reciprocal terms]`.

---

## 4. System State Backups & Reverse-Engineering

When analyzing legacy codebases, runtime snapshots, or undocumented data stores for exact reproduction.

### Layer 1: Physical Footprint & Invariant Baseline
- **Physical Attributes:** Total files $N_{files}$, uncompressed byte footprint $S_{bytes}$, checksum manifests.
- **Runtime Environment:** Operating system, kernel version, compiler/interpreter version, package manager locks (`poetry.lock`, `package-lock.json`).

### Layer 2: Mathematical Formalization (State Consistency & Entropy)
- **Governing State Invariant:**
  $$\mathcal{I}_{state} = \bigwedge_{k=1}^m \left( \text{hash}(C_k) == H_k^* 
ight) \wedge \left( \sum_{j} \text{rows}(T_j) == R_{total} 
ight)$$
- **Entropy & Portability Metric:**
  $$E_{host} = \sum_{p \in \text{Paths}} \mathbb{I}(p \text{ matches hardcoded host pattern})$$

### Layer 3: Causal Incident & Process Breakdown
- **Path Dependency Traps:** Scripts containing absolute host paths (e.g., `C:\Users\aniru\...`) failing silently when moved to new volumes.
- **Process Hierarchy Traps:** Gateway supervisors executing in-tree restarts that terminate parent conhost sessions, triggering cascading orphan process spawns.

### Layer 4: Better Notes Inlined Reproducibility Blueprint
Never say "See repo setup instructions". Inline the complete, non-assumptive bootstrapping sequence:
```bash
# DETERMINISTIC BOOTSTRAP PROTOCOL (Target: Python 3.13 / Windows 11)
# Step 1: Verify host Python version and virtualenv integrity
python -c "import sys; assert sys.version_info >= (3, 13), 'Requires Python 3.13+'"

# Step 2: Initialize isolated runtime with hardlink resolution
python -m venv C:/MITRA/venv313 --clear
C:/MITRA/venv313/Scripts/python.exe -m pip install --upgrade pip==24.3.1

# Step 3: Editable install of core harness packages with verified hash manifests
C:/MITRA/venv313/Scripts/pip.exe install -e "C:/Users/aniru/Documents/MitraHermes/hermes-fork"
```

### Layer 5: Deterministic Verification Gates
- `IF [Directory path length > 260 chars on Windows host] THEN [Enforce \\?\ extended prefix on all filesystem API calls]`.
- **Smoke Test Drill:** Execute end-to-end synthetic query across isolated SQLite shard; assert complete query resolution and zero terminal popups under 500ms.

---

## 5. Research Synthesis & Literature Deconstruction

When dissecting academic literature, whitepapers, or technical monographs into self-sustaining knowledge nodes (adapting the Zotero Better Notes research workflow).

### Layer 1: Bibliographic Coordinates & Provenance
- **Identity:** Title, authors, publication venue, publication year, DOI / ArXiv ID.
- **Artifact Locators:** Git repository URL, benchmark dataset, model checkpoint weights.

### Layer 2: Mathematical Formalization (Theorems, Proofs & Bounds)
- **Extract the Primary Theorem / Equation:**
  Never summarize an algorithm in vague sentences. Write out the exact mathematical formulation:
  $$\mathcal{L}_{total} = \mathcal{L}_{task}(\theta) + \beta \cdot D_{KL}\left( q_\phi(z|x) \,\|\, p(z) 
ight)$$
- **Assumptions and Boundary Constraints:**
  List every mathematical assumption required for the theorem or model to hold (e.g., "Assumes noise distribution is i.i.d. Gaussian $\mathcal{N}(0, \sigma^2 I)$").

### Layer 3: Empirical Benchmarks & Statistical Verification
- **Reported Metric Delta Table:**
  | Benchmark Dataset | Baseline Model | Proposed Method | Absolute Delta | Statistically Significant? |
  |---|---|---|---|---|
  | HumanEval (Pass@1) | 68.4% (GPT-4) | 74.2% (Proposed) | $+5.8\%$ | Yes ($p < 0.01$, $n = 164$) |
  | GSM8K | 82.1% | 85.3% | $+3.2\%$ | Yes ($p < 0.05$) |

### Layer 4: Better Notes Atomic Synthesis & Transclusion
- Extract atomic findings into discrete cards (`qn-paper-slug-finding-1`).
- Declare links to internal architecture components (`refines: [[algo-context-retrieval-engine]]`).
- Transclude the exact pseudocode or algorithmic block directly into the synthesis note.

### Layer 5: Deterministic Evaluation & Replication Protocol
- `IF [Benchmark gains evaporate when tested on held-out out-of-distribution prompts] THEN [Reject model promotion to production; classify as benchmark-overfitted]`.
- **Replication Drill:** Re-implement the core loss function in Python/NumPy; verify gradient values against paper test vectors with tolerance $\epsilon \le 10^{-6}$.
