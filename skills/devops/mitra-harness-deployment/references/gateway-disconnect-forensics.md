# Gateway mid-turn disconnects: forensic procedure

Use when a client prints `Gateway disconnected; turn outcome is unknown`, a reply
vanishes mid-turn, or the user says this keeps happening. Work the steps in order;
Step 0 and Steps 1–2 decide whether the rest is even relevant.

Never restart the gateway to "fix" the symptom from inside a live session: the restart
kills every in-flight turn on the host, including the one that issued it.

## Step 0 — did the gateway restart at all? (the provider branch)

Half of these complaints are not disconnections. The client's socket reader writes that
message itself whenever its websocket closes (`hermes_cli/gateway_client.py`, `GatewayClient._read`:
the `finally` block fails every pending call with `Gateway disconnected; turn outcome is
unknown`), so the sentence proves only that the client stopped hearing from a socket — not
that the gateway died.

Decide with two probes before anything else:

```bash
python -c "import datetime;ts=[float(x) for x in open('$HERMES_HOME/gateway-starts.log').read().split()];print('starts:',len(ts));print('last:',datetime.datetime.fromtimestamp(ts[-1]))"
powershell -NoProfile -Command "Get-CimInstance Win32_Process | ? { \$_.CommandLine -match 'hermes_cli.main gateway run' } | Select ProcessId,CreationDate | fl"
```

One start, one pid, and a birth time matching the last start = **nothing restarted**. Do not
open Steps 2–4; there is no launcher to find. Run the provider branch below instead.

### Classify the failure, then say which is which

```bash
cd "$HERMES_HOME/logs"
grep -oE "error_type=[A-Za-z]+" errors.log | sort | uniq -c | sort -rn          # taxonomy
grep "API call failed (attempt 1/3" errors.log | grep -oE "^[0-9-]{10}" | sort | uniq -c   # distinct events per day
grep -oE "provider=[a-z-]+ base_url=[^ ]+ model=[^ ]+ summary=.{0,60}" errors.log | sed -E 's/base_url=[^ ]+ //' | sort | uniq -c | sort -rn | head
grep -c "auto-recovery cycle" errors.log; grep -c "Automatic recovery gave up" errors.log
```

- **Distinct events per day is the number that answers "why does this keep happening".** Attempt-1 lines only;
every other line is the same failure being retried and counted twice. Single digits per day is normal noise and
reads as "constant" only because each one costs a whole turn.
- **`HTTP 429` / `rate limit`** = the account's quota for that model, not the line. Premium models hit it first.
- **`HTTP 200: Overloaded`** is a provider-side overload delivered *inside* the stream as an error object. Read it
  as a refusal despite the 200; it is not a success with a warning.
- **`APIConnectionError` / `Request timed out` / `can't reach the model provider`** = the line or the provider's
  edge, not the model.
- **`Cloud Code Assist error: 404`** on an antigravity model id = wrong or retired id, never retryable. Check the
  advertised id list before blaming anything else.
- **`Automatic recovery gave up` = 0** means the ladder never exhausted: the harness was still retrying when the
  user lost patience or the client dropped. That is a UX fact worth saying out loud.

### Why the two messages arrive together

One stall, two reporters:

1. A transient provider error retries 3x, then enters the auto-recovery ladder —
   `auto_recovery_cycles: 5` (`hermes_cli/config_defaults.py`, `agent/agent_init.py`) with backoff between cycles.
2. The ladder's wait is **interruptible** (`agent/turn_recovery_autorecover.py`). Any interrupt during it returns
   exactly `Operation interrupted: waiting for the provider to recover (cycle N/5)`. A queued user message does it;
   so does the client's socket dying.
3. The client's reader turns the closed socket into `Gateway disconnected; turn outcome is unknown`.

So a turn that shows *both* lines was interrupted while waiting on the provider — not a gateway kill plus a
provider fault. Reporting them as two separate incidents is the fastest way to be wrong.

### Rule out a stalled event loop, honestly

A gateway whose loop is blocked stops answering websocket pings and looks identical from the client. Test it with
log-time gaps during active turns, not with CPU:

```bash
python - <<'PY'
import re,datetime
for f in ('gateway.log','agent.log'):
    ts=[datetime.datetime.strptime(m.group(1),'%Y-%m-%d %H:%M:%S') for m in (re.match(r'(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)',l) for l in open(f,encoding='utf-8',errors='ignore')) if m]
    print(f, sorted(((int((b-a).total_seconds()), b.strftime('%H:%M:%S')) for a,b in zip(ts,ts[1:])), reverse=True)[:5])
PY
```

A multi-minute gap that lands in an idle hour is nothing. A gap that lands mid-turn is a real stall and belongs in
the answer as such.

### Is the line itself flaky?

