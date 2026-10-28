# PwC AI tooling — platform facts for programme and subject notes

Condensed from the platform walkthroughs and ChatPwC briefings in the Meeting Intelligence corpus (mid-June to
October 2026). The product changes monthly: re-verify against a live account before a note or an exercise depends on
any line here, and never present a fact from this file as current state without that check.

To re-derive it: grep `raw/` and `normalized/` for `agent builder`, `digital lab`, `beaker`, `marketplace`, `MCP`,
`prompt librar`, `skill`, and the product name with its ASR spellings (`chat pwc`, `chatpwc`, `chat bwc`). The
densest source is the October walkthrough, where the platform is driven screen by screen.

## The two platforms

| | ChatPwC | Microsoft 365 Copilot |
|---|---|---|
| Shape | PwC's internal multi-model workspace and capability studio | Microsoft ecosystem assistant |
| Grades | Uniform for all grades | Two tiers: standard for associates and below, premium for senior associate and above |
| Reach | Approved internal MCP connections (OneDrive, SharePoint, Outlook, Teams, Copilot; Factiva for some teams) | Microsoft 365 and configured connections |
| Office apps | Works on uploaded documents; no in-app Word/Excel/PowerPoint assistant | Same gap: no Copilot inside Word, Excel or PowerPoint; Canvas and Copilot Chat are the routes |
| Interface | Browser, with a desktop-app route | Work and web versions |

## Model entitlements (as walked through)

- ChatPwC exposes OpenAI, Anthropic and Google families in one selector.
- Anthropic usage was cut firm-wide: Opus and the Fable-level models were removed over token consumption, and Sonnet
  and Haiku remain available to all levels with usage caps.
- The wider Claude access now sits in premium Copilot (Sonnet, Opus) alongside GPT 5.6/6-class models; the standard
  tier is OpenAI only.
- Design cohort exercises on the lowest tier present in the room. A premium-model demonstration is not reproducible
  for an associate.

## ChatPwC capability surface

- **Conversation** — model choice per session, multi-turn reasoning, reasoning shown.
- **Documents** — Word, Excel, PDF, CSV, text; read, extract, compare, critique, rewrite.
- **Spreadsheet analysis** — consolidation, reconciliation, variance, commentary, with a column-mapping table.
- **Code interpreter** — Python in-conversation; also used by development teams.
- **Web search** — external retrieval, toggle-controlled in agents.
- **File search** — folders you own in OneDrive, or SharePoint you can access.
- **Digital Lab / prompt library** (beaker icon) — prompts with name, category, description and special variables
  filled at run time; pinning, team-by-team organisation, firm-wide or restricted visibility, plus a recommended
  set; centralised or personal.
- **Custom skills** — packaged methods: name, description, instructions, methodologies, guardrails; equippable to
  agents, several per agent, portable between teams.
- **Agent Builder** — name, description, instructions, conversation starters, canvas, web search, temperature,
  top-P, code interpreter, file search scope, skills, tools and actions (Factiva and similar), territory, line of
  service, categories, support contact, advanced.
- **Agent Wizard** — agent from a description with model choice and attached files; materially faster, and the
  adoption path for functional professionals.
- **Agent marketplace** — agents published by teams across the firm, visible by publishing choice, rated by use
  (research composer, test case generator, client intelligence hub as examples). Copy, extend, republish.
- **Sub-agents** — defined by you in advanced settings (researcher, adversarial tester, iterating engineer); you
  cannot pull parts out of another team's agent, but you can copy an agent and add your own.
- **Canvas and artifacts** — editable output space and structured deliverables.

## Standing constraints

- No external API key: the platform is the interface, and agents stay inside it.
- Usage is metered with visible thresholds; the Anthropic cap is the binding one for heavy document workflows.
- No continuity between sessions: standards live in the prompt library, not in the tool's memory.
- External facts must be supplied or connected; web search is a toggle, not a default.
- Development, repositories and terminals live elsewhere: rehearse a prompt here, execute there.

## Adoption picture used in programme design

- In the Deals cohort, roughly 30% understand what the platform can do; about 70% have a partial picture and use it
  as a chat tool.
- Depth varies by team, city and manager push more than by the tool's merit, so include managers in the design.
- The measured change is workflow: faster first drafts, fewer review cycles, more reuse, more agents with owners.

## How this maps to a note

A capability note on this subject follows the 2B shape in `references/transfer-note-skeleton.md`: the platform, its
capability layers, each capability elaborated, ways of working in any context, prompt patterns, building fluency,
working with its grain, a chooser table, a quick reference. Keep the constraints short and late; do not build the
document around them.
