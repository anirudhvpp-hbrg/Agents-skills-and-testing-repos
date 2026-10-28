# Dropbox inventory: agents, skills, rules, guardrails, session history

Searched 2026-10-28 via the Dropbox connector (read-only). Account root namespace 2260546720.
Coverage: top-level listing, `MITRA Memory/` (listing + Index docs + rules), `Skills and Repo/` (listing), `LLMS History/` (listing). **Not read:** Hermes/Codex/OMP transcript bodies (listed and indexed only), zip contents, `state/*.db`, any secret store, and the two Claude sessions that refuse reads from here. Counts below are quoted from `MITRA Memory/Index/00-MASTER-INDEX.md` (generated 2026-10-12), not re-counted by me.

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

## 4. "LORR": read, and what it most likely is
No Dropbox file or folder is named LORR. Closest matches, all now read:

**LoRA adapters** (`MITRA/mitra-core-model/MITRA-Core-Model-Architecture-Report.md`, `mitra-finetune/00_METHOD.md`): the design for turning MITRA's rules into model weights.
- Placement rule: *"A behaviour is promoted into weights only after it has proven stable in runtime form. The runtime form stays the source of truth; the adapter is a compiled cache of it."*
- Weights learn *how to act, verify, learn, repair*; stores hold *what was learned*; an independent gate decides what may change. Facts are excluded from weights (LoRA fact-learning cost 71% of NaturalQuestions F1 in the cited study).
- Five expert adapters E1 to E5 (execution, cognition, economy, pattern, divergent) on Ornith-1.5-9B, trained after a 15-stage pipeline (S0 to S14) with a hash-chained log. Stage gates include a sealed hidden eval suite, a judge from a *different model family* ("never let a model grade its own output"), tool-verified data, a replay set to prevent regressions, and **operator-only promote/rollback**.
- Metrics gates include: thinking-only stop rate < 5%, tool-call errors <= 4%, claims contradicted by tool output = 0, operator correction rate < 10%.
- Status: a method and design. I saw no evidence in what I read that an adapter was trained or promoted.

**Rulebook** (`1. My Applicaitons/.../mitra-rulebook/MITRA_LOCAL_APP_STANDARD.md`, also shipped as `RULES.md` inside mitrareq, mitraft and model-lab): v1.3 standard with rule IDs per area (SHP, CTX, INS, UPD, VER, SEC, ENG, MOD, SIM, UI, WIN, TST, LOG, DEL, MKT) and MUST/SHOULD/MAY levels. Its **TST** rules map almost one-to-one onto AEGIS:
- TST-03 mutation-check the tests; TST-04 tests assert their own preconditions (no `or True`); TST-05 test the installed artifact, not the source tree; TST-06 monotonic/property tests; TST-09 decide whether the test or the code is wrong, log real bugs.
- UI gates G01 to G08 are themselves mutation-tested ("break the page and the right gate must fail").