The Telegram transport is a free independent probe of the same network, and it logs every failure:

```bash
grep -h "Telegram API transport recovered\|Dual-stack api.telegram.org path failed" gateway.log | grep -oE "^[0-9-]{10}" | sort | uniq -c
for i in 1 2 3 4 5; do curl -s -o /dev/null -w "%{http_code} dns=%{time_namelookup} conn=%{time_connect} tls=%{time_appconnect}\n" --max-time 8 https://<provider-host>/v1/models; done
```

Failures of that pair on most days while provider errors cluster in the same hours means the drops are the line,
not the model — say it that way, with the per-day counts. A clean `curl` now proves only that the line is fine
*now*; it never disproves episodic drops.

### The fix that actually removes the outage

Check for a declared fallback before proposing retry or keepalive tuning:

```bash
grep -nE "fallback|auto_recovery" "$HERMES_HOME/config.yaml"
```

Absent, the harness says so in its own words — `main provider <p> is unavailable and no fallback_chain /
fallback_providers is configured — refusing to guess another logged-in provider` (`agent/auxiliary_client`). One
provider hiccup then ends the turn. Declaring a fallback chain is the single highest-leverage change; it is config,
reversible, and it converts a dead turn into a model switch. Offer that, not a retry-count change, and name the
measurement that proves it (same per-day event count, fewer dead turns).

## Step 1 — killed, crashed, or planned?

```bash
cd "$USERPROFILE/Documents/MitraData/MitraHermesAgent/logs"          # or $HERMES_HOME/logs
python -c "import datetime;ts=[float(x) for x in open('../gateway-starts.log').read().split()];print(len(ts));print('\n'.join(datetime.datetime.fromtimestamp(t).strftime('%m-%d %H:%M:%S') for t in ts[-15:]))"
grep -c "exited UNCLEANLY" gateway.log
grep -c "Gateway stopped"    gateway.log
grep "exited UNCLEANLY" gateway.log | tail -8
```

Read the last line of each entry as one of three things:

| Evidence | Meaning | Next |
|---|---|---|
| `exited UNCLEANLY …` plus an `Application Error` event for the same pid and a `CrashDumps\python.exe.<pid>.dmp` | Native crash: the interpreter died inside a handler-less path, so no traceback exists and never will | Step 1b, then Step 1c |
| `exited UNCLEANLY …` plus a `System` 1074/6006 within a couple of minutes | The host shut down | Benign; count it and move on |
| `exited UNCLEANLY (no exit path ran — SIGKILL / OOM / VM death, or a process kill issued by the agent or one of its descendants)`, `suspected_oom=False last_mem=None`, and no event either way | Force-killed. No traceback exists. | Step 2 — find the second launcher |
| `Shutdown phase: … drain timed out … active_at_start=N` then `Gateway stopped` | Planned stop that ate N live turns | Say so; batch restarts |
| `asyncio.run.SystemExit` with `code` in `gateway-exit-diag.log` | Real crash | Fix that code path |

A count comparison is the fastest verdict for the user: kills vs clean exits since the
last boot. Lead the reply with those two numbers.

Epoch gaps in `gateway-starts.log` under about five minutes mean a **launcher** is
firing, not a person. A person restarts when something looks broken; a loop restarts on
a timer.

### Step 1b — classify each entry before explaining it

The ledger line says only that no shutdown path ran. Windows knows which of the three it was:

```powershell
# Write this to the scratch dir and run: powershell -NoProfile -ExecutionPolicy Bypass -File <path>
# A powershell -Command one-liner from bash cannot carry $_ or $env: in double quotes — bash
# expands them ("$_" becomes the previous command's last argument) and PowerShell then fails to parse.
$since = (Get-Date).AddDays(-10)
Get-WinEvent -FilterHashtable @{LogName='Application';ProviderName='Application Error';StartTime=$since} |
  ForEach-Object { '{0} | {1}' -f $_.TimeCreated, ($_.Message -replace "`r`n", ' ~ ') }   # image, module, offset, pid
Get-WinEvent -FilterHashtable @{LogName='System'; Id=@(1074,6005,6006,41); StartTime=$since} |
  ForEach-Object { '{0} | {1}' -f $_.TimeCreated, $_.Id }                                # shutdown / reboot
Get-ChildItem "$env:LOCALAPPDATA\CrashDumps" -Filter *.dmp |
  Sort-Object LastWriteTime -Descending | Select-Object Name, Length, LastWriteTime -First 12
```

- **Match by pid.** The dump filename carries the same number as the ledger's `pid=`, so a
  crash and its restart can be paired without guessing from timestamps. The entry's own
  `last_heartbeat_at` is typically ~15 s before the death, which dates the death exactly.
