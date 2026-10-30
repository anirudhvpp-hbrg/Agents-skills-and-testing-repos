# Slash Commands (In-Session)

Registry of record: `hermes_cli/commands.py` (`COMMAND_REGISTRY`) — every
consumer (autocomplete, `/help`, Telegram menu, Slack mapping) derives from
it. New commands land often; `/help` in-session is always authoritative.
(CLI) = interactive CLI/TUI only. (GW) = gateway platforms only.

### Session
```
/new (/reset) [name]     Fresh session
/clear                   Clear screen + new session (CLI)
/retry                   Resend last message
/undo [N]                Back up N user turns and re-prompt
/title [name]            Name the session
/prompt (/compose)       Compose next prompt in $EDITOR (CLI)
/compress (/compact)     Compress context ('here [N]' keeps N turns; --preview)
/stop                    Kill background processes
/rollback [N]            List/restore filesystem checkpoints
/diff [mode] [--stat]    Git changes in cwd (staged|all|session modes)
/snapshot [sub]          Create/restore Hermes config+state snapshots (CLI)
/bg <prompt>              Run a prompt in a separate background session
/btw <question>           Ask a side question about the current conversation without interrupting it
/queue (/q) <prompt>     Queue prompt for next turn
/steer <prompt>          Inject a message after the next tool call
/agents (/tasks)         Show active agents and running tasks
/goal [text|sub]         Standing goal across turns (status|pause|resume|clear)
/goal gate add <cmd>     Attach a deterministic verification command/test that must pass before completion
/subgoal [text]          Add/manage criteria on the active goal
/branch (/fork) [name]   Branch the session
/resume [name]           Resume a named session
/sessions                Browse and resume previous sessions
/handoff <platform>      Hand live session off to a messaging platform (CLI)
/status                  Session, model, token, and context info
/redraw                  Force full UI repaint (CLI)
```

### Configuration
```
/config                  Show config (CLI)
/model [name] [--global] Switch model (session-scoped by default)
/personality [name]      Set a personality
/reasoning [level|show|hide] Reasoning effort/display (none..xhigh|max|ultra)
/fast [normal|fast]      Priority/fast processing tier
/verbose                 Cycle tool progress: off → new → all → verbose → log (CLI)
/voice [on|off|tts]      Voice mode
/yolo                    Toggle approval bypass
/busy [queue|steer|interrupt] How messages behave while working (CLI + gateway)
/indicator [style]       TUI busy indicator: kaomoji|emoji|unicode|ascii (CLI)
/footer [on|off]         Gateway runtime-metadata footer on replies
/skin [name]             Change theme (CLI)
/statusbar (/sb)         Toggle status bar (CLI)
/battery [on|off]        Battery indicator in status bar (CLI)
/timestamps (/ts) [on|off] Message timestamps (CLI)
/codex-runtime [auto|codex_app_server] Codex runtime toggle
```

### Tools & Skills
```
/tools [list|enable|disable] Manage tools (CLI)
/toolsets                List toolsets (CLI)
/skills                  Search/install/manage skills (CLI)
/bundles                 List skill bundles (/<name> loads several skills)
/learn <source>          Learn a reusable skill from dirs/URLs/this chat
/memory [pending|approve|reject] Review pending memory writes / approval gate
/pet [toggle|list|<slug>] Petdex mascot control (CLI)
/hatch [description]     Generate a new pet from a description (CLI)
/cron [sub]              Manage scheduled tasks (CLI)
/suggestions (/suggest)  Review suggested automations
/blueprint (/bp) [name]  Set up an automation from a blueprint
/curator [sub]           Skill maintenance (status, run, pin, archive, …)
/kanban [sub]            Multi-profile collaboration board
/moa <prompt>            One prompt through the Mixture-of-Agents preset
/reload                  Reload .env into the running session (CLI)
/reload-mcp              Reload MCP servers
/reload-skills           Re-scan skills directory
/browser [connect|status] CDP connection to your live browser (CLI)
/plugins                 List plugins (CLI)
```

### Gateway
```
/approve [session|always]  Approve a pending dangerous command (GW)
/deny [all] [reason]       Deny a pending dangerous command (GW)
/restart                   Restart gateway after draining active runs (GW)
/sethome                   Set current chat as home channel (GW)
/topic [off|help]          Telegram DM topic sessions (GW)
/platform <pause|resume|list> Pause/resume a failing platform (GW)
/commands [page]           Browse all commands, paginated (GW)
```

### Info
```
/help                    Show commands
/usage [reset]           Token usage and rate limits
/insights [days]         Usage analytics
/whoami                  Slash-command access level (admin/user)
/profile                 Active profile info
/platforms (/gateway)    Platform connection status (CLI)
/journey (/learning)     Learned skills + memories timeline (CLI)
/subscription (/upgrade) Nous plan info (CLI)
/topup                   Nous balance / billing
/copy [N]                Copy last response to clipboard (CLI)
/paste                   Attach clipboard image (CLI)
/image <path>            Attach a local image file (CLI)
/update                  Update Hermes to latest
/version (/v)            Show version
/debug [nous|local]      Upload debug report, get shareable links
```

### Exit
```
/quit (/exit) [--delete] Exit CLI; --delete also removes session history
```

## Custom slash commands: skill bundles

The supported way to add your own `/<name>` command is a **skill bundle** — no Python
diffs in `commands.py`, no rebuild. Files live in `$HERMES_HOME/skill-bundles/<slug>.yaml`:

```yaml
name: INTERNALIZE          # becomes /internalize (name is slugified)
skills:
  - internalize-cognitive-protocol
description: Shown in /help and `bundles list`.
instruction: 'Guidance prepended to the loaded skill content on every invoke.'
```

Four steps, in this order:

1. **Author the skill first** (description under 60 chars, an explicit `## When to Use`).
   A bundle is only a binding; binding a thin skill gives a command that does nothing.
2. **Create the bundle, always passing `--skill`:**
   `python -m hermes_cli.main bundles create INTERNALIZE --skill <skill> --description "..." --instruction "..."`
   Omitting `--skill` drops into a `skill>` prompt that hangs a non-PTY call. Programmatic
   equivalent when the CLI is awkward: `from agent.skill_bundles import save_bundle`.
3. **Verify registration:** `python -m hermes_cli.main bundles list` — a row reading `/<slug>`
   means it exists (Command | Name | Skills | Description). If the existing slash command is
   something else entirely, check `hermes_cli/commands.py` before concluding it is missing.
4. **Make the live session see it:** bundles are scanned when saved, but a client that already
   built its command table needs `/bundles reload` or a restart. Say so instead of claiming the
   command is live in the session you are replying from.

Pitfalls:

- **The slug is the command, not the name.** `INTERNALIZE` renders as `/internalize`; the display
  name keeps its case. Run `bundles list` before creating — a second bundle whose name slugifies
  to an existing slug collides.
- **Never shadow a built-in.** Grep `hermes_cli/commands.py` for the slug first; a bundle on a
  built-in's name is at best ambiguous, at worst unreachable.
- **Policy belongs in the skill, not the bundle.** Long protocols go in the skill (versioned,
  viewable, testable); the YAML carries the binding plus one line of `instruction`.
- **Mirror important protocols outside the skills tree.** Skills are per-profile and per-device;
  a copy in the user's document estate survives a reinstall or a second machine.
