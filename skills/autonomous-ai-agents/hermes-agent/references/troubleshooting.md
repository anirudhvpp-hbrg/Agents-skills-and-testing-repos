### Installation & Environment
- **Windows Installation:** Use the PowerShell installer instead of the Bash script: `iwr -useb https://hermes-agent.nousresearch.com/install.ps1 | iex`.
- **Python 3.14 Incompatibility:** If `hermes pm repair` fails with `uv.lock` or `playwright` errors, it is likely a Python 3.14 incompatibility. Downgrade to Python 3.13 or re-install via the OS-specific installer to ensure a stable dependency environment.

### Voice not working
1. Check `stt.enabled: true` in config.yaml
2. Verify provider: `python -c "import pm; pm.sync_venv(['stt-whisper'], explicit=True)"` or set API key
3. In gateway: `/restart`. In CLI: exit and relaunch.

### Tool not available
1. `hermes tools` — check if toolset is enabled for your platform
2. Some tools need env vars (check `.env`)
3. `/reset` after enabling tools

### Model/provider issues
1. `hermes doctor` — check config and dependencies
2. `hermes auth` — re-authenticate OAuth providers (or `hermes auth add <provider>`)
3. Check `.env` has the right API key
4. **Copilot 403**: `gh auth login` tokens do NOT work for Copilot API. You must use the Copilot-specific OAuth device code flow via `hermes model` → GitHub Copilot.

### "model unavailable (provider failure)"
That notice is the fallback switch, not a dead model — the wording is the generic label used when the classifier could not name the error, so it proves nothing about the provider. Diagnose before concluding:
1. Probe the exact model through the routed client (`resolve_provider_client`), not a raw key — an OAuth token passed as `x-api-key` returns 401 even when the route is healthy.
2. Read the reason, not the notice. `telemetry/shared_metrics/metrics.sqlite3`, table `counter_aggregates`, metric `hermes.fallback.count`, carries `error_class` per provider pair. `agent.log` lines `Fallback activated:` name the old and new model.
3. A switch is turn-scoped: the next turn starts on the primary again. If every turn starts on the fallback, the primary's credential pool is exhausted — check `auth.json` `credential_pool.<provider>[].model_cooldowns` against the current time before blaming the model.
4. `overloaded_error` and 429 are the provider's own capacity limits; no local fix removes them. The only lever is the fallback chain (`hermes fallback list`), which trades the model for the rest of that turn.
5. A note that the model was just switched, plus the session row's `model` and `billing_provider`, means that hop landed. Do not diagnose it as a failed switch. The notice that says to run `/model` is this fallback, not the picker refusing the pick.
6. CLI picker failures print to the terminal only. Absence of a switch line in `agent.log` or `errors.log` does not mean the picker stayed quiet.
7. `paused: unknown_execution` is a lost turn. Do not chase those session ids when the question is `/model`.
8. `hermes auth status <provider>` saying logged in does not mean every pooled credential is live. A 401 on one pool entry still leaves status logged in — read `credential_pool` exhaustion lines before concluding the login is dead.

### Changes not taking effect
- **Tools/skills:** `/reset` starts a new session with updated toolset
- **Config changes:** In gateway: `/restart`. In CLI: exit and relaunch.
- **Code changes:** Restart the CLI or gateway process

### web_extract shows a stale page (result caching)
`web_search`/`web_extract` cache results for 20 minutes (PR #94618) — a
repeat fetch of the same URL within the TTL is served from cache, which
can look like "my website changes aren't showing up."

Automatic carveouts (always fetched live, never cached):
- localhost / 127.0.0.1 / `*.local` / `*.localhost` / single-label LAN
  hostnames / private + link-local IP ranges (dev servers, hot-reload
  builds, chat-GUI artifact previews)
- URLs matched by `security.website_blocklist`
- failed responses and keyless-rescue-served responses

Developing a site tested over the PUBLIC internet (Vercel/Netlify
preview, ngrok/cloudflared tunnel, staging domain)? Public DNS isn't
auto-carved-out — list the host in config.yaml:

```yaml
web:
  cache_exempt_hosts:      # always fetched live; effective immediately
    - mysite.vercel.app
    - "*.ngrok-free.app"
    - mysite.dev           # suffix match: also covers preview.mysite.dev
```

Blunt instruments: `web.cache_ttl_minutes: 1` (min) or
`web.cache_enabled: false` disables both caches entirely.

### Skills not showing
1. `hermes skills list` — verify installed
2. `hermes skills config` — check platform enablement
3. Load explicitly: `hermes -s name` (or the skill's own `/<name>` slash command)

### Gateway issues
Check logs first:
```bash
grep -i "failed to send\|error" ~/.hermes/logs/gateway.log | tail -20
```

Common gateway problems:
- **Gateway dies on SSH logout**: Enable linger: `sudo loginctl enable-linger $USER`
- **Gateway dies on WSL2 close**: WSL2 requires `systemd=true` in `/etc/wsl.conf` for systemd services to work. Without it, gateway falls back to `nohup` (dies when session closes).
- **Gateway crash loop**: Reset the failed state: `systemctl --user reset-failed hermes-gateway`

### Platform-specific issues
- **Discord bot silent**: Must enable **Message Content Intent** in Bot → Privileged Gateway Intents.
- **Slack bot only works in DMs**: Must subscribe to `message.channels` event. Without it, the bot ignores public channels.
- **Windows-specific issues** (`Alt+Enter` newline, WinError 10106, UTF-8 BOM config, line endings): see `references/windows-quirks.md`.

### Auxiliary models not working
If `auxiliary` tasks (vision, compression, session_search) fail silently, the `auto` provider can't find a backend. Either set `OPENROUTER_API_KEY` or `GOOGLE_API_KEY`, or explicitly configure each auxiliary task's provider:
```bash
hermes config set auxiliary.vision.provider <your_provider>
hermes config set auxiliary.vision.model <model_name>
```

### "Reset permissions" / auto-approving everything
See `references/security-privacy.md` — wipe the "Always allow" stores, don't touch yolo mode.

