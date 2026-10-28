# Pairing messaging platforms from a non-interactive session

Use when connecting or repairing a gateway platform (WhatsApp, Telegram, Signal, …) from a session
that cannot answer a wizard prompt — a gateway-served CLI, a cron run, an agent turn.

## 0. The setup wizards need a real TTY

`hermes whatsapp`, `hermes whatsapp-cloud` and `hermes gateway setup` call `_require_tty()` and exit
without a terminal. Do not pipe stdin at them. Drive the layer underneath (bridge.js, the Telegram
onboarding client) and write the same `.env` keys the wizard would have written.

## 1. Run the subcommand with the interpreter the LIVE gateway uses

The `hermes` on PATH or `./hermes` in a checkout can be a different install from the running
gateway, and can fail with `no dependency environment is committed for this install` or a missing
module (`ruamel`). Resolve the real one first:

- `$HERMES_HOME/gateway.pid` / `gateway_state.json` carry the gateway's `argv` and its `hermes_home`.
- Cross-check the live process:
  `powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name like '%python%'\" | Select ProcessId,ExecutablePath,CommandLine | Format-List"`

Then run `"<ExecutablePath-from-argv>" -m hermes_cli.main <subcommand>` with `HERMES_HOME` exported to
that same home. Read-only subcommands (`gateway status`, `--help`) are safe while the gateway runs;
anything that restarts it is not (see §4).

## 2. WhatsApp (built-in Baileys bridge)

**Group use forces `mode=bot`.** In `self-chat` mode the bridge drops every non-self sender
(`self_chat_mode_rejects_non_self`), and it drops *all* `fromMe` group messages in every mode
(`from_me_group`). So a self-chat pairing can never answer in a group, and the paired account's own
group messages never reach the agent either — for a group bot, pair a dedicated number and add that
number to the group, then have participants (or a second account of the owner) message it.

**Prefer the pairing code over the QR.** The QR is re-emitted roughly every 20 seconds and each new
code invalidates the previous one, so a QR rendered to a PNG and handed to the user is stale before
they can open the file. `sock.requestPairingCode(<digits>)` returns an 8-character code that stays
valid for minutes and is entered at *Linked Devices → Link with phone number instead*. Use
`scripts/whatsapp_pair_code.mjs`.

Steps:

1. `npm install --no-audit --no-fund` inside `<tree>/scripts/whatsapp-bridge` — the bridge ships
   without `node_modules`. Ignore the `install-scripts not yet covered by allowScripts` warning;
   baileys' preinstall is only an engine check.
