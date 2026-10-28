---
name: fav-models
description: "Use when picking or changing the model a session runs on."
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  mitra:
    source: owner-list
    kind: capability
    risk: R0
  hermes:
    tags: [models, provider, config, session-start, favmodels]
    related_skills: [hermes-agent, mitra-harness-deployment]
---

# Fav models

## When to Use

- A session starts and the model has not been chosen yet.
- Anirudh names a model, or asks what is on his list, or asks to add, relabel or drop one.
- Anything has to decide which provider/model a run uses (cron, gateway, subagent, one-shot).

Anirudh picks the model at the start of a session from his own list. This skill is the procedure; the list itself
is data, not prose.

- Canonical data: `C:\MITRA\tools\fav_models\models.json`
- Tool: `C:\MITRA\tools\fav_models\favmodels.py` (stdlib only), on PATH as `favmodels`
- Standing rule for the ask: SOUL.md, section "Model selection — every session"

Never hand the menu from memory. Run `favmodels list` so the reply cannot drift from the file.

## The menu (snapshot, 2026-10-26 — regenerate with `favmodels list`)

| # | Name | Provider | Model id |
|---|------|----------|----------|
| 1 | Gemini 3.8 Flash (default) | antigravity | `gemini-3.8-flash-high` |
| 2 | Grok 4.7 | xai-oauth | `grok-4.7` |
| 3 | Anthropic Claude Opus 5.5 | anthropic | `claude-opus-5-5` |
| 4 | Anthropic Sonnet 5.5 | anthropic | `claude-sonnet-5-5` |
| 5 | DeepSeek V4.1 Flash Cloud | ollama-cloud | `deepseek-v4.1-flash` |
| 6 | GPT OSS 120B Cloud | ollama-cloud | `gpt-oss:120b` |
| 7 | Gemma 4 31B Cloud | ollama-cloud | `gemma4:31b` |

All seven answered a live `mitra -z` call on 2026-10-26. Entry 7 was given as "Gemini 31B Cloud"; Ollama's 31B is
Gemma 4, there is no Gemini 31B — rename it if he meant something else.

## Session start & model changing

The interactive CLI automatically opens the model picker modal whenever a new session starts
(and on `/new` or `/model`), presenting the 7 favourite models directly.
Anirudh selects the model via number key (1-7) or arrows + Enter.
The chosen model is applied immediately to start the session, rather than falling back silently
to a hardcoded default.

If he asks in chat to view or modify the list:
1. Run `favmodels list` to show the current menu.
2. Use `favmodels add`, `favmodels edit`, `favmodels remove`, or `favmodels default` to change entries.

`favmodels go` is the launcher path: it shows the menu, reads a number or slug, and starts `mitra` on that route
(`--dry-run` prints the command instead). Use it when he wants the choice to happen before the session exists.

## Changing the list

```
favmodels list                                     # numbered menu
favmodels current                                  # what config.yaml launches with
favmodels add --name "Kimi K3" --provider ollama-cloud --model kimi-k3 \
              --base-url https://ollama.com/v1 --note "cheap"
favmodels edit kimi-k3 --name "Kimi K3 (Moonshot)"  # any of --name --provider --model --base-url --note
favmodels remove 8                                 # one entry, prints what went
default 3 / favmodels default 3                    # set default + rewrite config.yaml model block
favmodels go                                       # menu, then launch
```

Rules for an edit:

- `key` is a 1-based number, a slug or an exact model id. Slugs and numbers both work everywhere.
- Verify a new id exists before adding it: read `provider_models_cache.json` at the profile root and look under the
  provider key for the id, then smoke-test `mitra -z "Reply with exactly: OK" --provider <p> -m <m>`. An id that only
  exists in this file is a menu line that fails when picked.
- `favmodels default` backs up config.yaml as `config.yaml.bak-favmodels-<ts>` and rewrites only the top-level
  `model:` block, keeping `context_length`. `base_url` is written only for providers that need one
  (ollama-cloud does; antigravity, xai-oauth and anthropic resolve their own endpoints).
- Entry order in the table is menu order; append to add, and re-run `favmodels list` after any change so the number
  he types next time still matches.

## Fallback chain when the chosen route fails

`config.yaml` carries a top-level `fallback_providers:` list, currently xai-oauth/`grok-4.7` then
openai-codex/`gpt-6.1-sol`. A 429, overload or connection failure that exhausts the primary's retries switches
route for that turn instead of losing it; the harness skips a chain entry that resolves to the same backend
that just failed.

- Set it with `mitra config set fallback_providers '[{"provider":"…","model":"…"}]'`; the `patch`/`write_file`
  tools refuse `config.yaml` (security-sensitive), so use the CLI or `mitra config edit`.
- The gateway re-reads the chain from disk on the next agent create/reuse, so no restart is needed.
- Smoke-test every entry before trusting it: `mitra -z "Reply with exactly: OK" --provider <p> -m <m> -t ""`.
  An entry that 401s is worse than no chain at all.

## Editing the fav-picker code

The favorites and picker behavior is implemented in `hermes-fork`:
- `hermes_cli/cli_tui_mixin.py` (modal layout, keyboard handlers)
- `hermes_cli/cli_model_switch_mixin.py` (`_load_fav_models`, `_open_model_picker`, `_handle_model_picker_selection`)
- `cli.py` (resolves `_explicit_model_flag`, triggers picker on run)

After editing the picker code, copy changes into both runtime and fork (`C:\Users\aniru\Documents\MitraHermes\hermes-fork`) and
restart `mitra` — the running process keeps the old .pyc, so the new picker code loads only in a process started after the copy.
An in-session `/model` or picker selection applies to the current session immediately. Do not tell him a running session cannot hot-swap.

When he says the switch failed, check the live session before the logs. A note that the model was just switched, plus `sessions.model`
and `billing_provider` on that row, means the hop landed — say that, then look for a different failure. The notice that tells him to run
`/model` is the fallback chain dumping a dead turn onto the next provider, not the picker refusing the pick. Picker errors print only
to the terminal; they are not in `agent.log`. `paused: unknown_execution` is a lost turn, not a switch failure. Fallback diagnosis
lives in the hermes-agent skill under troubleshooting, not in this skill.