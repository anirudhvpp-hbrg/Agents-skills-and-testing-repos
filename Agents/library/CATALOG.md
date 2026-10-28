# Catalog: agents, skills, plugins, rules and guardrails related to AEGIS

Collected 2026-10-28 from the Dropbox connector (read-only), the Claude user skills installed in this environment, and the plugin skills listed in this session. **Read depth** says how much I actually read: *full* (the whole file), *partial* (the header and main stages), *index* (name and description from an index or listing only). Counts come from `MITRA Memory/Index/*.md` (generated 2026-10-12) and listings, not from my own recount unless stated.

## 1. Rules and law (Dropbox, MITRA)

| Item | Where | Read | In this repo |
|---|---|---|---|
| testing.md | `MITRA Memory/rules/` | full | G01 to G06 |
| agents.md | same | full | G07 to G12 |
| security.md | same | full | G13 to G19 |
| output-protocol.md | same | full | G20, G21 (its house-style and vocabulary bans are not adopted) |
| coding-style, git-workflow, hooks, patterns, performance, local-state-ceiling | same | index | not adopted: general engineering style, outside testing |
| Law (AGENTS, MEMORY, SOUL, ROOT_OF_TRUST, EVOLUTION_PROTOCOL, ...) | `MITRA Memory/mitra/` | index | referenced only; MEMORY.md is 1,413 lines and was not read in full |
| Constitution (invariants, permissions, privacy, evolution-policy, destructive-actions) | `MITRA Memory/system/constitution/` | index | `self_modification_enabled: false` matches AEGIS K5 and K10 |
| Local app standard v1.3 (rule IDs TST-03 mutation-check tests, TST-04 no `or True`, TST-05 test the installed artifact, TST-06 property tests, TST-09 decide whether test or code is wrong) | `1. My Applicaitons/.../mitra-rulebook/` | partial | TST rules map to AEGIS §5 and §8; not copied |

## 2. Live agents (16) in MITRA

| Agent | Purpose (from the index) | Read | Relevance to AEGIS |
|---|---|---|---|
| merged-qualitygate | Single quality gate: PASS / CONDITIONAL / REVISE / FAIL | full | high: `agents/quality-gate.md` |
| ita | Idea-to-Artifact executor with Task Contract and done-when tests | full | high: `agents/idea-to-artifact.md` |
| self-evolution-operator | Session evidence to audited encodes | full | high: `agents/self-evolution-operator.md` |
| auditor | Independent systems audit and pruning | index | high; not read, 980 lines. Candidate next read |
| thresher | Fidelity-preserving context reduction | index | medium |
| researcher | Bounded web research with provenance | index | medium |
| psynth | Reasoning templates from traces | index | low |
| vishwakarma | Capability forensics; copies diverge between trees | index | medium; the divergence is a known drift defect |
| acharya, AppDesigner, drona, DSteward, igris, note-taker, vajra | performance interventions, local apps, program design, file stewardship, judgment twin, note distillation, voice | index | low for testing |

Archive (not loaded): 103 unique names, 510 files. Testing-relevant names: tdd-guide, e2e-runner, silent-failure-hunter, pr-test-analyzer, code-reviewer and per-language reviewers, security-reviewer, build-error-resolvers, judge, sheldon (adversarial witness), agent-evaluator, agent-sdk-verifier-py/ts, plugin-validator, skill-reviewer, quality-assurance, harness-optimizer, loop-operator, observer, gan-generator/evaluator/planner. **Read: index only.** The `silent-failure-hunter` and `sheldon` definitions are the most useful ones to read next.

## 3. Managed skills (MITRA, 62 folders or files listed)

Read in full and carded in `skills/`: prove-sensor-fires-before-trusting-green, zero-noise-sensor-design, verify-shared-enums-by-execution, verify-readonly-agent-artifact-claims, revision-constraint-ledger, rendered-legibility-gate, subagent-report-sizing.

