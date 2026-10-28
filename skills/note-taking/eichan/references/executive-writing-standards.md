# Executive Writing Standards: Writing Prose Like a Human for Agents

Adapted from top-tier communication practices (McKinsey, BCG, Harvard) and empirical anti-AI writing frameworks (`write-like-a-human`, `writing-prose-like-a-human-for-agents`).

---

## 1. Core Operating Philosophy

Large language models regress to the statistical mean: they replace specifics with generic buzzwords, inflate significance with corporate clichés, smooth over human friction, and default to the rule of three. Readers immediately sense this flatness and stop trusting the substance.

Human executive writing is **specific, uneven, and grounded in concrete reality**. A human says "The server crashed because an unindexed query locked the database for 4 minutes" where an AI says "The infrastructure experienced temporary operational instability, highlighting the critical importance of robust observability paradigms."

---

## 2. The Five Rules of Human-Grade Technical Prose

### 1. Be Specific, Not Significant
State facts plainly without editorializing their importance. Cut words that inflate:
* Avoid: *pivotal, crucial, vital, key (adjective), testament to, watershed moment, indelible mark, deeply rooted, enduring legacy, broader movement, evolving landscape, tapestry, groundbreaking.*
* Let the numbers and facts carry their own weight. Tell the reader what happened, not how historic it was.

### 2. Use Plain, Active Verbs
Write "is", "has", "shows", "validates" instead of "serves as", "stands as", "represents", "showcases", "features", "boasts".
* Find the active verb hiding inside the noun phrase:
  - Weak: *"The module serves as a validation mechanism for incoming payloads."*
  - Strong: *"The module validates incoming payloads."*

### 3. End Sentences at the Fact
Do not append participial commentary—those trailing "-ing" clauses that editorialize after the main statement:
* Cut phrases like: *"highlighting its importance"*, *"reflecting broader trends"*, *"underscoring the significance"*, *"ensuring continued relevance"*, *"solidifying its position as"*.
* State the fact and stop.
  - Weak: *"The client reduced live instruction from 135 to 64 hours, underscoring their commitment to lean adult learning paradigms."*
  - Strong: *"The client reduced live instruction from 135 to 64 hours."*

### 4. Vary Sentence Rhythm & Tell the Narrative
* Real technical events and client interactions are stories. Mix short, blunt sentences with longer explanatory ones.
* Avoid defaulting to the rule of three. Two points or four points are fine; one is fine.
* Do not open consecutive sentences with "Additionally," "Furthermore," "Moreover," or "In conclusion."
* Use prose paragraphs for explanations. Use bullet points only for actual lists, and tables only for multi-dimensional data.

### 5. Earn Every Adjective
* Cut decorative adjectives: *vibrant, rich, profound, intricate, seamless, robust, comprehensive, multifaceted, dynamic*.
* The test: Does the adjective tell the reader something they couldn't infer from the noun? "A 4-core VM" is informative. "A robust VM" is fluff.

### 6. The Zero-Assumption Grounding Rule (Self-Explanatory Rigor)
* Write so that any competent engineer, executive, or future agent instance can understand the full context, background, and connectivity between nodes without needing oral history or unstated premises.
* **Explain without dumbing down:** Never omit foundational premises, baseline operating metrics, or domain-specific constraints. State them clearly in explicit terms.
* When introducing an internal service name, system component, or contract term, define its operational role on first mention.

### 7. The Anti-Pointer Doctrine (Complete Depth over Deferred Links)
* Never write a bare citation, footnote, or external hyperlink expecting the reader to navigate away and do the research.
* **Extract and inline the core substance:** If a model, equation, configuration block, or contract clause is relevant to the diagnosis, write it out directly in the note.
* Pointers may route to long-term archives, but the note itself must contain all critical knowledge required to execute the operational runbook.

---

## 3. Vocabulary Watchlist

| AI Cliché / Inflated Term | Executive / Human Replacement |
|---|---|
| delve into | examine, look at, inspect, review |
| intricate / multifaceted | complex, detailed, specific |
| testament to | evidence of, shows, proves |
| pivotal / crucial / vital | important, required, (or cut) |
| interplay | interaction, relationship |
| foster / bolster | support, build, encourage |
| underscore / showcase | show, stress, demonstrate, has |
| align with | match, agree with, fit |
| landscape / tapestry | environment, market, system, codebase |
| seamless | smooth, integrated, direct |
| unvarnished audit | honest assessment, what went wrong |
| 100% deterministic | repeatable, predictable, verified |

---

## 4. Persona & Tone Guardrails

1. **Zero Persona Watermarks:** Never write "Observer: [Name]" or refer to yourself as "the assistant", "the agent", or "the engine" in third person. Write naturally in first or second person (*"we found"*, *"you should run"*, *"I verified"*).
2. **Zero Pseudo-Scientific Scaffolding:** Drop arbitrary headers like "Deconstructed Taxonomy", "Variance Elimination Micro-Drills", and "Causal Root Trace" when plain, descriptive headings (*"Why the Web Dashboard Failed"*, *"The Process Restart Deadlock"*) communicate the story faster and better.
3. **Mermaid Integration:** Use `graph TD` for architectures, `sequenceDiagram` for multi-actor protocols, and `flowchart TD` for gated runbooks. Diagrams must be readable on mobile and desktop without horizontal scroll blowouts.
