# Estate Obsidian Vault Architecture & Integration Standards

## 1. Canonical Estate Vault Locations

Across Anirudh's estate, Obsidian vaults serve as the persistent, human-inspectable Markdown knowledge substrate:

- **Active System Vault:** `Downloads\Anirudh Obsidian\Ani` (or `C:\Users\aniru\Downloads\Anirudh Obsidian\Ani`)
- **Archived Knowledge Vault:** `E:\MITRA and Old Monarch\04_ANIRUDH_OBSIDIAN_KNOWLEDGE_VAULT.zip` (1,801 files)
- **Monarch Vault:** `E:\MITRA and Old Monarch\MonarchVault`

### Vault Folder Topology
- `MeetingNotes/`: Intelligence-grade executive call records (`YYMMDD — Context — Title.md`).
- `1. Personal/`: Operating models, cognitive profiles, and personal directives.
- `2. LLMS/`: Model prompts, routing tables, and agent specifications (`AGENTS.md`, `MEMORY.md`).
- `ChatGPT Notion Notes/`: Ingested notes and external research.
- `Conversations/`: Raw transcripts and session debriefs.
- `Hermes Office/`: Enterprise solution architectures, proposals, and delivery notes.
- `AP Final Specs/`: Design DNA specs, visual identity rules, and capability manuals.

---

## 2. Agent Connectivity: MCP & REST Bridges

The Obsidian vault is bridged to autonomous agents through several plugins configured in `.obsidian/community-plugins.json`:

1. **`vault-as-mcp`:** Exposes the entire Obsidian vault as a Model Context Protocol (MCP) server directly callable by Claude, Codex, and Hermes tools (`obsidian_create-note`, `obsidian_read-note`, `obsidian_search-vault`, `obsidian_edit-note`).
2. **`local-rest-api-periodic-notes`:** Local REST API allowing programmatic daily note generation, appending, and querying from background scripts.
3. **`mcp-rest`:** Protocol translation bridge between REST endpoints and MCP clients.
4. **`agent-client` & `opencode`:** Native in-vault agent interfaces.

---

## 3. Atomic Note Schema Standard

When creating persistent atomic notes in the vault (especially under `Ani/Hermes/` or `facts/`), use this frontmatter standard:

```markdown
---
type: fact | heuristic | memory | ungrounded
confidence: 0-100
domain: routing | client | skill | preference | infra | costing | design | procedure | person
created: YYYY-MM-DDTHH:MM:SS+05:30
updated: YYYY-MM-DDTHH:MM:SS+05:30
decay_factor: 1.0
reinforced: 0
expires: null
source: "origin identifier"
contradicts: []
contradicted_by: []
tags:
  - memory/{type}
  - domain/{domain}
  - status/active
  - origin/{source_label}
---

# {Title}

{Atomic content — one fact, one heuristic, or one invariant}

## Evidence
{Source reference or verbatim transcript quote}

## Related
- [[{related-note}]]
```

---

## 4. The Four-Mode Hermes Memory Pattern

Derived from the `obsidian-hermes` substrate:

1. **Curator (`/hermes remember <content>`):**
   - Classifies input into `fact`, `heuristic`, `memory`, or `ungrounded`.
   - Checks for duplicates (>80% similarity threshold); if found, reinforces rather than creates duplicate files.
   - Detects contradictions in the same domain and writes bidirectional wikilinks (`contradicts:` / `contradicted_by:`).
2. **Recall (`/hermes recall [query]`):**
   - Multi-folder search across `facts/` -> `heuristics/` -> `sessions/`.
   - Mathematical ranking: $\text{Score} = \text{confidence} \times \text{decay\_factor} \times \text{boost}$.
   - Formats recalled notes into `<memory-context>` blocks at the prompt head.
3. **Reflector (`/hermes reflect`):**
   - Periodic gardening: applies time decay, archives stale session memories, and flags ungrounded hypotheses.
4. **Status (`/hermes status`):**
   - Telemetry on note volume, active vs. archived ratios, and decay distribution.
