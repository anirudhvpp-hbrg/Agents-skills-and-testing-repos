# Self-Sustaining Wiki Architecture: Building an Enduring, Compounding Knowledge Network

> *"A standalone note is a message in a bottle; a self-sustaining wiki page is a permanent node in an expanding brain. It carries its own complete context, defines its own first principles, and connects deterministically to the estate."*

---

## 1. The Core Philosophy of the Self-Sustaining Wiki Monograph

Traditional personal and organizational wikis fail because they devolve into either **cryptic shorthand collections** (illegible to anyone except the original author on that day) or **shallow high-level summaries** (stripping out the equations, diffs, and exact data needed for execution).

A **Self-Sustaining Wiki Monograph** solves this by enforcing three simultaneous properties:

1. **Self-Explanatory Completeness (Zero Primary Assumptions):**  
   The page does not assume the reader was in the room, read the Slack thread, or possesses oral history. Every core concept, operational baseline, acronym, and constraint is established explicitly from first principles within the page itself—without ever dumbing down the mathematical or technical rigor.
2. **Networked Connectivity (The Living Mesh):**  
   The page is not an isolated silo. It declares its incoming and outgoing semantic relations (`depends_on`, `refines`, `contradicts`, `implements`), allowing humans and agents to traverse forward and backward through reasoning chains.
3. **Execution-Ready Forensic Depth (The Anti-Pointer Doctrine):**  
   The page inlines the essential code snippets, mathematical equations, configuration parameters, and transcript excerpts directly in place. It refuses to point the reader to an external URL or vague document title that they will skip.

---

## 2. Wiki Node Taxonomy & Layered Structure

Following the Karpathy LLM Wiki pattern and deep enterprise knowledge architectures, notes are classified into four distinct structural archetypes:

```mermaid
graph TD
    subgraph Layer_1_Foundational
        E["Entity Pages<br/>(Services, Organizations, Key Counterparts)"]
        C["Concept & Invariant Pages<br/>(Mathematical Models, Architectural Laws)"]
    end

    subgraph Layer_2_Diagnostic_and_Applied
        D["Diagnostic Reviews & Post-Mortems<br/>(Outages, Negotiations, Code Audits)"]
        S["Master Synthesis Workspaces<br/>(Cross-Project Strategy, RFC Blueprints)"]
    end

    E <-->|Bidirectional Semantic Links| C
    C -->|Transcluded Invariants| D
    D <-->|Relational Mesh| S
```

### 1. Entity Pages (`entities/`)
- **Scope:** Durable actors, systems, services, client accounts, or repositories (e.g., `redis-cluster`, `pwc-account`, `gateway-supervisor`).
- **Required Sections:** Identity coordinates, operating environments, baseline SLAs, known failure modes, authoritative owners, and complete history of interactions.

### 2. Concept & Invariant Pages (`concepts/`)
- **Scope:** Timeless principles, mathematical governing equations, architectural laws, or pedagogical frameworks (e.g., `littles-law-queueing`, `epistemic-status-lattice`, `cognitive-load-pedagogy`).
- **Required Sections:** First-principles definition, algebraic equations with explicit units, physical/computational boundary conditions, and falsification criteria.

### 3. Diagnostic Reviews & Operational Blueprints (`diagnostics/`)
- **Scope:** Empirical assessments of specific events, transcripts, outages, or repositories (e.g., `outage-auth-deadlock-20261022`, `negotiation-titan-l1-pricing`).
- **Required Sections:** Operational context, empirical baseline metrics, Mermaid topology, Mathize structural causal model, inlined forensic evidence, and deterministic `IF-THEN` runbook.

### 4. Master Synthesis Workspaces (`synthesis/`)
- **Scope:** Macro-level strategic briefs, multi-quarter roadmap evaluations, or cross-domain meta-analyses aggregating 10+ atomic notes.
- **Required Sections:** Executive narrative, transcluded atomic cards, cross-source contradiction matrix, and holistic decision tree.

---

## 3. Cognitive Framing: How to Frame a Note for Enduring Comprehension

When an author or agent sits down to draft a wiki page, they must execute four cognitive framing steps before writing a single sentence:

### Step 1: Establish the Epistemic Stance
Ask: *"What is empirically measured vs what is logically deduced vs what is currently unknown?"*  
Do not begin with high-level conclusions. Frame the epistemic boundaries: state the sample size $n$, the time window, the telemetry sources, and the explicit blind spots (`[unknown]`).

### Step 2: Establish the First-Principles Baseline (Zero Assumptions)
Ask: *"If a senior engineer from another company read this 3 years from now, what baseline must be established so they understand why this matters?"*
- Define the normal operating state ($P99 \le 50\text{ ms}$, gross margin $\ge 45\%$, CPU $\le 30\%$).
- Define domain-specific acronyms and system boundaries.
- Explain the operational stakes (e.g., "A breach of this threshold triggers an immediate contractual SLA penalty of \$10,000/hr").