- **A fixed fault offset across crashes is one reproducible code path**, not random memory
  rot — quote the offset and the module (e.g. `python314.dll+0x78e80`, `0xc0000005`) and say
  what it implies before proposing a fix.
- **Most unclean exits on a laptop are shutdowns.** Cross-check the whole window before
  calling a pattern a defect: a machine that reboots nightly produces one per boot.

### Step 1c — bisect the change before symbolizing the dump

1. `git -C <fork> log --since=<date of the first crash>` and the mtimes of native modules in
   the live venv's `site-packages` (`mitra_rs.pyd` and friends). A native module written hours
   before the first crash outranks the interpreter build as a suspect, and the fact that the
   crashes start on exactly one day is what makes it a regression.
2. **Disable, don't symbolize.** When the Python caller documents a fallback — recall returns
   `[]` on `ImportError: mitra_rs` (`plugins/mitra/shards.py`), so the original scan runs —
   moving that package directory out of the venv is a reversible one-rename test that needs no
   tooling. Re-run the same workload and count the next crash.
3. **Only then the debugger.** `winget install Microsoft.WinDbg`, then
   `cdb -z <dump> -c "!analyze -v; lm; q"`; look for the suspect module in `lm` and in the
   stack. Confirm the debugger is present before promising a dump analysis.
4. **Say which hypothesis is unproven.** A fault inside `python3xx.dll` rather than in the
   extension is consistent with corruption caught later, but consistent is not proven; offer
   the test and label the mechanism as a hypothesis.

## Step 2 — inventory every launcher

There is more than one, always: the CLI/TUI auto-start, a scheduled task, and often a
Startup supervisor. Any of them can start a second gateway.

```bash
powershell -NoProfile -Command "Get-ScheduledTask | ? {\$_.TaskName -match 'mitra|hermes|gateway'} | % { \$i=Get-ScheduledTaskInfo \$_; '{0} | {1} | last={2} | next={3}' -f \$_.TaskName, \$_.State, \$i.LastRunTime, \$i.NextRunTime }"
powershell -NoProfile -Command "Export-ScheduledTask -TaskName '<name>'"        # the XML, not the object view
ls -la "$APPDATA/Microsoft/Windows/Start Menu/Programs/Startup"
powershell -NoProfile -Command "Get-CimInstance Win32_Process | ? { \$_.CommandLine -match 'gateway_supervisor|gateway run' } | Select ProcessId,CreationDate,CommandLine | fl"
```

- **`Get-ScheduledTask | fl Triggers` is useless** — it prints the CIM class name, not the
  delay or repetition. Export the XML; `<RestartOnFailure><Count>` and `<Interval>` are
  what matter.
- **`MultipleInstances=IgnoreNew` does not prevent a storm** when the action is a launcher
  script that returns immediately (`wscript … sh.Run …, 0, False`): the task instance
  finishes at once and is free to fire again, spawning a new gateway each time.
- **A task with only a logon trigger whose `LastRunTime` matches the live gateway's birth
  is being re-run by something** — restart-on-failure, unlock, or an external caller. Say
  which evidence you have and which you do not; the Operational task log is often
  disabled, so run counts may simply be unavailable.
- **A stale guardian is not a guardian.** `supervisor.pid` naming a dead pid means nothing
  is watching; check the pid, do not infer from the file's existence.

## Step 3 — find the home disagreement

```bash
powershell -NoProfile -Command "'user: '+[Environment]::GetEnvironmentVariable('HERMES_HOME','User'); 'machine: '+[Environment]::GetEnvironmentVariable('HERMES_HOME','Machine')"
cat "$HERMES_HOME/gateway.pid"; cat "$HERMES_HOME/gateway_state.json"
ls -la "$USERPROFILE/Documents/MitraData/hermes" "$USERPROFILE/Documents/MitraData/MitraHermesAgent"
which -a mitra hermes
```

The mechanism: the client boots, asks the host record which home the live gateway was
launched from, and refuses to attach when the answers differ (`profile_mismatch`). It then
runs `gateway run --replace`, which TerminateProcesses the incumbent — the `exited
UNCLEANLY` line above, and the client's stream dies with "outcome unknown". Every boot
logs the refusal again, so the symptom repeats indefinitely.

A second root that contains `gateway-service/Hermes_Gateway.vbs`, `gateway.pid` and
`gateway-starts.log` is a **complete second install that has started a gateway**, not a
stray folder. File timestamps on those three name when it happened. Several `mitra` /
`hermes` shims on PATH make this easy to reproduce: the one that does not carry
`HERMES_HOME` silently resolves the default home.

## Step 4 — repair, in this order

1. **One home.** Set `HERMES_HOME` at User scope to the live root, so no launcher falls
   back to the default. Reversible, and it fixes the attach test for every launcher at once.