**LIRUD** is a different document: `LIRUD-PwC-Adobe-ATS-Agentic-Testing-Platform-20261013.md`, a 22-section requirements record for an *agentic testing platform* training engagement, using `[FACT]/[INFERENCE]/[UNSTATED]/[CONTRADICTION]` evidence tags (close to AEGIS's labels).

If you meant something else by LORR (a product, a ledger, a rules registry), tell me and I will go there.

## 4b. Which previous sessions are read in which conversation
OBSERVED from the Claude Code session list, the one session whose transcript I could read, and the Dropbox index docs.

| Where | What it reads or holds | Evidence |
|---|---|---|
| "Mitra Harness gateway disconnections" (session ...wkpte9wkJn) | Read the "Self-directed learner" session and **93 Hermes sessions (705 messages)**; large archives, other ChatGPT notes and most of the architecture doc left unread; flagged plaintext secrets in a Dropbox archive | Only its status summary; **transcript read refused**: the session accepts requests only from your trusted devices |
| "Appdata space cleanup" (two sessions) | Local-state cleanup of `MITRA-local-state` (500 MB ceiling); one waits on your approval to pack subfolders | Summary only; transcript read refused (same restriction) on the live one |
| "MITRA v4.0 cross-platform harness" (4 sessions, 14 to 16 Oct) | Last one read: round-4/5 test hardening of mitra4; mutation catch rate 71.5% vs 85% target; 7 agents' round-5 tests saved in `MITRA-v4-development/round5-wip/` but not merged | Tail of transcript, read |
| "Agents.md and memory.md for OmyPy OMP" | Builds AGENTS.md / MEMORY.md for OMP | Title only |
| "Clade code fleet and Monarch shadows", "Monarch fact-checker capabilities", "Agent count", "MCP Microsoft solution structure analysis" | Multi-agent and MCP analyses; one needs a download moved to `AI_Architecture_OS\1. Conversation History\` | Titles and summaries only |
| Dropbox `MITRA Memory/sessions/` | 147 OMP sessions with per-session markdown, `manifest.jsonl` (sha256), `provenance.jsonl`, `SESSIONS-INDEX.md`. Live sessions are never synced (`~/.omp/agent/sessions/<cwd-slug>/`) | README and index read |
| Dropbox `LLMS History/Hermes Sessions/` | `FULL-RECONSTRUCTION.md` per session (0.1 to 2.5 MB), `.raw.jsonl`, `.captured` markers | Listing read (paginated, >40 entries) |
| Dropbox `LLMS History/Codex Sessions/` | One ~2.5 KB markdown per session, dated 27 Aug to 25 Sep: repeated "morning brief", "review recent email and calendar activity", PwC solutioning and agentic-AI drafts | Listing read (paginated) |
| Also present, not opened | ChatGPT, grok, antigravity, Anirudh Antigravity, MonarchHermes, Monarch Harness, Memory OS, Ani Monarch, m365-mcp, mcp-twinmind | Listing only |
| `state/history.db` | 32 OMP session titles incl. "Design MITRA-core LoRA behaviour adapter" and "Fine-tune model: storage access and data needs" | `Index/09` |

Two memory layers also *consume* sessions: `instincts/observations.jsonl` (empty, 0 bytes, as of 2026-10-05) and the fine-tune pipeline stage S4, which parses session JSONL into labelled episodes (episodes ending at exactly 32,768 tokens are tagged as a serving artifact, not a model failure).

## 4c. DBagent incident reports (read)
`0. DBagent/incident-20261020T040401` and `...T153819`: a sync-hygiene agent reporting on the Dropbox root. Critical: 480 to 488 live SQLite `-wal/-shm` files inside the sync root; 483k files (target < 300k); 124 `.git` directories; 22 conflicted copies (incl. `mnemopi` db); 36 `.jsonl` files over 100 MB; ~2,200 to 2,600 `node_modules/.venv/build` dirs. Its operations are report-only for databases and git ("do not move a WAL under a running reader"), and it does act on `prune_pycache`, `prune_temp` and `quarantine_conflict` with a ledger (`PRUNING-LEDGER.csv`, `ledger.jsonl`). This is a working example of a guardrailed agent: report-only on risky classes, logged action on safe ones.

## 5. Issues found (OBSERVED in index docs, not re-verified)
- **Copy drift**: `AGENTS.md` has 3 copies with 3 contents; `vishwakarma` differs between authoring and loaded trees (`Index/06`).
- **Plaintext secrets** reported in a Dropbox archive by a prior session, and `state/*.db` holds credentials (per Index README). Not read here. Recommend scan with value-less reporting and rotation.
- **Duplication**: MEMORY.md exists in 8+ locations; 6 sync-conflict artifacts; 7,933 empty dirs in bulk trees.
- **Phase 0**: constitution/policies exist but `memoryd`, ingestion, retrieval and evaluation are not built; nothing in the new tree runs.

## 6. Transcript-level reading (second pass)
**Sample sizes (not exhaustive):** 2 of ~40 Codex session notes (read in full), 2 Hermes session stubs (read in full), 1 OMP-era Claude session (`Agents.md and memory.md for OmyPy OMP`, first events), 1 MITRA v4 session (final events), 1 Dropbox meeting transcript (searched by keyword, not read end to end). The remaining Hermes `FULL-RECONSTRUCTION.md` files (0.1 to 2.5 MB each) and `.raw.jsonl` dumps were listed but not read.

**What the transcripts show**
- **Codex session notes** are auto-generated "crystallized" summaries: front-matter tags, domain, file manifest, and the same boilerplate "cognitive engineering law" (workbench vs showroom, conclusion-first, metric grounding). Many are near-identical ~2.5 KB stubs (e.g. recurring "morning brief" and "review recent email and calendar activity"), so they carry little content; the substantive ones embed full deliverables and scripts (e.g. the Deal Tools Valuation/TS mentor briefing, 97 KB).
- **Hermes session stubs** record session id, model (`gemma4:31b-cloud`, `claude-sonnet-4-6`), message/tool counts, tokens and cost; detail lives in the paired reconstruction and raw jsonl.
- **"Agents.md and memory.md for OmyPy OMP"** (Claude Code, 7 Sep): inspected the globally installed `@oh-my-pi/*` packages and wrote `AGENTS.md` and `MEMORY.md` for them. This is where the OMP/mnemopi description originates.
- **Sessions reading earlier sessions:** the gateway session (93 Hermes sessions, 705 messages) is the only one reported to have bulk-read archived sessions; the fine-tune method S4 is the designed consumer of OMP session JSONL.

**Blocked, not worked around:** `Mitra Harness gateway disconnections` and `Appdata space cleanup` (live one) return `elevated_session_untrusted_device`: those sessions accept requests only from your trusted devices. That is an access control, so I did not try to bypass it. `Agent count` returned no readable events. To get their content, open them in the Claude app on a trusted device.

## 7. "LORR": conclusion
Searched: filename search (title only, folders included) returned 0 results; content searches for LORR and related phrases returned only unrelated fuzzy matches; the one retrieval-related meeting transcript (Compass solutioning repository, 14 Jul) was keyword-searched and contains no LORR. **No artifact named LORR exists in this Dropbox.** The best-fit reading is the LoRA adapter design (section 4), in which rules are first proven as runtime text and only then compiled into adapter weights. Practical use for AEGIS: keep AEGIS as a runtime rule file (the source of truth), and treat any adapter as a compiled cache of it, gated by a sealed eval set, a different-family judge, and operator-only promotion.

## 8. Third pass: full Hermes reconstructions (processed programmatically)
Read in full by script (not by eye): **8 Hermes `FULL-RECONSTRUCTION.md` files, about 8.5 MB, 2,500+ messages** (ids 3d60a1, dad872, a37dd3, 191f9c, b9095a, a05b32, f3cfee, c9ac57; 21 Aug to 3 Sep, models deepseek-v4-flash variants via Ollama cloud/local, CWD `C:\\Users\\AnirudhParvatikar`). Titles: uninstall openhue; uninstall headroom; fix port 3080; Ollama pricing impact; consolidate HTML design specs; **explain context-file security scanning**; remove "What changed in this version"; review GTM file. Hermes `FULL-RECONSTRUCTION.md` files beyond these (the listing is paginated) remain unread, as do the raw jsonl dumps.

Findings
- **"LORR": 0 hits in all 8** (LoRA: 2 hits in 191f9c and 2 in a05b32, incidental). Combined with the earlier filename and content searches, LORR is not a term used anywhere I could read. I am treating it as not present in this Dropbox.
- **How previous sessions are read in a conversation (Hermes):** a `session_search` tool backed by the session DB (config block `auxiliary.session_search`, max_concurrency 3, 30 s timeout); sessions are also re-read by ID (one reconstruction recovers three spec files from a context-compacted earlier session by searching the filesystem and "portcon" survivor files); "save the session" is interpreted as write a durable record because `session_search` can already find it. Cross-references to other session IDs are rare (0 to 6 per file).
- **How previous sessions are read in a conversation (OMP/MITRA):** per-session markdown + `manifest.jsonl` in `MITRA Memory/sessions/`, and fine-tune stage S4 (session JSONL to labelled episodes).
- **Guardrail evidence (Hermes):** context files (`.hermes.md`, `AGENTS.md`, `CLAUDE.md`, `.cursorrules`) are *security-scanned for prompt injection before loading*; suspicious ones are blocked/flagged, not obeyed. The session notes this scan covers Hermes's own loading, not Claude Code's `CLAUDE.md`. A working guardrail cited in transcripts: "before changing config, inspect and confirm". This is the same threat AEGIS kernel rule K1 addresses.
- **Possible secrets (counts of secret-shaped strings only, values not copied or verified):** 6 (3d60a1), 18 (191f9c), 34 (b9095a), 26 (a05b32); 0 in the other four. These sit in transcripts synced to Dropbox. Treat as unverified candidates; scan with a value-hiding scanner and rotate any real ones.
- **Other Claude Code sessions read this pass:** "Clade code fleet and Monarch shadows" (a PR was auto-created for `claude/clade-monarch-multi-agent-YLDe8` in `anirudhvpp-hbrg/learning`); "MCP Microsoft solution structure analysis" (first event is an unknown `/notionarticle` command); "Agent count" has no readable events. Both of the sessions that need a trusted device remain unreadable from here.

## 9. Fourth pass: how Hermes conversations read earlier sessions (evidence)
Coverage now: **30 large Hermes reconstructions analysed by script (16.9 MB, 3,861 messages) plus about 12 small ones read in full, about 42 of the 93 reconstruction files**. Not read: about 50 more reconstructions (mostly `Reply with exactly: X` probe stubs and a few large work sessions), all `.raw.jsonl` duplicates, and about 100 Codex notes beyond the 4 read (most are ~2.6 KB boilerplate; 14 hold real deliverables).

- **LORR: 0 hits across all of it.** Settled for this Dropbox: no document, folder or transcript uses the term.
- **Mechanism, `session_search` tool** (55 mentions, 12 sessions): `discover` mode takes `{query, limit}` and returns matching past sessions with `session_id`, date, model, title, and a clickable `@session:default/<id>` link; `browse` mode (no arguments) lists recent sessions with message counts and previews. Results can be empty (`count: 0, sessions_searched: 0`).
- **Cases where one conversation read earlier ones**
  - "Find semantic drift MD file" (26 Aug) searched files and then past sessions and found session `20260820_155701_4613bf` ("Write graph engineering for AI engineers").
  - "Verify ChromaDB persistent memory creation" (21 Aug) used `browse` and listed recent sessions, including "Install mitra-hermes-skin skin".
  - "Rename salary stubs to yymm.[mmm] paystub" (25 Aug) ran `session_search` for `PAN OR aadhaar OR "net monthly income" OR designation OR "permanent address" OR "loan"` across past sessions, i.e. mining earlier conversations for identity and loan details.
  - "Save the session" is treated as: the session DB is already searchable, so write a durable file only if wanted.
- **Guardrail gap observed:** the last case shows an agent turning past-session search on personal identity data. The Hermes AGENTS.md has strong rules (UNVERIFIED-unless-inspected self-claims, "don't exfiltrate private data", ask-first for anything leaving the machine, session-start health check) but nothing that scopes what `session_search` may retrieve. AEGIS-style rule to add: a read grant for a task does not cover retrieving identity or financial data from other sessions.
- **Other custom guardrails seen in the transcripts:** self-claim hard rule (cite path and counts or answer `UNVERIFIED`), "inspect config before changing, preserve/merge", `trash` over `rm`, ask-first before deleting (one session converted "remove temp files" into "move to one folder" after a clarify prompt), never hand-edit `config.yaml` (use `hermes config set`), and a skill-load failure mode where several skills error with a missing `skills\monarch\...` path.
- **Secret-shaped strings:** 38 across the 30 analysed files (counts only; includes masked/redacted display forms such as `sk-o...26c2`, so many are likely not full secrets).

## 10. Fifth pass: complete Hermes coverage, Codex substantive notes
**Hermes: all 93 `FULL-RECONSTRUCTION.md` files fetched.** 50 large ones (28.9 MB, 6,209 messages) analysed by script; the other 43 (mostly 1 to 2 message probe sessions such as "Reply with exactly: X") read inline. Models seen: deepseek-v4-flash variants (37 of the 50 scripted), gemini-3.7-flash-high, minimax-m3, gemma4:31b, glm-5.2/5.3, plus claude-sonnet/haiku, gpt-5.6-terra and grok probes from the 20 Sep and 3 Sep "provider smoke tests".
- **`session_search` tool calls in the scripted set: 8 calls across 5 sessions** (55 text mentions, mostly config blocks and skill text). Prior-session reading is therefore uncommon; most Hermes sessions never read another session.
- **LORR: 0 hits across all 93 Hermes files and every Codex note read.** 
- Secret-shaped strings: 47 in the 50 scripted Hermes files, 0 in the Codex notes (counts only, values not copied; some are masked display forms).
- Other things the full read showed: provider smoke tests (one line per vendor to check routing), a session that changed the default model via `hermes config set model.default` (correct use of the "never hand-edit config.yaml" rule), a session that deleted a temp dir with `rm -rf` under "smart approval" auto-approval (flagged recursive delete, auto-approved), and an OpenCode connection check listing two credentials by name only.

**Codex: 16 substantive notes read of about 110.** The other ~94 are 2.5 to 2.8 KB auto-generated stubs with identical boilerplate (4 sampled, same template). Substantive ones are client deliverables (Human-Agent Workflow Designer GTM, PwC lab playbook, success factors, Risk Consulting FDE, OneCloud TMT FDE, Kerala costing, trainer vetting). Two of those (trainer vetting; lab playbook) contain explicit guardrails: governance instinct is a hard reject criterion, synthetic data only, no secrets in repos, resource ceilings.

**Not read, and why:** ~94 Codex boilerplate stubs; 93 `.raw.jsonl` files (lossless duplicates of the reconstructions per their own stubs); `Mitra Harness gateway disconnections` and `Appdata space cleanup` transcripts (owner-trusted-device restriction); `Agent count` (no readable events).

## 11. Sixth pass: Codex stubs and raw dumps
- **Codex:** 24 of the ~94 boilerplate stubs read in full this pass and earlier; all are the same template (front-matter, "cognitive engineering law" block, `Files on Disk: 0`, links to `[[Codex Sessions Ledger]]`) with only the slug and date changed. They hold no conversation content. Remaining ~70 not individually opened; the 24 sampled are uniformly identical, so they are treated as the same template.
- **Raw `.jsonl` dumps:** verified on a pair (`20260820_035700_5da5bf09`): the raw file holds the same 3 messages as the reconstruction as DB rows (id, role, content, tool fields, timestamps). Treated as duplicates for the other 92; not individually read.
- **Still unreadable from this session:** `Mitra Harness gateway disconnections` and `Appdata space cleanup` (owner-trusted-device restriction), `Agent count` (no readable events).
- **"LORR":** no definition exists in the readable data; awaiting the owner's definition.

## 12. LORR = the learn skill (Learn Residues)

Literal "LORR" has 0 hits in Dropbox. The user clarified that "LORR" was a typo for the **learn skill**. Two things match: the Claude `anthropic-skills:learn` skill (a tutoring mode: diagnose first, one step per turn, never hand over answers) and the Dropbox `/learn` workflow, whose output is the **Learn Residues** ledger (`Skills and Repo/2. Learn Residues/{ledgers,assets}` plus shelf/index notes). AEGIS adopts the ledger; the tutoring mode is not a testing tool and is not adopted.

Ledger shape (7 sections): inputs; heuristics (durable | provisional, confidence, evidence, invalidation, transfer); before/after deltas; actions; what changed and why; what to load next time; do-not-promote. One idempotency key per run, so a re-run does not double-record.

**Adopted in AEGIS** (see `aegis/AEGIS.md` §13):
- `aegis/learn/LEDGER-TEMPLATE.md` mirrors the 7 sections.
- `aegis/tools/learn_ledger.py` validates a ledger and gates promotion. Only durable, non-low-confidence heuristics with executed evidence (not PROPOSED-only), an invalidation condition, and no do-not-promote entry can be promoted. Secrets are redacted (K7).
- `aegis/tests/test_learn_ledger.py` seeds 8 defects and checks all are caught.

Remaining gaps: two Claude sessions locked to trusted devices, "Agent count" unreadable, ~70 identical Codex stubs and 92 raw jsonl duplicates not individually read. The 10 behavioral eval scenarios have not been run against a live model.
