# Capability collection

Private snapshot of MITRA's agents, skills, estate plugins, and identity rules.

This is not the product repo. Product code, upstream Nous plugins, and the product test trees stay in [mitra-hermes-agent](https://github.com/anirudhvpp-hbrg/mitra-hermes-agent). This repo is the shelf you open when you want the capability set in one place.

It is a snapshot, not the live source. Editing a file here does not change the running agent. Live trees stay where they are until that is explicitly reversed. Do not retarget the skills junction or move the Dropbox trees to match this clone.

Local clone (not in Dropbox): `C:\Users\aniru\Documents\MitraHermes\Agents-skills-and-testing-repos`

Counts in this snapshot: 9 agent cards, 172 skills, 6 plugins, 8 identity documents plus the estate schema.

## Layout

| Path | What it is | Live source |
|---|---|---|
| `agents/` | Agent cards and the managed-skills shelf | `Dropbox\MITRA\40 MITRA\40 Agents` |
| `skills/` | Installed skills, one folder per skill under a category | `Dropbox\0. AP Persistent AI Brain\Skills` (this is what `$HERMES_HOME/skills` points at) |
| `plugins/` | Estate-owned or estate-installed plugins only | see Plugins |
| `guardrails/` | Identity laws and the estate schema. Markdown and `schema/` only | `Dropbox\MITRA\40 MITRA\00 Identity` |

## Agents

An agent is an `AGENT.md` card. It is not a skill. `skills/` will not contain these.

| Card | Job |
|---|---|
| `acharya` | Learning-solution design: journeys, curricula, cohorts, assessments, and the proposals and decks that sell them. |
| `appdeveloper` | Windows (MSI/MSIX) and Android (APK/AAB) apps, through gated stages from requirements to a clickable build. |
| `auditor` | Checks the estate, memory, skills, and local state against the laws. Reports. Does not change anything. |
| `ccre` | Turns a prompt, spec, PDF, repo, transcript, workflow, rubric, or demo into a tested competency module. |
| `dbagent` | Dropbox steward: clogs, slow sync, conflicted copies, and memory-store file integrity. |
| `jobs` | Turns an abstract document, narrative, or approach into a client-presentable deliverable (PPT, Word, or HTML). |
| `mathize` | Turns a claim, decision, mechanism, or dataset into a typed, falsifiable model. |
| `thresher` | Compresses a brief, RFP, thread, transcript, or file set into one spine. Keeps numbers, dates, owners, commitments, and exclusions. |
| `vajra` | Turns finished substance into senior writing in Anirudh's voice: proposals, memos, approach notes, escalations, executive summaries. |

`agents/managed-skills/` is not an agent. It is the active/cold shelf for skills that are managed rather than always loaded. See `agents/README.md`.

## Plugins

Only estate plugins are here. The rest of `hermes-fork/plugins` (browser, platforms, image gen, Nous model providers, and so on) is upstream and stays in the product repo.

| Folder | Name | Author | What it does |
|---|---|---|---|
| `plugins/mitra` | mitra-hermes | Anirudh | Identity, persistent memory, terraform, core limits, evolution. Bonds on load. |
| `plugins/mitrasql` | mitrasql | Anirudh | Classified, sharded SQLite memory: FTS5, vectors, knowledge graph. |
| `plugins/antigravity` | antigravity-provider | Mitra Hermes | Gemini and Claude on a Google OAuth grant (Cloud Code Assist). No API key. Fork copy. |
| `plugins/antigravity-google` | antigravity-google-provider | Mitra Hermes | The live agent-home copy of that provider. |
| `plugins/ponytail` | ponytail | DietrichGebert | Lazy-senior mode. Injected each turn. `/ponytail` or the word "ponytail". Levels: lite, full, ultra. |
| `plugins/session-export` | session-export | MITRA | `/session-export` writes sessions to markdown in the Dropbox brain and checks the result. |

`antigravity` and `antigravity-google` are both kept because they are different trees (fork vs the copy the running agent loads). A directory whose name contains `stale` is not copied.

## Guardrails

These are the rules every MITRA follows. MITRA does not edit `LAWS.md`. A change is a proposal, not a silent rewrite.

| File | What it holds |
|---|---|
| `SOUL.md` | Who MITRA is: one mind across devices, sessions, and agents. |
| `LAWS.md` | The rules every device follows. |
| `AGENTS.md` | How agents are read and coordinated. |
| `CONTRACTS.md` | What a capability owes when it runs. |
| `HARNESS.md` | How the harness is built and what it must not become. |
| `SETTINGS.md` | MITRA settings. |
| `WRITER.md` | Writing constraints. |
| `README.md` | Index of the identity set. |
| `schema/` | Estate schema in proto, Python, Rust, JSON, and YAML. |

Not in this folder, on purpose:

- `devices/*.key.json` — device public keys and fingerprints. They identify a machine. They do not belong in a capability shelf.
- `LOCAL-STATE*` — host state, not a rule.
- Live `config.yaml` — it can hold tokens. Guardrails here are the identity documents, not the running config.

## Skills

172 SKILL.md files, after the 2026-10-28 merge and the 2026-10-30 sync from the live tree. A skill is a procedure that loads when the task matches. The category is the folder under skills/.

| Category | n | Skills |
|---|---|---|
| apple | 4 | apple-notes, apple-reminders, findmy, imessage |
| auth | 1 | oh-my-pi-auth |
| autonomous-ai-agents | 7 | acp-agent-sessions, agent-harness-engineering, claude-code, codex, computer-use, hermes-agent, opencode |
| cloud | 6 | agent-platform-deploy, agent-platform-eval-flywheel, agent-platform-prompt-management, agent-platform-skill-registry, apigee-agent-gateway-governance, finding-google-skills |
| comms | 1 | comms-recipes |
| cow-absorbed | 3 | image-generation, knowledge-wiki, skill-creator |
| creative | 12 | architecture-diagram, ascii-video, baoyu-infographic, claude-design, design-md, humanizer, image-asset-rendering, manim-video, p5js, popular-web-designs, songwriting-and-ai-music, ui-ux-pro-max |
| design | 2 | diagram-design, taste-skill |
| devops | 3 | mitra-harness-deployment, sdlc-review, skill-security-review |
| edge-appliance-conversion | 1 | edge-appliance-conversion |
| email | 2 | email-inbox-triage, himalaya |
| file-organize | 1 | file-organize |
| flashforge-ad5x-print-optimizer | 1 | flashforge-ad5x-print-optimizer |
| infrastructure | 9 | dbagent, dropbox-maintenance, file-highway, laptop-operator, mitra-tooling-standards, network-cache-forensics, windows-python-runtime, windows-system-diagnostics, windows-wsl-file-navigation |
| maker | 2 | 3d-print-mesh-preflight, img2stl-lean-onnx |
| mcp | 1 | hermes-mcp-servers |
| media | 4 | gif-search, social-post-extraction, songsee, youtube-content |
| mitra | 36 | anirudh-model, anirudh-writing-engine, archive-curation, avoid-ai-writing, benchmark-report-audit, brain-retrieval-tuning, capability-collection, codex-standards, context-compile, corpus-ingest, estate-inventory-lookup, evaluation-run, evolution-propose, evolve-loop, execution-run, fav-models, graph-state-at, harness-elevation, harness-senses, heuristics-extractor, internalize-cognitive-protocol, math-engine, mathematical-reasoning, meeting-intelligence-archive, memory, mitra-internalize, mitra-memory-store, mitra-session-export, mitrapedia, open-items-triage, patterns-search, portcon, read-file-grep-write-file-summarise-budg, reverse-engineering-analyze, skill-judge, skill-reach |
| note-taking | 2 | eichan, obsidian |
| productivity | 28 | adhd-support-skills, airtable, box, client-deck-review, client-deliverable-revision, commercial-proposals, curriculum-feedback-triage, data-explainer-html, doc-coauthoring, document-to-action-items, docx, engagement-wiki, google-workspace, home-network-diagnosis, learner-cohort-formation, learning-lab-specification, maps, meeting-action-items, notion, pdf, powerpoint, product-price-monitor, teams-meeting-pipeline, tidybot, training-quality-analysis, upgrad-client-html, weekly-review-planning, xlsx |
| research | 8 | agent-reach-capabilities, arxiv, competitor-news-monitor, grounded-citations, llm-wiki, market-research-reports, planning-with-files, technology-selection-research |
| security | 11 | mantis-critic, mantis-dedupe, mantis-patch, mantis-report, mantis-reproduce, mantis-researcher, mantis-review, mantis-threat-model, repo-publication-auditor, secref-security-reference, security-magic-words |
| social-media | 1 | xurl |
| software-development | 23 | appdeveloper, chrome-extension-mv3, codebase-inspection, dogfood, egm-drift-report, egm-review, egm-review-loop, fastapi-endpoint, github, hermes-agent-skill-authoring, inspecting-hermes-desktop-dom, node-inspect-debugger, ponytail-code-style, prove-gate-first, python-debugpy, repo-capability-docs, repo-consolidation, requesting-code-review, saas-multi-tenant, simplify-code, spike, systematic-debugging, test-driven-development |
| telegram-gateway | 1 | telegram-gateway |
| web | 2 | blocked-page-recovery, obscura |

skills/mitra/ is the estate's own procedures. math-engine now holds the 13 math calls. evolve-loop holds the four evolve calls. memory is the retain/retrieve router. codex-standards holds both Codex extracts. The Codex CLI skill is still codex. Hidden .hub and .locks folders are index state, not skills.

## Left out

| Left out | Why |
|---|---|
| Upstream Nous plugins | Already in mitra-hermes-agent. Copying them here would fork the product. |
| Product test trees (`hermes-fork/tests`) | Not a capability. |
| Device key files and LOCAL-STATE | Machine identity and host state, not rules. |
| `.env`, `auth.json`, `credentials.json`, `*.pem`, `*.key`, `*.key.json` | Secrets. A real token shape in the tree blocks the push. `sk-xxxx` and `${API_KEY}` in docs are placeholders and are allowed. |
| Live `config.yaml` and `MEMORY.md` | Running config and session memory. They are not the rules set. |
| `__pycache__`, `.git`, `node_modules`, `.venv` | Build junk. |

## How an update lands

1. Confirm the GitHub repo is still private. If it is public, stop. Do not push identity rules.
2. Copy the four live trees into this clone, with the excludes above. `AGENT.md` and `SKILL.md` counts in source and dest must match, and both must be greater than zero.
3. Commit as the author already on the repo. Do not invent a new git identity.
4. Push. Proof is `git rev-parse HEAD` equal to `origin/main`, and `git rev-parse HEAD:README.md` equal to `origin/main:README.md`. A working-tree hash is not proof: Git rewrites line endings on Windows.

The procedure lives in the `capability-collection` skill. There is no sync daemon. Say if this repo should become the source of truth instead of a snapshot.
