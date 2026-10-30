---
name: acp-agent-sessions
description: "Use when driving a coding agent CLI headlessly over ACP sessions."
version: 1.0.0
author: Claude Code (absorbs acpx 0.21.0)
license: MIT
metadata:
  hermes:
    tags: [agents, acp, delegation, coding-agents, headless]
    related_skills: [claude-code, codex, opencode, agent-harness-engineering]
---

# ACP agent sessions

## When to Use

- A coding-agent CLI must be driven **headlessly** and its output parsed: JSON, exit codes,
  no TUI.
- The same prompt has to run across **several** agent CLIs and be compared.
- A delegated run needs an explicit **permission policy** instead of whatever the agent
  defaults to.
- Sessions must **persist** across calls (same working directory, later turns).

Skip it when the agent's own skill already fits (`claude-code`, `codex`, `opencode`) — this
is the shared transport, not a replacement for knowing the agent.

## What it is

`acpx` 0.21.0, a headless CLI client for the **Agent Client Protocol**. One interface for
persistent sessions, one-shot runs, permission handling and machine-readable output across
ACP-compatible coding agents. Installed globally: `npm install -g acpx`; `acpx --version`.

Agents addressable as subcommands include `codex`, `claude`, `gemini`, `opencode`, `qwen`,
`cursor`, `copilot`, `antigravity`, `grok-build`, `kilocode`, `kimi`, `devin`, `droid`,
`junie`, `kiro`, `mcode`, `mux`, `fx`, `iflow`, `trae`, `qoder`, `pool`, `octomind`,
`fast-agent`, `pi`, `zeroclaw`. Any other ACP agent runs through the escape hatch
`--agent "<command>"`.

## Core usage

```sh
acpx codex "fix the failing test"                  # one prompt, default text out
acpx --cwd C:/work/repo claude "review this diff"   # explicit working directory
acpx codex sessions new                             # create a session for this cwd
acpx codex sessions list                            # sessions on the agent
acpx codex sessions show                           # metadata for this cwd's session
acpx codex sessions history                        # recent turns
acpx compare "summarise this repo" codex claude     # same prompt, several agents
acpx --format json --json-strict codex "run tests"  # parseable, clean stderr
acpx codex status                                   # local status
```

Useful flags: `--model`, `--max-turns`, `--timeout <s>`, `--ttl <s>` (queue owner idle TTL,
default 300; `0` keeps it alive), `--suppress-reads`, `--allowed-tools`, `--mcp-config`,
`--system-prompt` / `--append-system-prompt` (Claude via ACP `_meta`).

## Permissions — the part that matters

| Flag | Effect |
|---|---|
| `--approve-reads` | auto-approve reads and searches, still prompts on writes |
| `--deny-all` | deny everything; use for read-only recon |
| `--approve-all` | auto-approve everything — **never on a real working tree** |
| `--permission-policy <json-or-file>` | explicit autoApprove / autoDeny / escalate / defaultAction |
| `--non-interactive-permissions deny\|fail` | what happens when no prompt can be shown |

In any unattended run, pass `--non-interactive-permissions deny` (or a policy file). Without
it a backgrounded call can stall on a permission prompt that nobody will ever answer.

## Pitfalls

- **Pre-1.0.** CLI and runtime interfaces move. Re-check `acpx --help` after an upgrade
  rather than trusting a remembered flag.
- **`--approve-all` on a repo with uncommitted work** hands a non-deterministic agent write
  access. Default to `--approve-reads`.
- **A default `--ttl` of 300 s** ends the queue owner between calls; a later turn may pay a
  cold start. Set `--ttl 0` only while a long session is live, and close it after.
- **Windows PATH:** installed under the npm global prefix; if `acpx` is not found, run
  `npm bin -g` (or `npm prefix -g`) and use the `.cmd` shim.
- **It is a transport, not a sandbox.** The child agent still gets filesystem and command
  access. MITRA's own rules apply: no console windows, no elevation, no writes outside the
  named target.
