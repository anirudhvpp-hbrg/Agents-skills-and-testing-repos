#!/usr/bin/env bash
# Telegram channel health for the Mitra Hermes gateway.
# Read-only: sends no message and calls no getUpdates, so it cannot disturb the poller.
# Usage: bash scripts/telegram_health.sh
set -uo pipefail

H="${HERMES_HOME:-C:/Users/aniru/Documents/MitraData/MitraHermesAgent}"
echo "HERMES_HOME: $H"

# 1. Token identity (authoritative bot username).
if [ -f "$H/.env" ]; then
  set -a; . "$H/.env" 2>/dev/null; set +a
fi
if [ -n "${TELEGRAM_BOT_TOKEN:-}" ]; then
  me=$(curl -s --max-time 20 "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getMe")
  case "$me" in
    *'"ok":true'*)
      user=$(printf '%s' "$me" | sed -nE 's/.*"username":"([^"]+)".*/\1/p')
      id=$(printf '%s' "$me" | sed -nE 's/.*"id":([0-9]+).*/\1/p')
      echo "bot:            @$user (id $id) — token valid"
      ;;
    *) echo "bot:            TOKEN REJECTED — $me" ;;
  esac
  wh=$(curl -s --max-time 20 "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getWebhookInfo")
  url=$(printf '%s' "$wh" | sed -nE 's/.*"url":"([^"]*)".*/\1/p')
  pend=$(printf '%s' "$wh" | sed -nE 's/.*"pending_update_count":([0-9]+).*/\1/p')
  echo "webhook:        url='${url:-?}' pending=${pend:-?} (empty url = long-poll mode)"
else
  echo "bot:            TELEGRAM_BOT_TOKEN missing from $H/.env"
fi

# 2. Gateway process + claimed platform state.
pid=$(sed -nE 's/.*"pid"[[:space:]]*:[[:space:]]*([0-9]+).*/\1/p' "$H/gateway.pid" 2>/dev/null | head -1)
echo "gateway pid:    ${pid:-unknown}"
if [ -n "$pid" ] && powershell.exe -NoProfile -Command "if (Get-Process -Id $pid -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }" >/dev/null 2>&1; then
  echo "gateway process: alive"
else
  echo "gateway process: NOT RUNNING"
fi
if [ -f "$H/gateway_state.json" ]; then
  tg=$(tr -d '\n ' < "$H/gateway_state.json" | sed -nE 's/.*"telegram":\{([^}]*)\}.*/\1/p')
  echo "claimed state:  ${tg:-<telegram absent from state file>}"
  echo "                (updated_at is the last state change, NOT a heartbeat)"
fi

# 3. Liveness: an established external TLS socket is the only proof the poll is open.
if [ -n "$pid" ]; then
  ext=$(netstat -ano 2>/dev/null | awk -v p="$pid" '$5==p && $4=="ESTABLISHED" && $0 !~ /127\.0\.0\.1/')
  if [ -z "$ext" ]; then
    echo "poll socket:    NONE — adapter is not polling, whatever the state file says"
  else
    echo "poll socket:    $(printf '%s\n' "$ext" | grep -c '149\.154\.') connection(s) to Telegram API"
    printf '%s\n' "$ext" | grep '149\.154\.' | head -2 | sed 's/^/                /'
  fi
fi

# 4. Sender approvals (per-message read, so no restart needed to apply).
appr="$H/platforms/pairing/telegram-approved.json"
if [ -f "$appr" ]; then
  ids=$(grep -o '"[0-9]\{5,\}"' "$appr" 2>/dev/null | tr -d '"' | sort -u | paste -sd, -)
  echo "approved ids:   ${ids:-none}"
else
  echo "approved ids:   none ($appr missing — every sender is a stranger)"
fi

# 5. Inbound evidence: the only proof the receive leg works.
echo "last inbound:"
last=$(grep 'inbound message: platform=telegram' "$H/logs/gateway.log" 2>/dev/null | tail -3 | cut -c1-150)
if [ -n "$last" ]; then
  printf '%s\n' "$last" | sed 's/^/                /'
else
  echo "                (never — inbound leg unproven)"
fi

# 6. Refusals and cold-boot drops explain silence that no auth check catches.
echo "recent refusals/drops:"
grep -E 'Unauthorized user: .*telegram|Cold boot: dropping Telegram updates' "$H/logs/gateway.log" 2>/dev/null | tail -3 | cut -c1-150 | sed 's/^/                /'

echo
echo "Next: mitra send --to telegram \"<text>\" proves outbound; ask the owner to reply to prove inbound."
