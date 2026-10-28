#!/usr/bin/env python
"""Headless Telegram managed-bot setup for Hermes.

Creates a user-owned child bot through the Nous onboarding service (no BotFather token to paste),
prints the deep link the user must open, polls until the bot exists, then writes TELEGRAM_BOT_TOKEN
and TELEGRAM_ALLOWED_USERS into the active HERMES_HOME .env.

Run it DETACHED (see mitra-tooling-standards, "Long-lived helper processes") with the interpreter the
live gateway uses, and poll the JSON-lines events file it writes.

    python telegram_managed_setup.py [events_file]
"""
import json
import os
import sys
import time

TREE = os.environ.get("HERMES_TREE", r"C:\Users\aniru\Documents\mitra-hermes-staging\vendor\hermes-agent-main")
os.environ.setdefault("HERMES_HOME", os.path.join(os.environ.get("LOCALAPPDATA", ""), "MitraHermesAgent"))
sys.path.insert(0, TREE)

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.environ["HERMES_HOME"], "cache", "scratch", "telegram_setup.json"
)


def emit(**kw):
    with open(OUT, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": time.time(), **kw}) + "\n")
        fh.flush()


from hermes_cli.telegram_managed_bot import (  # noqa: E402
    create_pairing,
    poll_pairing_result_once,
    is_valid_telegram_bot_token,
)

pairing = create_pairing()
if pairing is None:
    emit(event="error", error="onboarding_service_unreachable")
    raise SystemExit(1)
emit(event="pairing", deep_link=pairing.deep_link, suggested=pairing.suggested_username,
     expires_at=pairing.expires_at)

deadline = time.time() + 600
while time.time() < deadline:
    try:
        res = poll_pairing_result_once(None, pairing)
    except Exception as exc:  # transport hiccup == not ready yet
        res = None
        emit(event="poll_error", error=str(exc)[:200])
    if res is not None and is_valid_telegram_bot_token(res.token):
        from hermes_cli.config import save_env_value

        save_env_value("TELEGRAM_BOT_TOKEN", res.token)
        if res.owner_user_id:
            save_env_value("TELEGRAM_ALLOWED_USERS", str(res.owner_user_id))
        emit(event="connected", bot_username=res.bot_username,
             owner_user_id=res.owner_user_id, token_saved=True)
        raise SystemExit(0)
    time.sleep(2)
emit(event="timeout")
raise SystemExit(1)