2. Launch the pairing process **detached** (see `mitra-tooling-standards`, "Long-lived helper
   processes"), writing JSON lines to a file, and read the code out of it.
3. Give the user the code plus the exact tap path. Ask for the phone number with country code,
   digits only.

Pitfalls:

- **A fresh code is not the fix for "it is not working".** Before issuing another QR or pairing code,
  read the helper's JSON log (events, `closed` reason), the session dir, and the gateway log: the real
  causes are a socket killed mid-handshake, `node_modules` never installed, or an already logged-out
  session. Regenerating codes on a dead socket burns the user's patience and looks identical to a
  broken product.
- **Never kill or restart the pairing socket while the user is typing the code.** If the socket dies
  before creds are flushed, WhatsApp answers `401 Logged out` on the next connect and the
  `creds.json` it already wrote (`registered: true`) is dead. Recovery is to wipe the session dir and
  pair again — so verify liveness before handing the code over.
- Verify the pair properly: `creds.json` shows `registered: true` **and** a normal bridge start does
  not log `❌ Logged out` **and** `curl http://127.0.0.1:<bridge_port>/health` answers.
- Session dir is `$HERMES_HOME/platforms/whatsapp/session`; a populated legacy
  `$HERMES_HOME/whatsapp/session` shadows it.
- Group intake is gated separately from DMs: `WHATSAPP_GROUP_POLICY` (`pairing` default forwards
  nothing; `open` or `allowlist` + `WHATSAPP_GROUP_ALLOWED_USERS=<group JIDs>` admit groups) and
  `WHATSAPP_REQUIRE_MENTION=true` to answer only @mentions.

## 3. Telegram

**Managed bot — no BotFather, no token pasted into chat.** The Nous onboarding service creates a
user-owned child bot:

1. `create_pairing()` (`hermes_cli.telegram_managed_bot`) → returns `deep_link` (+ expiry, ~10 min).
2. Print the deep link to the user immediately; they open it in Telegram and tap *Create Bot*.
3. Poll `poll_pairing_result_once(None, pairing)` until the returned token matches Telegram's token
   shape, then `save_env_value("TELEGRAM_BOT_TOKEN", token)` and
   `save_env_value("TELEGRAM_ALLOWED_USERS", str(owner_user_id))`.

`scripts/telegram_managed_setup.py` runs that whole flow headless and appends JSON events to a file
you can poll.

Manual fallback: `TELEGRAM_BOT_TOKEN` + `TELEGRAM_ALLOWED_USERS` (numeric id, not username). Validate
the token before saving it — `curl -s "https://api.telegram.org/bot<token>/getMe"` returns `ok: true`
plus the bot `username`, which is what you quote back to the user.

**Install the adapter extra into the venv the gateway actually runs from.** A token alone is not
enough: the log shows `platform_registry: Platform 'Telegram' dependencies missing`, then
`requirements not met` and `adapter creation failed`, and `gateway_state.json` holds
`{"state": "fatal", "error_code": "adapter_unavailable"}`. Fix with
`uv pip install --python <that venv> "python-telegram-bot[webhooks]==22.8"` (the `telegram` extra in
pyproject.toml). Install `fastapi` + `uvicorn` as well when a restart dies with `Web UI requires
fastapi and uvicorn` — the gateway warms a web mount at startup and exits when the import fails.

**Authorize the owner.** With no env allowlist the first DM returns a pairing code. Approve it with
`python -m hermes_cli.main pairing approve <platform> <code>` — the platform argument is mandatory
(`pairing approve <code>` alone errors with `the following arguments are required`). `pairing list`
shows approved users and pending requests; approval applies on the sender's next message, no restart
needed.

Groups: BotFather privacy mode is ON by default, so the bot only sees `/commands` and replies to
itself — turn privacy off **and remove+re-add the bot to the group** (the privacy state is cached at
join), or promote it to group admin. Then add the group id to `TELEGRAM_ALLOWED_CHATS` /
`TELEGRAM_GROUP_ALLOWED_CHATS` and set `require_mention: true` to answer only when addressed.

## 4. Enabling and restarting

Platform adapters are constructed at gateway start; writing `.env` does not hot-add them. Finish with
a gateway restart — but that kills the process serving the current session, so schedule it and let the
reply land first.

Delayed restart pattern (survives the session it is about to kill): write a `.cmd` that waits, then
runs the restart with the live venv, and launch it detached.

```
@echo off
timeout /t 20 /nobreak >nul
set "HERMES_HOME=<home>"
"<live venv python>" -m hermes_cli.main gateway restart > <log> 2>&1
```

```
powershell -NoProfile -Command "Start-Process -FilePath 'cmd.exe' -ArgumentList '/c','<that .cmd>' -WindowStyle Hidden"
```

Verify by reading, not by assuming: `gateway_state.json` → `platforms.<name>.state == "connected"`,
and the gateway log line `✓ <platform> connected`. A `fatal` / `adapter_unavailable` state means the
adapter-extra install above never landed.

## 5. Stop the gateway restarting under the user

A gateway auto-started by a CLI client runs with `--idle-exit` plus
`gateway.unmanaged_idle_exit_seconds` (600 by default): with no adapters, clients or cron work it
exits, the client relaunches it, and the user sees "Gateway disconnected; turn outcome is unknown"
repeatedly — which reads to them as the bug they were reporting. Two durable fixes:

- `python -m hermes_cli.main config set gateway.unmanaged_idle_exit_seconds 0` — it can no longer
  idle-exit (log line to look for: `exits after 600s with no clients, adapters, cron/kanban work`).
  Connecting any platform adapter also keeps it alive.
- `gateway install --start-now --start-on-login --if-missing` for supervised start. On Windows the
  Scheduled Task route needs UAC; declining it falls back to a Startup-folder
  `Hermes_Gateway_*.vbs` login item. Say which one you got — a Startup item starts at login, it is
  not a boot-time service, and claiming otherwise is a lie the user will discover.

While diagnosing a platform, restart at most once per fix and find the cause first (missing module,
missing adapter extra, logged-out session). Every restart drops the user's session, so a restart loop
is indistinguishable from a broken gateway.
