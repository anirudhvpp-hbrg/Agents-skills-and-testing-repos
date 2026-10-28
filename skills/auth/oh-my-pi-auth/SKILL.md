---
name: oh-my-pi-auth
description: Use when managing Oh myPI login providers and auth.
version: 1.0.0
author: Mitra Hermes
license: MIT
metadata:
  hermes:
    tags: [auth, oauth, oh-my-pi]
    related_skills: []
---

# Oh myPI Auth Management

## When to Use
Use this skill when you need to authenticate with OAuth providers, verify your current identity, or switch accounts within the Oh myPI environment.

This skill provides the workflow for managing OAuth providers and switching between accounts within the Oh myPI environment using the Hermes CLI.

## 1. Logging In to Providers

Providers are added one at a time; the provider id must be a real registry id (see the table below),
never a friendly name — the CLI normalises some names wrongly (`openai` → `openrouter`, `grok` → the
xAI *API-key* provider, not the Grok OAuth flow).

### OAuth / subscription providers (browser or device code, no key)
```bash
mitra auth add anthropic --type oauth  # Claude Pro/Max subscription (PKCE; MUST pass --type oauth)
mitra auth add openai-codex          # ChatGPT/Codex subscription; --browser forces the PKCE flow
mitra auth add xai-oauth             # Grok / SuperGrok
mitra auth add qwen-oauth
mitra auth add minimax-oauth
mitra auth add nous                  # Nous Portal
```

### Device-code flows: hand the code over, do not sit and wait
`xai-oauth`, `openai-codex` (default flow) and the other `oauth_external` providers print a URL plus a
user code and then **poll**, so no interactive paste is needed on this side — run it detached, read the code
out of the process, and let it finish on its own once the user approves:
1. `terminal(command="mitra auth add <id> --no-browser", background=true, notify=true)` — one call per provider;
   several can poll concurrently.
2. `process_manage(action="poll", session_id=…)` after ~15–25 s; the code appears as `To continue: Open <url>` /
   `enter code: XXXX-XXXX`.
3. Give the user the URL and the code verbatim with the provider name. Codes are short-lived (the xAI/OpenAI
   ones expire in roughly 15 minutes) — if one expires, start a fresh flow rather than reusing the old code.
4. Wait for the completion notice; success prints `Added <id> OAuth credential #1: "<label>"` and exits 0.
Never wrap this in `timeout 30`: killing the process mid-poll is what leaves a half-registered grant, and the
success line only arrives after the user approves. Do not run these under a shell-level backgrounder
(`nohup`/`disown`/`setsid`) either — the harness kills untracked children with the gateway.

### A logged-in row is not a working provider — always smoke-test
`mitra auth status <id>` reading `logged in` only proves the pool holds a credential. Before reporting a login
as done, run one real turn through that provider:
```bash
mitra --provider xai-oauth -m grok-4.7 -z "Reply with the single word OK."
```
Exit 0 with the answer means route, transport, model id and token are all good. This catches the two failure
classes `auth status` cannot see: a missing SDK cached as unusable per gateway process, and an expired or
quota-exhausted upstream. `xai-oauth` rides the `codex_responses` transport, so it needs no Python SDK — an SDK
install is only an issue for providers whose adapter imports one (Anthropic today).

### API-key providers (80 registered; key prompted securely, or pass `--api-key`)
```bash
mitra auth add anthropic --type api-key     # NOT 'claude' (works, but only via alias)
mitra auth add gemini --type api-key
mitra auth add deepseek --type api-key
mitra auth add openai-api --type api-key    # NOT 'openai' (that resolves to openrouter)
mitra auth add openrouter --type api-key
mitra auth add copilot --type api-key       # NOT 'github-copilot' as an id
```
Other ids: `zai`, `kimi-coding`, `minimax`, `nvidia`, `huggingface`, `fireworks`, `deepinfra`,
`alibaba-coding-plan`, `xiaomi`, `tencent-tokenhub`, `ollama-cloud`, `bedrock`, `vertex`.
`antigravity` is a real OAuth provider here (MITRA's own plugin, see the Google section below); `muse` is
Meta Model API (api key).

### Device-code providers work headless
`mitra auth add xai-oauth --no-browser` and `mitra auth add openai-codex --no-browser` print a URL + code and then poll,
so they run fine as a background process: start with `terminal(background=True)`, poll the output for the code, hand it
to the user, and the process exits 0 with "Added <provider> OAuth credential #1". No stdin, no TTY needed.

### Codex model ids are account-scoped
A ChatGPT-subscription Codex login rejects guessed ids (`HTTP 400: The '<id>' model is not supported when using Codex
with a ChatGPT account`). Read the real list first:
```bash
GET https://chatgpt.com/backend-api/codex/models?client_version=99.0.0   # Bearer <codex access token>
```
Observed set: `gpt-6.1-sol`, `gpt-6-sol`, `gpt-6-astra`, `gpt-6-luna`, `gpt-reserve`, `gpt-5.6-sol`, `gpt-5.6-terra`,
`gpt-5.6-luna`, `codex-auto-review`. Smoke test: `mitra --provider openai-codex -m gpt-6.1-sol -z "Reply with OK."`.
`xai-oauth` accepts `grok-4.7` directly.

### Google / Gemini OAuth — the `antigravity` provider (no API key)
MITRA speaks Cloud Code Assist natively: `plugins/model-providers/antigravity/` registers `antigravity`
(aliases `google-antigravity`, `agy`) and `agent/cloudcode_adapter.py` supplies the transport through
`ProviderProfile.create_client`, so `api_mode` stays `chat_completions` and the agent loop is untouched.
It serves the account's whole Antigravity catalogue — Gemini (`gemini-3-flash`, `gemini-2.5-pro`,
`gemini-3.8-flash-high`, …) and `gpt-oss-120b-medium`.

