# Access and queue mechanics

Read this when a Telegram message is being refused, silently dropped, or answered late. The procedure in
SKILL.md is enough to prove the channel works; this file explains the two mechanisms that decide whether a
particular message is handled at all.

## 1. Authorization order

`gateway/authz_mixin.py::_principal_authorized` decides, first match wins:

1. local source verdict (`gateway/session_local.authorize_local_source`) — CLI turns never reach the network path.
2. webhook / `trusted_inbound` platforms — no human sender to allowlist.
3. chat-scoped grant (group chat allowlists, legacy chat-id grants).
4. pairing store — `PairingStore.is_approved(platform, user_id)`.
5. env allowlists, unioned: `TELEGRAM_ALLOWED_USERS`, the group-user var, and `GATEWAY_ALLOWED_USERS`.
   `*` means everyone.
6. `GATEWAY_ALLOW_ALL_USERS`.
7. default deny.

Consequences worth remembering:

- The pairing store is a **grant**, not a cache — it outranks nothing and needs no env var to work.
- Approval also mirrors into a configured allowlist when one exists, so the allowlist stays the visible record.
- With no store entry and no allowlist, an unknown sender is handled by the **DM policy**, next section.

## 2. DM policy for strangers

`_get_unauthorized_dm_behavior` resolves in this order: explicit per-platform `unauthorized_dm_behavior` in
config → Email defaults to `ignore` → explicit non-default global → adapter `dm_policy` (`pairing` → `pair`,
`allowlist`/`disabled` → `ignore`) → any configured allowlist → `ignore`, else `pair`.

- `pair`: the stranger gets a one-time 8-character code (1-hour TTL, one request per 10 min, max 3 pending per
  platform) that the operator approves. This is the default on a fresh install.
- `ignore`: silent drop. This is what you get after adding any allowlist, which is why adding one changes
  behaviour for people the owner did not name.
- `decline`: one polite refusal per sender per day.

## 3. Pairing store layout

Resolved per call by `_default_pairing_dir()` → `get_hermes_dir("platforms/pairing", "pairing")`, so:

- active: `$HERMES_HOME/platforms/pairing/` — `telegram-approved.json`, `telegram-pending.json`,
  `_rate_limits.json`, `.lock`.
- legacy: `$HERMES_HOME/pairing/` — merged into the active dir at store construction.
- profile-scoped: `$HERMES_HOME/profiles/<name>/platforms/pairing/` when a profile is active.

`telegram-approved.json` maps `user_id → {user_name, approved_at}`. A moved or replaced HERMES_HOME therefore
loses every approval, and the symptom is not an error — it is a stranger-style pairing flow or silence.

Reads go to disk under a lock on every check, so a CLI-side approval applies to the next message in a running
gateway. Writes from env, by contrast, are frozen at process start (see SKILL.md pitfalls).

## 4. Queue semantics on reconnect

- Long-poll mode: no webhook, `getWebhookInfo.url` empty. The gateway holds an `ESTABLISHED` TLS connection and
  advances the update offset itself.
- `platforms.telegram.extra.drop_pending_on_cold_boot: true` (default) logs
  `Cold boot: dropping Telegram updates queued while offline` and discards everything sent while the gateway was
  down. That is the usual explanation for "I messaged it and it never answered" on a box where the gateway
  restarts often. Turning it off replays the backlog at next start, including stale requests — an owner decision.
- Hot reconnects (network error, not cold boot) resume from the stored offset and do not drop.
- The adapter walks fallback IPv4 literals (`149.154.166.110`) via DNS-over-HTTPS when `api.telegram.org`
  times out, logging `Sticky Telegram path … failed` / `transport recovered`. Self-healing noise, not a fault.

## 5. One poller per token

Two processes calling `getUpdates` on the same token fight over the offset and produce intermittent 409s; one of
of them silently starves. Identify pollers by command line, not by process name, and keep exactly one
`gateway run`. Interactive `-m hermes_cli.main` sessions are unrelated to the poll.
