# Dropbox inventory: agents, skills, rules, guardrails, session history

Searched 2026-10-28 via the Dropbox connector (read-only). Account root namespace 2260546720.
Coverage: top-level listing, `MITRA Memory/` (listing + Index docs + rules), `Skills and Repo/` (listing), `LLMS History/` (listing). **Not read:** session transcript bodies, zip contents, `state/*.db`, any secret store. Counts below are quoted from `MITRA Memory/Index/00-MASTER-INDEX.md` (generated 2026-10-12), not re-counted by me.

## 1. What the system is
**MITRA**: a personal agent harness plus persistent memory, run on OMP (`~/.omp/agent`) with Hermes/Codex/ChatGPT/Grok/Antigravity history archived alongside. Dropbox is the durable store; local state is capped at 500 MB.

| Area | Where | Notes |
|---|---|---|
| Agents (16 live) | `MITRA Memory/Index/01-AGENTS.md` | acharya, AppDesigner, auditor, drona, DSteward, igris, ita, merged-architect, merged-qualitygate, note-taker, psynth, researcher, self-evolution-operator, thresher, vajra, vishwakarma. 103 archived names (reviewers, build-resolvers, tdd-guide, security-reviewer, sheldon, silent-failure-hunter, judge, ...) |
| Skills | `Index/02-SKILLS.md`, `MITRA Memory/managed-skills/` | 391 live, 6 managed, 1,548 archive skill files. Managed set includes `verify-readonly-agent-artifact-claims`, `prove-sensor-fires-before-trusting-green`, `verify-shared-enums-by-execution`, `revision-constraint-ledger`, `rendered-legibility-gate` |
| Rules / guardrails | `MITRA Memory/rules/` (10 files) | agents, coding-style, git-workflow, hooks, local-state-ceiling, output-protocol, patterns, performance, security, testing |
| Law | `MITRA Memory/mitra/` (canonical), `1. MITRA/law/` | AGENTS, MEMORY (1,413 lines), SOUL (hard lines), ROOT_OF_TRUST, OUTPUT_PROTOCOL, MEMORY_PROTOCOL, EVOLUTION_PROTOCOL, SUPER_LEARNER_CORE, CAPABILITY, LEDGER |
| Constitution (Phase 0, new) | `MITRA Memory/system/constitution/` | invariants, permissions, privacy, evolution-policy, destructive-actions. `self_modification_enabled: false` |
| Memory | `MEMORY_SYSTEM.yaml`, `ARCHITECTURE_SPEC.md` (3,411 lines) | files are truth, DBs are projections. 1,991 atoms, 1,978 heuristics, 59 concepts; `mnemopi.db` |
| Instincts | `MITRA Memory/instincts/` | personal / inherited / evolved + observations.jsonl |
| Governance mechanisms | per `Index/06-LAW-AND-GOVERNANCE.md` | mutation log, quarantine, checkpoints, law hashes, memory-integrity, context budget, `tests/test_mitra.py` |
| Skills/repos library | `Skills and Repo/` | Evals and Verification (lm-evaluation-harness, frontier-evals, simple-evals, verifiers, kani, dafny, mockk, masvs, human-eval, ...), Agentic Harness, Cybersec, Memory and Second Brain, Coding Capabilities, etc. (zips, not opened) |
| DB hygiene agent | `0. DBagent/` | PRUNING-LEDGER.csv, ledger.jsonl, prune-*.json, two incident-*-critical.md (not opened) |

## 2. Guardrails worth reusing (read in full)
From `rules/testing.md`, `rules/agents.md`, `rules/security.md`:
- **Independent Oracle**: a check built from the assumption under test proves nothing.
- **No-Narrowing**: never mask failing tests (`--deselect`, `-k`, skip/xfail, weakened assertions).
- **Anti-Thrashing**: run each normalized check once per unchanged code window.
- **Silence is not success**: watchers must match failure signatures, not only success markers.
- **A builder never grades its own work**; reviewer runs as a *different* agent.
- **Cross-session permission laundering firewall**: never route a denied task through a peer/subagent.
- **Durable state before review**: write and commit the deliverable before invoking a reviewer.
- **Tie-break reconciliation**: when tool output contradicts an advisor, surface it; do not switch silently.
- **Coverage or skip, never silent**; missing scanner is not clean. **Secrets are radioactive**: location and kind only.
- **Harvested-string injection firewall**; key-scoped secret reads; history sweep for secrets.
- **Read-target scoping**: a "read the project" grant does not cover `~/.aws`, `~/.ssh`, secret stores.

## 3. Session history: what exists and where
Claude Code sessions (account list, this connector): AEGIS testing (this one); "Mitra Harness gateway disconnections" (recently read 93 Hermes sessions, 705 messages, and flagged plaintext secrets in a Dropbox archive); two "Appdata space cleanup"; "HHI"; four "MITRA v4.0 cross-platform harness"; "Agents.md and memory.md for OmyPy OMP"; "Agent count"; "MCP Microsoft solution structure analysis"; "Clade code fleet and Monarch shadows as multi-agent systems"; "Monarch fact-checker capabilities"; "Build document to markdown converter web app".

Dropbox archives of other LLM sessions:
- `MITRA Memory/sessions/`: 147 OMP sessions (57 HTML exports) with `manifest.jsonl`, `provenance.jsonl`, `SESSIONS-INDEX.md`, per-session markdown.
- `LLMS History/`: Hermes Sessions, Codex Sessions, Codex Skills, Chatgpt, grok, antigravity / Anirudh Antigravity, MonarchHermes, Monarch Harness, Memory OS, memory, m365-mcp, mcp-twinmind, EB_TwinMind_MCP, Core Skills Capabilities and Meta, Builds.
- `MITRA Memory/OMP Sessions/`, `Hermes Sessions` under `MITRA-backup-20260930/` (large `FULL-RECONSTRUCTION.md` files, 0.5 to 0.7 MB each).
- Live sessions are not synced: `~/.omp/agent/sessions/<cwd-slug>/` on the workstation.

## 4. "LORR"
No Dropbox hit for "LORR". Likely candidates:
- **LoRA**: `MITRA/mitra-core-model/MITRA-Core-Model-Architecture-Report.md`, `mitra-finetune/00_METHOD.md`, and an OMP session "Design MITRA-core LoRA behaviour adapter" (a behaviour adapter fine-tune of MITRA's rules into model weights).
- **LIRUD** (not LoRA): `LIRUD-PwC-Adobe-ATS-Agentic-Testing-Platform-20261013.md`, a learning-requirements document for an *Agentic Testing Platform* engagement. Directly relevant to AEGIS (use cases: self-correcting defect-vs-spec triage loop, multi-locale autonomous verification, NL operator console).
- **RULES.md** (58 KB) in `mitra-rulebook/` and copied into several apps (`mitrareq`, `mitraft`): a candidate "rulebook" if LORR meant a rules registry.
Please confirm which one you meant.

## 5. Issues found (OBSERVED in index docs, not re-verified)
- **Copy drift**: `AGENTS.md` has 3 copies with 3 contents; `vishwakarma` differs between authoring and loaded trees (`Index/06`).
- **Plaintext secrets** reported in a Dropbox archive by a prior session, and `state/*.db` holds credentials (per Index README). Not read here. Recommend scan with value-less reporting and rotation.
- **Duplication**: MEMORY.md exists in 8+ locations; 6 sync-conflict artifacts; 7,933 empty dirs in bulk trees.
- **Phase 0**: constitution/policies exist but `memoryd`, ingestion, retrieval and evaluation are not built; nothing in the new tree runs.