```bash
mitra auth add antigravity --no-browser      # prints a Google consent URL, then waits on 127.0.0.1:51121
mitra auth status antigravity                # logged in / expired — proves the row, not the route
mitra --provider antigravity -m gemini-3-flash -z "Reply with the single word OK."   # the real proof
mitra usage --provider antigravity           # 5-hour + weekly windows, per model family
```

- **An interactive consent click is the user's, not yours.** Start the flow detached, read the printed URL out
  of the process, hand it over verbatim, and let the process finish; the loopback listener stores the row.
- **Two independent facts make it work, and both are easy to get wrong:** the *daily* host
  (`daily-cloudcode-pa`) not production `cloudcode-pa` (which answers a permanent 429), and the public
  installed-app client of the Antigravity IDE (a Gemini-CLI-client grant is refused as an unsupported client).
- **`claude-*` over Antigravity fails on tool schemas** (`JSON schema is invalid. It must match JSON Schema
draft 2020-12` on one of MITRA's tool definitions). Gemini models are unaffected; do not report Claude as
  working there until the schema normalisation exists.
- **The Gemini-CLI client (`gemini-cli` provider) is registered but not usable:** Google retired its individual
  free tier (`UNSUPPORTED_CLIENT`, "migrate to Antigravity"); it needs `GEMINI_CODE_ASSIST_PROJECT`.

Client ids, endpoints, wire envelope, quota RPC and the plugin pitfalls: `references/google-antigravity-cloudcode.md`.

### Anthropic/Claude specifically
Anthropic's registry `auth_type` is `api_key`, so `mitra auth add anthropic` alone prompts for an API key.
The Claude subscription flow must be requested explicitly:
```bash
mitra auth add anthropic --type oauth
```
It prints a `https://claude.ai/oauth/authorize?...` link (client `9d1c250a-…`, scopes org:create_api_key
user:profile user:inference), you approve in the browser, paste the shown code back, and the tokens land in
`$HERMES_HOME/.anthropic_oauth.json` (pool source `hermes_pkce`). Two borrowing fallbacks exist and need no
`auth add`: a logged-in Claude Code CLI (`~/.claude/.credentials.json`, pool source `claude_code`) and
`CLAUDE_CODE_OAUTH_TOKEN` / `ANTHROPIC_TOKEN` in the environment. OAuth-only routing is detected by
`agent.anthropic_credentials.anthropic_route_is_oauth`, so a borrowed key still gets the OAuth headers.
Pitfall: never drive this flow from an agent session — it needs an interactive paste of the code; hand the
command to the user.

### After login: the provider still needs its SDK
A successful `auth status <provider>: logged in` only means the credential row exists. The provider's Python SDK
must be present in the venv the **gateway** runs from (on this estate: `mitra-hermes-staging/vendor/hermes-agent-main/.venv`),
and lazy installs are disabled, so a missing SDK surfaces as
`ImportError: The 'anthropic' package is required ... venv: not installed and lazy installs are disabled`:
```bash
uv pip install --python 'C:/Users/aniru/Documents/mitra-hermes-staging/vendor/hermes-agent-main/.venv/Scripts/python.exe' 'anthropic==0.87.0'
mitra-guard capture     # else the 30-min venv guard reverts it (lock goes 117 -> 119 packages)
```
`agent/anthropic_adapter._get_anthropic_sdk()` caches the result (`... = untried, None = tried and missing)`,
so a gateway process that already attempted the import keeps failing **until the gateway restarts** — restart it
from outside the session, never from inside a turn you still need.

### Verify the credential without spending message quota
```bash
PYTHONPATH='C:/Users/aniru/Documents/MitraHermes/hermes-fork' '<venv python>' -c "from agent import anthropic_credentials as ac; from agent.anthropic_adapter import build_anthropic_client; c=build_anthropic_client(ac.resolve_anthropic_token(), None, timeout=60); print(len(c.models.list(limit=100).data),'models')"
```
`models.list` exercises auth but not messages. A 401 means a bad/expired token; a 429 at `request_id` level on
*every* model means the subscription's message quota is spent (Claude Pro/Max), not a broken login.

### Batch script
`C:/Users/aniru/Documents/MitraHermes/login-providers.sh` (also shipped as this skill's `scripts/login-providers.sh`)
lists the valid OAuth and API-key ids. It sets `MITRA_CLI` (default `mitra`) so it keeps working when the
`hermes` launcher is stale.

### Verify registry ids instead of guessing
```bash
python -c "from hermes_cli.auth import PROVIDER_REGISTRY as R; print(sorted(R))"
```

## 2. Verifying Connections

```bash
mitra auth list                  # pooled credentials, one line per credential
mitra auth status <provider>     # logged in / logged out + refresh hints
mitra auth refresh <provider>    # re-mint tokens, clear cooldown
mitra auth logout <provider>     # clear stored state
mitra model                      # pick the default model/provider after login
```

## 3. Switching Providers

Switching between providers typically involves specifying the desired provider in the command flags of the tool you are using, or by updating the default active provider if the tool supports a `default` setting.

- **Check current active:** `mitra auth list` (the `←` marks the credential in use)
- **Add/Refresh a specific provider:** `mitra auth add <provider>` as above, then `mitra model` to make it the default
- **One-off run without changing the default:** `mitra --provider <id> -m <model> …`

## 4. Adding New Providers

When expanding the list of supported OAuth providers:
1. **Update the Script:** Edit the `PROVIDERS` array in `login-providers.sh` to include the new provider slugs.
2. **Sync the Skill:** Patch the `oh-my-pi-auth` skill to update the list of supported providers in the documentation.
*Pitfall:* Failing to sync both leads to documentation drift, where the agent's knowledge of available providers differs from the script's actual capability.

## Fast close on indecisive provider
User signals like "X is very indecisive close it fast", "X is rambling, kill it", or "switch away from X" mean hard-block immediately — do not debate, do not retry, do not ask for confirmation.

Procedure — backup, remove, blocklist, verify, switch:
1. `python3 -c "import json,shutil,pathlib; p=pathlib.Path(r\"$HERMES_HOME/models_dev_cache.json\"); shutil.copy2(p, str(p)+'.bak-close-'+...); d=json.load(open(p)); d.pop('<provider>',None); open(p,'w').write(json.dumps(d,indent=2))"` — verify the key is gone.
2. Append to `config.yaml` a `model_blocklist: ["<provider>", "<provider>-<model>"]` so picker and alias resolution never surface it again.
3. `hermes config get model` / `hermes auth list` to confirm the credential pool no longer shows it and the active provider is not the blocked one; if it is, `hermes model` to pick a decisive alternative (default: `deepseek-v4.1-flash` via `ollama-cloud`).
4. Keep the `.bak-*` file — do not delete the provider's OAuth token until the user explicitly asks; blocklisting alone stops selection.

Pitfall: retrying a provider the user just called indecisive reintroduces the same failure mode. Close first, diagnose later.

## Troubleshooting

### Dependency Errors
If you encounter errors like `no dependency environment is committed` or `uv.lock` issues:
1. Run `hermes pm repair` to attempt an automatic fix.
2. If `pm repair` fails with a `playwright` incompatibility error (e.g., missing wheels for Python 3.14), attempt to downgrade the environment to Python 3.13.
3. **Critical Recovery (Nuclear Option):** If the environment is corrupted beyond repair or `pm repair` loops, perform a clean installation using the PowerShell installer. Manual deletion of the `installs` directory often fails on Windows due to locked files; the installer can typically overwrite the state.
   - Install: `iwr -useb https://hermes-agent.nousresearch.com/install.ps1 | iex`
*Pitfall:* Avoid using the Bash installer on Windows; it is unsupported and will fail during the installation phase. Always use the PowerShell installer.


Estate notes relocated from MEMORY.md on 2026-10-21 (verbatim, may be stale): references/estate-notes.md
