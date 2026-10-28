# Google Antigravity over Cloud Code Assist (MITRA's `antigravity` provider)

Everything needed to install, repair or extend the Google-account route to Gemini models without an API key.

## Shape

| Piece | Value |
|---|---|
| Provider profiles | `plugins/model-providers/antigravity/__init__.py` — `antigravity` and hidden `gemini-cli` |
| Transport | `agent/cloudcode_adapter.py` (`CloudCodeClient`, OpenAI-shaped `client.chat.completions.create`) |
| Seam | `ProviderProfile.create_client(**client_kwargs)` — no core edit, `api_mode` stays `chat_completions` |
| Base URL | `https://daily-cloudcode-pa.googleapis.com` |
| Auth | Google OAuth bearer, scope `cloud-platform` (+ userinfo, `cclog`, `experimentsandconfigs`) |
| Pool | ordinary OAuth row; `refresh_credential` rotates it before expiry and after a 401 |

## OAuth clients (public installed-app values, not user secrets)

| Product | client_id | client_secret | loopback |
|---|---|---|---|
| Antigravity IDE | `1071006060591-tmhssin2h21lcre235vtolojh4g403ep.apps.googleusercontent.com` | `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` | `127.0.0.1:51121/oauth-callback` |
| Gemini CLI | `681255809395-oo8ft2oprdrnp9e3aqf6av3hmdib135j.apps.googleusercontent.com` | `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` | `8085/oauth2callback` |

Both pass Google's redirect check on `127.0.0.1` loopback, so the shared PKCE helper
(`hermes_cli/auth_oauth_pkce_plugin.py`) works unchanged.

**The grant is bound to its client.** A refresh token minted by one client returns
`401 unauthorized_client` (`Unauthorized`) on another. Borrowing another tool's stored grant only works when
you use the same client, which is why the Antigravity client above matters: it turns a token someone else
minted into a grant MITRA can rotate forever.

## Wire protocol

```
POST {base}/v1internal:generateContent        (or :streamGenerateContent?alt=sse)
Authorization: Bearer <access_token>
User-Agent: antigravity/hub/2.19.1 (aidev_client; os_type=win32; arch=x64; cl=963137146)
Client-Metadata: ideType=IDE_UNSPECIFIED,platform=PLATFORM_UNSPECIFIED,pluginType=GEMINI

{"model": "gemini-3-flash", "project": "<optional>", "request": {contents, generationConfig, tools, …}}

→ {"response": {candidates, usageMetadata, modelVersion}, "traceId": …}
```

- `request` is the *native* Gemini payload, so reuse `agent.gemini_native_adapter`'s
  `build_gemini_request`, `translate_gemini_response` and `translate_stream_event`; only the envelope
  (nest under `request`, unwrap `response`, one SSE `data:` frame per event) is provider-specific.
- `project` is optional — omission works; do not invent one.
- **`Client-Metadata` is a comma-separated k=v string, never JSON.** A JSON object is rejected as an
  unsupported client and surfaces as a bare 429, which reads as exhausted quota and is not.
- **Host choice is load-bearing.** `cloudcode-pa.googleapis.com` answers `429 RESOURCE_EXHAUSTED` for these
  grants on every model; `daily-cloudcode-pa.googleapis.com` serves the same RPCs normally.

## Other RPCs on the same host

| RPC | Use |
|---|---|
| `v1internal:fetchAvailableModels` | live model ids → `ProviderProfile.fetch_models` |
| `v1internal:retrieveUserQuotaSummary` | grouped 5-hour / weekly windows → `fetch_account_usage` |
| `v1internal:retrieveUserQuota` | per-model buckets, flatter |
| `v1internal:loadCodeAssist` | tier and licence state; `metadata` here IS a JSON object in the body |

The quota summary is `{"groups":[{"displayName","description","buckets":[{"window","resetTime",
"remainingFraction","description"}]}]}` — `used_percent = (1 - remainingFraction) * 100`, `scope="model"`
because a family window never exhausts the login.

## Pitfalls when adding or repairing this provider

- **A provider plugin directory needs `plugin.yaml`** (`name`, `kind: model-provider`, `version`, `description`).
  Without it discovery skips the directory silently and every inference path says `Unknown provider` while
  `mitra auth status <id>` still resolves the profile — the two paths differ, so a working `auth status` proves
  nothing about inference.
- **The PKCE helper checks the token host against the authorize host.** Google authorizes on
  `accounts.google.com` and mints on `oauth2.googleapis.com`, so the config needs
  `allowed_hosts=("accounts.google.com", "oauth2.googleapis.com")`; otherwise the exchange and every later
  refresh die with `oauth_token_host_rejected`.
- **Raise `timeout_seconds`.** The default 180 s rarely covers consent + password + 2FA; 900 s does.
- **A refresh hook can be broken while everything else looks fine.** Call it directly with the pooled entry
  (`get_provider_profile(name).refresh_credential(entry)`) before blaming the credential pool.
- **A running gateway cannot re-import an edited bundled provider.** Provider discovery runs once per
  process and its module cache is keyed by home + directory name, so editing
  `plugins/model-providers/<dir>/__init__.py` in place leaves the live gateway on the old code (a working
  call can keep succeeding while a fixed refresh hook still fails). Dropping the same profile into
  `$HERMES_HOME/plugins/model-providers/<newdir>/` registers it fresh on the next profile lookup — a user-dir
  plugin is rescanned lazily — so a new directory name buys a hot pickup without a gateway restart.
- **`mitra usage` takes `--provider`**, not a positional provider id.
- **Tool schemas are validated by Anthropic inside Cloud Code** for `claude-*` models: one non-conforming
  definition (`JSON schema is invalid … draft 2020-12`) kills the whole turn with HTTP 400. Gemini models do not
  validate that way.