### Step 3: Map the Causal Network (Nodes & Edges)
Ask: *"What other systems or decisions does this event touch?"*
- Identify upstream prerequisites (`depends_on`).
- Identify downstream impacts (`implements`, `precedes`).
- Identify historical assumptions that this event disproves (`contradicts`).

### Step 4: Formulate the Visual & Mathematical Anchor
Ask: *"What is the invariant equation or topology that governs this system?"*
- Formulate the governing equation with explicit units.
- Design a clean Mermaid diagram showing how energy, data, or authority flows through the components.

---

## 4. The Universal Wiki Monograph Architecture

Every self-sustaining wiki page must adhere to the following standard template:

```markdown
# [Title / System / Incident] — Self-Sustaining Knowledge Monograph

**Node Identifier:** `wiki-[domain]-[slug]`  
**Page Type:** [Entity | Concept | Diagnostic Blueprint | Synthesis Workspace]  
**Last Verified Date:** [ISO Date]  
**Author / Steward:** [Human Author, Agent Harness]  
**Epistemic Baseline:** [Summary of empirical data sources, locators, and telemetry coverage]  

---

## 1. Abstract & Core Invariants (Executive Surface)
* 2-3 crisp, high-density sentences summarizing what this system/event is, the core friction, and the bottom-line operational verdict.
* High-Level Invariant Matrix:

| Invariant / Metric | Nominal Baseline | Observed Boundary | Epistemic Status | Operational Risk |
|---|---|---|---|---|
| [Metric Name] | [Target Value + Unit] | [Current Value + Unit] | `[observed]` | [Operational Impact] |

---

## 2. System Topology & Relational Mesh
```mermaid
graph TD
    A["Precursor System / Dependency [observed]"] --> B["Local Component Under Analysis [inferred]"]
    B --> C["Downstream Operational Impact [operational rule]"]
```

**Declared Better Notes Semantic Relations:**
- `depends_on`: `[[node-prerequisite-architecture]]` (Requires baseline subsystem online)
- `refines`: `[[concept-historical-baseline-v1]]` (Updates latency floor from 50ms to 32ms)
- `contradicts`: `[[hyp-unverified-vendor-claim]]` (Telemetry refutes vendor benchmark)
- `implements`: `[[runbook-production-stabilization]]` (Concrete operational runbook)

---

## 3. First-Principles Context & Conceptual Deconstruction
* Comprehensive explanation of the operational environment, core premises, and boundary constraints.
* Written so clearly that an external collaborator understands the context with zero unstated assumptions.
* Explains the underlying mechanisms without dumbing down the mathematical or architectural depth.

---

## 4. Mathematical Formalization & Causal Structural Model (Mathize)
### Variable Specification Schema
| Symbol | Variable Name | Data Type | Physical / Business Unit | Domain Support | Operational Meaning |
|---|---|---|---|---|---|
| $X_i$ | Input Parameter | Continuous | $\text{SI / Business Unit}$ | $[a, b]$ | Precise definition of parameter role |

### Governing Equations & Invariants
$$Y = f(X_1, X_2, \dots, X_k) \quad \text{[validated model]}$$

### Falsification Kill Conditions
- **Target Invariant:** [What must hold true]
- **Refutation Threshold:** [Exact quantitative value refuting the model]
- **Action Upon Refutation:** [Deterministic mitigation / rollback plan]

---

## 5. Inlined Forensic Deconstruction (Anti-Pointer Doctrine)
* Complete inlining of offending code blocks, configuration files, contract clauses, or raw telemetry logs.
* No external links that readers will skip—all critical substance is reproduced in place.
* Transcluded atomic cards (`![[qn-identifier#Section]]`) with visual annotations where required.

---

## 6. Visual Evidentiary Documentation (Image Doctrine)
* Native vector diagrams (Mermaid / SVG) for architectures, interaction sequences, and decision trees.
* If photographic or continuous sensor plots are included:
  - Relative asset path: `![Description](assets/filename.webp)`
  - Forensic caption stating what the image *proves*.
  - Bounding box / coordinate callouts directing the eye to the defect.
  - Mandatory **Text-Only Operational Fallback** summarizing the takeaway for terminal environments.

---

## 7. Operational Lessons & Refuted Assumptions
* Unvarnished assessment of what failed, false hypotheses eliminated by empirical data, and gaps remaining unmeasured (`[unknown]`).

---

## 8. Deterministic Operational Runbook & Verification Gates
* Unambiguous `IF-THEN` conditional execution logic.
* Targeted micro-drills isolating one variable at a time with automated pass/fail verification gates.
```
