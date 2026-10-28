---
name: training-quality-analysis
version: 1.0.0
description: "Use when grading training sessions against a rubric."
author: Hermes Agent
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [training, education, analysis, transcripts, comparative]
---

_Upstream metadata: activation: semantic_


# Training Quality Analysis

_Upstream description: Multi-source comparative analysis of training/educational sessions from transcripts. Evaluates mentor effectiveness, session structure, learner engagement, practical outcomes, technical execution, and communication quality against a defined rubric. Produces comparative scoring, evidence-backed strengths/weaknesses, and actionable recommendations. A domain-specific application of the Monarch evaluator mesh. activation: semantic tags: [training, education, analysis, transcripts, comparative, monarch]_

A domain-specific application of the Monarch evaluator mesh for assessing training/educational programs from transcripts. Emerged from a 15-transcript, 2-batch analysis of a Claude Code engineering program (AI University, May–June 2026).

## When to use

- User asks you to evaluate or compare training sessions, batches, or programs from transcripts
- You need to assess mentor/instructor effectiveness across multiple dimensions
- Analyzing educational or training content against a quality rubric
- Multiple session recordings need structured comparison
- QA review of a training program being delivered or being designed

## Method

### Step 1 — Understand the task
Determine:
- Number of sessions/batches to analyze
- Available transcript files (docx, txt, or other)
- Level of detail required (summary vs deep analysis)
- Comparative vs absolute assessment
- Audience for the analysis (internal QA, client-facing, mentor improvement)

### Step 2 — Define the rubric
Select dimensions and assign weights. **Standard dimensions for coding/technical training:**

| Dimension | Default weight | What it measures |
|---|---|---|
| Content Depth & Accuracy | 20% | Subject mastery, conceptual scaffolding, industry relevance |
| Session Structure & Pacing | 15% | Agenda clarity, theory/practice ratio, time management |
| Learner Engagement | 20% | Participation breadth & depth, Q&A quality, active learning |
| Practical / Hands-On Effectiveness | 25% | Real applications built, code written, outcomes produced |
| Technical Execution | 10% | Infrastructure reliability, issue resolution, fallback plans |
| Communication Quality | 10% | Clarity, precision, conciseness, professional polish |

**Adjust weights per program type:**
- Coding-intensive → boost Practical to 30%, drop Structure to 10%
- Leadership/soft-skills → boost Engagement & Communication, drop Practical
- Certification prep → boost Content Depth to 30%

### Step 3 — Process transcripts in parallel
For each session, spawn a `delegate_task` subagent loaded with:
- **The full transcript file path** (give exact absolute path)
- **A structured analysis template** to fill (see `references/analysis-template.md`)
- **The defined rubric dimensions**
- **Context:** the program name, mentor name, date, duration

**Critical:** Include the FULL rubric and template in the goal — subagents have zero knowledge of your conversation context.

Each subagent reads the FULL transcript and returns:
- Session structure breakdown (phases with time allocations)
- Teaching approach analysis
- Learner engagement assessment (active participants named, Q&A quality, disengagement signals)
- Practical element evaluation (what was built, success rate per learner, technical blockers)
- Communication quality assessment
- Strengths with exact line/timestamp references and quoted evidence
- Weaknesses with exact line/timestamp references and quoted evidence
- Overall rating (1–5 scale available per rubric dimension) with justification

### Step 4 — Synthesize comparative analysis
After all parallel analyses return:

1. **Grade each session** on each rubric dimension (1–10 scale)
2. **Compute weighted totals** per batch/program
3. **Identify cross-session patterns** — recurring strengths, systemic weaknesses, improvement trajectory over time
4. **Produce comparative table** — batches as rows × dimensions as columns
5. **Extract actionable recommendations** — per-mentor and per-program
6. **Final verdict** — which batch/program performed better, and why

### Step 5 — Validate the analysis
- Cross-check every material claim against its quoted timestamp
- Ensure ratings are consistently calibrated across sessions (same scale, same standards)
- Verify no loaded skill was contradicted by the findings
- Flag assumptions about missing context (e.g., if sessions had different objectives that weren't stated)
- Distinguish infrastructure/setup failures from teaching quality failures

## Output format

1. **Lead with the conclusion** — the comparative verdict, not the methodology
2. **Rubric and weight justification** — why these dimensions, why these weights
3. **Scoring table** — batches × dimensions, weighted totals highlighted
4. **Individual session summaries** — one paragraph each, enough to stand alone
5. **Cross-session patterns** — what went well, what didn't
6. **Systemic issues** (infrastructure, platform, prerequisite gaps)
7. **Per-mentor improvement recommendations** — specific, actionable, ranked
8. **Final verdict** — clear comparison with reasoning

## Evidence discipline (strict)
Every material assertion about a session is tagged with its evidence class:

| Tag | Meaning | Example |
|---|---|---|
| **[Q]** | Direct quote from transcript | Mentor said "..." at line N |
| **[O]** | Observed behavior | Mentor screen-share failed 8× |
| **[I]** | Inference or interpretation | Learners may have been overwhelmed |
| **[P]** | Pattern across sessions | Attendance declined from S1 to S5 |

A material claim resting only on **[I]** presented as fact is a defect. Mark it conditional.

## Pitfalls
- **Do not compare sessions with fundamentally different objectives** — a hands-on lab session and a theory lecture need different rubrics
- **Do not let technical failures dominate the score of content quality** — separate infrastructure reliability from teaching quality in the analysis
- **Do not invent evidence** — every strength/weakness needs a quote, timestamp, or line reference
- **Do not smooth contradictions** — if one session shows high engagement and another shows none, preserve both and note the variance
- **Do not reuse a rubric unadjusted** across fundamentally different program types
- **Do not assume all learners are equally capable** — differentiate between "mentor didn't engage well" and "learners were disengaged by nature"
- **When using delegate_task, include the full rubric + template in every subagent goal** — they have zero context of your conversation

## Related skills
- `thresher` agent (`40 MITRA/40 Agents/thresher/AGENT.md`) — reduce each transcript before feeding it to a
  subagent; a 15-transcript job otherwise floods the context
- `vajra` agent (`40 MITRA/40 Agents/vajra/AGENT.md`) — turn the finished analysis into client-ready writing
- `client-deck-review` — use instead when the artefact being judged is a deck or proposal, not a delivered
  session

## References
- `references/rubric-dimensions.md` — detailed definitions for each rubric dimension with scoring anchor points
- `references/analysis-template.md` — structured template for per-session subagent analysis (paste this into every delegate_task goal)
