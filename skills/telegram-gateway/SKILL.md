---
name: telegram-gateway
description: Use when the Telegram bot is silent or looks offline.
version: 2.0.0
author: Anirudh, Mitra Hermes
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [telegram, gateway, diagnostics, messaging]
---

# Telegram Gateway

Diagnose and restore the Telegram channel of the Mitra Hermes gateway: bot identity, gateway liveness, sender
approval, and a proven message in each direction. Every path resolves from `$HERMES_HOME` (this box:
`C:\Users\aniru\Documents\MitraData\MitraHermesAgent`) — never hardcode `~/.hermes`.

## When to Use

- The user says Telegram is "not active", the bot is silent, or a message they sent got no reply.
- You must prove a messaging channel works before telling the user it does.
- A gateway restart, a HERMES_HOME move, or a token change happened and Telegram needs re-confirming.

## Ground truth — check it before believing the symptom

| Thing | Where it lives |
|---|---|
| Bot token, home chat id | `$HERMES_HOME/.env` → `TELEGRAM_BOT_TOKEN`, `TELEGRAM_HOME_CHANNEL` |
| Platform config | `$HERMES_HOME/config.yaml` → `platforms.telegram.enabled`, `home_channel.chat_id`, `extra.*` |
| Claimed platform state | `$HERMES_HOME/gateway_state.json` → `platforms.telegram`, `pid` |
| PID and service | `$HERMES_HOME/gateway.pid`, `mitra gateway status` |
| Logs | `$HERMES_HOME/logs/gateway.log`, `errors.log` |
| Sender approvals | `$HERMES_HOME/platforms/pairing/telegram-approved.json`, `mitra pairing list` |

Retired paths — do not follow them even when older notes name them: `~/.mitra-headless/secrets/telegram.env`, a
`~/telegram-gateway` checkout, and a `:8088/mitra/v1/admin/status` endpoint carrying
`alerts.telegram_gateway.active`. Those belong to the earlier headless server product. This gateway is the
`hermes_cli.main gateway run` process and exposes no such admin endpoint.

Run `scripts/telegram_health.sh` to collect all of the read-only evidence below in one pass.

## Procedure

1. **Bot identity.** Load the env and ask Telegram who the token is:
   ```bash
   set -a; . "$HERMES_HOME/.env"; set +a
   curl -s "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getMe"
   curl -s "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getWebhookInfo"
   ```
   `"ok":true` gives the authoritative `username` — report it, because the user may be messaging a different
   bot. Empty `url` with `pending_update_count: 0` means long-poll mode is expected and nothing is queued.

2. **Gateway process.** `mitra gateway status` for the registered service and PID; match that PID against
   `gateway_state.json`. `platforms.telegram.state` should read `connected`. **Its `updated_at` is the last
   state change, not a heartbeat** — an old timestamp on a healthy gateway is normal and must not be read as
   "stale".

3. **Liveness, not config.** Prove the long-poll socket is open:
   ```bash
   netstat -ano | awk '$5=="<pid>"' | grep -v '127.0.0.1'
   ```
   Expect `ESTABLISHED` to `149.154.166.110:443` (or `api.telegram.org:443`). No external TLS connection means
   the adapter is not polling, whatever the state file claims.

4. **Sender approval.** `mitra pairing list`. The owner's numeric id must appear under Approved Users. An
   `Unauthorized user: <id> (<name>) on telegram` line in the log is the signature of a lost approval — which is
   what happens whenever HERMES_HOME moves, because the pairing store lives inside it. The flow is code-based:
   the sender messages the bot, receives an 8-character code, and you approve it with `mitra pairing approve`
   (run `mitra pairing approve --help` for the exact positional form before typing it). Approval is read per
   message, so it takes effect without a restart.

5. **Prove outbound.** `mitra send --to telegram "<text>"` prints `Sent to telegram home channel (chat_id: …)`.
   It reuses `.env` credentials, needs no running gateway, and is the cheapest proof the token can post.

6. **Prove inbound.** Ask the user to reply in the bot chat, then:
   ```bash
   grep 'inbound message: platform=telegram' "$HERMES_HOME/logs/gateway.log" | tail -3
   ```
   A fresh line carrying their id is the only proof the inbound leg works. Never call Telegram "working" from
   outbound alone — name the leg that is unproven and ask for the one reply.

## Symptom → cause → fix

| Symptom | Likely cause | Fix |
|---|---|---|
| Messages sent while the bot was quiet were never answered | `platforms.telegram.extra.drop_pending_on_cold_boot: true` (default) discards updates queued while the gateway was offline | Offer the setting change to the owner; replaying stale messages is a trade-off, not a silent fix |
| `Unauthorized user` after a HERMES_HOME move | pairing store lives inside HERMES_HOME and was left behind | code-based `mitra pairing approve` |
| Bot receives nothing from the chat the user has open | they are messaging an older bot from a previous setup | compare against the `getMe` username |
| Intermittent `Telegram network error` / `Sticky … path failed` | adapter walks fallback IPv4 IPs when `api.telegram.org` times out | normal noise, it self-recovers; not an auth fault |
| Nothing at all arrives and the log is empty | a second poller on the same token, or no poller | list command lines (below) and keep exactly one `gateway run` |

Find duplicate pollers without trusting `ps` alone — command lines, not process names, identify a gateway:
```bash
powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Select-Object ProcessId,CommandLine"
```
Many `-m hermes_cli.main` interactive sessions are harmless; only `gateway run` holds the poll.

## Pitfalls

- **Never call `getUpdates` yourself to test polling.** It competes with the gateway for the update offset and
  can consume the user's pending messages. Prove polling with `netstat` and the log instead.
- **Env allowlists are read from `os.environ` at process start** (`TELEGRAM_ALLOWED_USERS` → `platform_gate_env`
  → `os.getenv`), so setting one needs a gateway restart, while the pairing store is re-read per message and does
  not. When the fix is "let this one person in", prefer the pairing store.
- **Do not add an allowlist nobody asked for.** With no env allowlist an unknown sender gets a one-time pairing
  code; adding `TELEGRAM_ALLOWED_USERS` flips unknown DMs to silence. Both are owner policy choices.
- **`platforms.telegram.state: connected` is a claim, not evidence.** Confirm with the socket and a real message.
- **A restart kills the CLI session you are replying from.** Schedule it detached at the end of the turn, and
  never restart merely to clear a symptom you have not identified.
- **The token is a secret.** Load `.env` into the shell and reference `$TELEGRAM_BOT_TOKEN`; never print the
  value into a report or a message.

## Reporting

Answer first: one sentence carrying the verdict ("Telegram is connected and live" / "inbound is unproven"),
then the evidence as short labelled lines (bot identity, PID, state, socket, approval, outbound result), then
the single unverified leg and the one action asked of the user. Name what was checked and what was not — a
partial check reported as complete is the failure this skill exists to prevent.

## Done means

Both legs proven: `mitra send` prints the home-channel line, and a fresh `inbound message: platform=telegram`
line for the owner's id appears after they reply. If only outbound is proven, say exactly that.

Depth on the authorization order, DM policy, pairing-store layout and queue semantics:
`references/access-and-queue-mechanics.md`.