Listed, not read (index): analyze, architecture, brand-review, browser-harness-vs-page-triage, call-prep, campaign-plan, client-brief-authoritative-framing, cognitive-fit-deliverable-refinement, competitive-brief, competitive-intelligence, content-creation, context7-docs, customer-research, daily-briefing, data-visualization, draft-content, draft-outreach, draft-response, forecast, graceful-degrade-optional-native-extension, html-to-editable-pptx-dual-render, incident-response, kb-article, knowledge-synthesis, locate-meeting-source-in-large-tree, performance-report, pipeline-review, process-doc, process-optimization, product-brainstorming, python-mcp-server-omp-windows, reparse-junction-workspace-cutover, research-synthesis, review-contract, risk-assessment, roadmap-update, runbook, search, search-strategy, source-management, sql-queries, stakeholder-update, status-report, synthesize-research, system-design, task-management, tech-debt, ui-ux-pro-max, universal-encoder, user-research, validate-data, vendor-check, write-spec, account-research, zz-sensor-probe-temp (a temporary probe folder).

Wider library: 391 live skills and 1,548 archived skill files per `Index/02-SKILLS.md`; `Skills and Repo/` holds eval and verification repositories as zips (lm-evaluation-harness, frontier-evals, simple-evals, verifiers, kani, dafny, mockk, masvs, human-eval) that I did not open.

## 4. Claude user skills (installed here, 45)

Read and carded: fact-verifier, rater, interrogator, improvement-agent, always-on-quality-gate (partial: header, stages and gates), learn (tutoring mode; not adopted, see `dropbox-inventory.md` §12).

Present, not read (name only): algorithmic-art, apdesigner, apskillbuilder, brand-guidelines, built-in-browser, canvas-design, chrome-browser, computer-use, consulting-narrative, content-research-writer, deep-research, doc-coauthoring, docs, docx, enterprise-learning-os, file-reading, google-workspace, import-memory, intaglio, internal-comms, learningdesigner, mcp-builder, meetingnoter, morning, pdf, pptx, programme-architect, prompt-architect, skill-creator, slack-gif-creator, solution-design, tactical-intellect-style, theme-factory, trellis-multi-context-color, upgradesign, web-artifacts-builder, write-like-a-human, writing-quality, xlsx. Of these, `apskillbuilder` (audit mode for SKILL.md files), `computer-use`, `built-in-browser` and `chrome-browser` look useful for testing and are the next candidates.

## 5. Plugin and built-in skills available in this session (name and description only)

Testing and review: `engineering:testing-strategy`, `engineering:code-review`, `engineering:debug`, `engineering:incident-response`, `engineering:deploy-checklist`, `code-review`, `security-review`, `simplify`, `data:validate-data`, `data:statistical-analysis`, `design:accessibility-review`, `finance:sox-testing`, `finance:audit-support`, `legal:compliance-check`, `operations:risk-assessment`, `operations:runbook`. None was opened; the descriptions suggest overlap with AEGIS §5 domains, and they could be invoked as helpers where installed.

## 6. Not reachable

Two Claude sessions that refuse reads from this device (trusted-device restriction), the "Agent count" session (no readable events), the Hermes, Codex and OMP session archives beyond what `dropbox-inventory.md` records, and the MCP servers that failed to connect in this session (bio-research, brand-voice, engineering, marketing and others, mostly proxy 403s).

## 7. What changed in the repository because of this catalog

- `library/rules/guardrails.json` and `GUARDRAILS.md`: 40 guardrails with sources.
- `library/agents/` (8 cards) and `library/skills/` (7 cards).
- `aegis/tools/guardrails.py` (18 distinct checks backing 20 guardrails); `aegis/tests/test_guardrails.py`.
- `aegis/AEGIS.md` v1.2 §15, and `spec_lint.py` now fails if the spec cites a guardrail the registry lacks.
