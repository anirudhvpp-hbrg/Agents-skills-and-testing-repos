# Survey: seven second-brain repos (read 2026-10-19)

Cloned and read, not summarised from READMEs.

| Repo | Size | What it actually is |
|---|---|---|
| `open-second-brain` (itechmeat) | 3,968 files, 41 MB TS | Memory layer over an Obsidian vault: MCP servers, lifecycle hooks, `o2b` CLI, and a deterministic nightly `dream` pass (no LLM) that turns repeated signals into preferences with counters, promotes at a threshold, retires stale chains (`CHAIN_DECAY_STALE_DAYS = 7`), with per-change receipts and safeguards that can abort on timeout. |
| `obsidian-second-brain` (eugeniughelbur) | 374 files | 8 agents, 48 slash commands, hooks, and adapters for Claude Code, Codex, Gemini, OpenCode, Hermes, Pi, Grok. Commands worth stealing: `/obsidian-retrieval-eval`, `/obsidian-health`, `/obsidian-distill`, `/obsidian-graduate`, `/obsidian-panel`, `/obsidian-reconcile`. |
| `second-brain-os` (undefined-ui) | 329 files, mostly docs | A written argument, not a product: **wiki beats RAG** because ingest-time work accumulates, contradictions become visible on a page, answers carry checkable sources, and there is no index to drift. Cost: expensive ingest. |
| `COG-second-brain` (huytieu) | 303 files, 36 skills | Cognition + Obsidian + Git. Layered vault (01-daily → 02-personal → 03-professional → 05-knowledge), an explicit evolution cycle (daily capture → weekly pattern analysis → monthly synthesis), and the same skills shipped for `.claude`, `.agents`, `.gemini`, `.kiro`. |
| `second-brain-skills` (coleam00) | 97 files | Six Claude Code skills with explicit TRIGGERS blocks and progressive disclosure — a lean SKILL.md and heavy material in supporting files. |
| `second-brain-ai-assistant-course` (decodingai) | 201 files | The RAG course mined earlier: quality-gated ETL, token chunking with 15% overlap, contextual chunk summarisation, hybrid and parent-document retrievers, eval + Opik tracing. |
| `awesome-second-brain` (aristoapp) | 107 files | A capability taxonomy, not code: activation evidence, agent access, auto-organisation, data capture, deployment control, dreaming/consolidation, privacy control, retrieval/grounding, setup ops, team boundaries, UI inspection. Use it as an audit list. |

## Pattern → status in this brain

| Pattern | Source | Status here |
|---|---|---|
| Maintenance loop (dedupe, promote, retire) | open-second-brain, awesome, COG | **built 2026-10-19**: `plugins/mitra/consolidate.py` |
| Retrieval eval as a runnable check | obsidian `/obsidian-retrieval-eval` | **built 2026-10-18**: 60 topical + 54 verbatim queries, hit@1/@5/MRR |
| Wiki pages over chunks | second-brain-os | **missing** — biggest conceptual gap; the graph is data, not pages |
| Health scan with severity + contradictions | obsidian `/obsidian-health` | **partial** — dead refs reported; no contradiction detection |
| Provenance-preserving distillation | obsidian `/obsidian-distill` | **partial** — file refs, no block anchors |
| Skills with explicit triggers + progressive disclosure | second-brain-skills, COG | **partial** — descriptions only, no trigger phrases; bodies too long |
| Lifecycle hooks (session start / post-act / turn end) | open-second-brain, obsidian | **partial** — cron, no event hooks |
| MCP surface for memory | open-second-brain, obsidian | **equivalent** — plugin tools, no MCP server |
| Multi-harness adapters | COG, obsidian, open-second-brain | **partial** — shared skills dir, no adapter layer |
| Guarded mutation (abort, receipts, checkpoints) | open-second-brain | **partial** — supersession is auditable, nothing else is |
| Idea → project graduation | obsidian `/obsidian-graduate` | **missing**, low value for Anirudh |

## Findings from running the consolidation pass on this brain

- 69,592 active memories; **23,932 (34%) point at files that no longer exist** — the corpus rotted when the archive was reorganised. A migration problem, not a consolidation one.
- 75 duplicate groups / 80 rows among curated classes, superseded with `superseded_by` recorded.
- **0 promotable claims** in curated classes after noise filtering; the only ≥3 clusters were JSON fragments from a workshop dataset. Repetition in this brain lives in the atomic layer (62,577 rows), which the pass skips because pairwise clustering there is O(n²).
- Lesson: promotion without a shape filter enshrines debris. Require a claim-shaped body and a curated class.