2. **Retire the other root's gateway service.** Zip `gateway-service/`, `gateway.pid`,
   `gateway.lock` and `gateway_state.json` from the stale root into the Pruning folder with
   a manifest. Never delete (`#own.bulk` — itemise first, get his approval, move only).
3. **One launcher.** Keep the scheduled task or the supervisor, not both, and zip the
   other's shortcut/registration. Two restarters produce a storm even after the env fix,
   because each one that finds "no gateway" starts another.
4. **Verify over time, not at once:** no new `exited UNCLEANLY` line across a full turn plus
   one deliberate restart, exactly one gateway pid, `gateway-starts.log` not growing.

## Step 5 — the sessions the kill left behind

Use when the user says sessions are "acting rogue", keep working, or look live with no
message from them. A force-kill runs no cleanup path, so the bookkeeping outlives the
process and every session list keeps rendering it as in-flight.

```bash
python - <<'PY'
import sqlite3
c=sqlite3.connect(r"file:C:\Users\<user>\AppData\Local\MitraHermesAgent\state.db?mode=ro",uri=True)
c.row_factory=sqlite3.Row
for r in c.execute("select id,title,message_count,tool_call_count,last_activity_at,last_activity_description from sessions where archived=0 order by last_activity_at desc limit 10"): print(dict(r))
for r in c.execute("select conversation_id,holder,acquired_at,expires_at from session_turn_leases"): print(dict(r))
PY
grep "Native session startup recovery" gateway.log | tail
grep "inbound message" gateway.log | grep "<session-chat-id>"
```

- `last_activity_description = receiving stream response` plus a `session_turn_leases`
  holder naming a **dead** pid is a frozen turn: the client was killed mid-stream and the
  terminal event was never written. Leases expire but the rows are not removed.
- **Decide with message timestamps, not with the status field.** Count messages after the
  kill time: zero means nothing has run since, and the session is not acting. Lead the
  reply with that count and the last message's time.
- The resume path is deliberate, not a bug to explain away: `_recover_unclean_sessions()`
  resumes a marked turn **once per boot** (`gateway/run_startup.py`), so N kills give N
  windows in which a parked session re-runs its old instruction with no new user message.
  `Native session startup recovery <key>: not_found` means recovery looked, found no runtime
  to re-enter, and left the session stuck — still a candidate next boot.
- **Before calling a session destructive, read its own `tool_calls` payloads** out of
  `messages.tool_calls` (JSON): list `write_file` `path` values and grep its `terminal`
  commands for `mv`, `mkdir`, `rm`, `rename`. Scratch writes and read-only scans are not
  damage, and naming which is which is the answer.
- Releasing the orphan leases and marking the rows stopped is a `state.db` write: back up
  the affected rows, then ask before doing it. The durable fix is the kill loop — no kill,
  no orphan marker.

## Pitfalls

- **The "disconnect" sentence is written by the client, not the server.** It appears whenever the
  websocket closes, including when the gateway is healthy and merely quiet during a provider retry. Verify a restart
  before diagnosing one.
- **A session row is not a process.** `receiving stream response` records the last thing
  the writer wrote, not work still happening; verify against message timestamps and live
  pids before telling the user a session is running on its own.
- **WScript cannot be trusted to hand `HERMES_HOME` to the child.** Writes through
  `sh.Environment("PROCESS")` followed by `sh.Run` are not reliably inherited; a launcher
  can look correct and still produce a child that believes it is in the default home.
  Verify from the child's own record (`gateway_state.json`, `gateway.pid`), never from the
  script text.
- **A supervisor that decides liveness from `gateway.pid` alone restarts a healthy host
  every check interval** — a booting launcher writes its own pid and exits, leaving a dead
  record that looks like a crash. Liveness must come from the serving probe (control
  socket / ready endpoint), not from the pid record.
- **Do not report "the model crashed" unless a traceback says so.** The lifecycle ledger
  states which of killed/crashed/planned happened; quote it. Likewise never report "the
  provider is fine" from one clean `curl` — episodic drops look perfect between drops.
- **Two installs on one host is the recurring root cause of every "it disconnected again".**
  When a fix involves a second home, name it explicitly in the reply, with the path.

## Reply shape for this class

Verdict sentence with the counts. For a restart: "it is not crashing — 15 kills against 1 clean exit". For the
provider branch: "nothing is crashing; the gateway has run N hours on one pid, and the pair of messages is one
stall reported twice — K real provider failures a day, 0 gave up." Then the evidence chain with one file/line per
claim, then the repair as numbered reversible steps, then a single question asking for the go-ahead.

When the complaint is "sessions are acting rogue", sentence one is the count and the time
("nothing has run in either since 13:34; the last message in each is 13:34:24 and
13:34:38"), then the state that makes them look live, then what they actually wrote or
moved — by name — and finally the one action you need his word for.
