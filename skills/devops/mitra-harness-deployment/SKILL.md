---
name: mitra-harness-deployment
description: Use when deploying, repairing or diagnosing the harness.
---

# MITRA Harness Deployment and Evolution

This skill governs how the MITRA harness (the "Body") is updated and synchronized across a fleet of devices, distinguishing between "Mind" (Knowledge) and "Body" (Infrastructure) updates.

## When to Use

- Deploying, updating, moving or repairing the harness on this host or another device.
- The user says the agent or "the system" is slow, takes minutes, or got slower than it used to be.
- A turn vanished, a reply never came, or the gateway restarted under a session.
- "Is the harness up to date in git?", "review MITRA end to end", "make it multi-device".
- Installing a capability library, provider plugin, MCP server or connector into the live runtime.
- Not for a Windows shell that paints black, drops icons or pops stray consoles - that is
  `windows-system-diagnostics`. Host-level memory pressure is that skill's `references/memory-and-hang-triage.md`.

## The Core Distinction

- **The Mind (Knowledge):** a **sharded** SQLite brain whose live root is **local** — `C:\MITRA\brain` on the reference host — with `index.db` as the shard registry; shards are `core/{memories,decisions,skills}.db`, `enterprise/<client>.db`, `sessions/<YYYY>.db`, `chunks/<corpus>.db`, `graph/{entities,relations}.db`. Every row carries `memory_class`, `subject`, `confidence`, `source_tier`, `ref`. `MITRA_BRAIN_ROOT` decides the root. **Exactly one device writes it; every other device reads.** The synced artefacts are text and cold shards, not the live database: the Markdown mirror (`<root>/sessions/md`) and the archived `.db` tree under `Dropbox\0. AP Persistent AI Brain\Memory SQLite+Vec DB`. A brain that lives inside Dropbox is the state this design replaced — syncing it made every machine a writer and Dropbox the arbiter. It is one file **per shard**, never one monolith, and the old LanceDB fragment folder is legacy rollback only.
- **The Body (Infrastructure):** Stored in Git. Updates are explicit. Changes to core logic, tools, or skill blueprints require a code update and a restart of the agent process.

## Intuitive Update Procedure (The Estate Signal)

To deploy a code or capability update to all devices without manual intervention on every machine:

1. **Develop & Test:** Implement the change in the local harness source.
2. **Commit & Push:** Push the changes to the central GitHub repository.
3. **Emit Signal:** Run the following command to notify all other devices:
   `mh signal-update`
   This writes the current commit hash to `Dropbox/MITRA Hermes/estate/system/updates.json`.
4. **Auto-Trigger:** Other agents check this signal on startup or during chat. If a version mismatch is detected, they autonomously trigger the `install.ps1/sh` script in the background.
5. **Finalize:** The user is notified to restart the agent to load the new version.
6. **Prove the signal exists:** find `updates.json` under the Dropbox estate and read the SHA it holds. If the file is absent, fleet updates are manual. Say so in any fleet answer instead of describing the loop as running.

## Tuning & Optimization

- **Recall budget:** prefetch is bounded by a character budget (`RECALL_CHARS`, `RECALL_ITEM_CHARS`, `RECALL_CANDIDATES` in `plugins/mitra/memory.py`), not by an item count. Do not raise it when recall feels thin. First read the recalled block injected into the current turn: if it is mostly corpus fragments (curriculum rows, meeting filler), the defect is library rows sitting in `core/memories`, and a bigger budget only injects more noise. Tuning procedure: `brain-retrieval-tuning`; memory/library split: `mitra-memory-store` `references/target-architecture.md`.
- **Context window:** pin it durably instead of relying on provider discovery:
  `hermes config set model.context_length 1048576` then `hermes config get model.context_length`.
  Provider-resolved lengths are cached in `$HERMES_HOME/context_length_cache.yaml`; the pin wins and survives restarts and profile switches. A model swap can silently shrink the window, so re-check after switching providers.
- **Provider wiring:** the live memory implementation is `plugins/mitra/memory.py`; `plugins/memory/mitra-memlance/__init__.py` is a shim that path-loads it. Edit the implementation only. Keep the whole contract (`get_tool_schemas`, `handle_tool_call`, `sync_turn`, `prefetch`, `queue_prefetch`) — dropping any of them removes tools or session persistence with no error.
- **Prove a code change is live:** `$HERMES_HOME/gateway.pid` holds `argv` and `start_time`; the process must have started after your edit. Then write one fact through the running agent (`memory_add`) and confirm the row landed in the store. Editing the file proves nothing about the running process.

## Diagnosing slow turns ("why is the system slow", "why is the agent slow")

A turn is slow for arithmetic reasons, not moods, and every term is in the harness's own records. Decompose before
naming a cause: `turn seconds ~= api_calls per turn x seconds per call`, and seconds per call grows with the tokens
each call carries. Measure both halves; do not sample CPU and call it a diagnosis.

1. **Turn trend by day** - `$HERMES_HOME/logs/gateway.log*`, lines `response ready: ... time=<s>s api_calls=<n>`.
   Average `time` and `api_calls` per calendar day. Rising `api_calls` means more round-trips (retries, more
   tools, longer tasks); rising `time/api_calls` means a heavier or slower model call.
2. **Context per call** - `state.db`, table `sessions`: `(input_tokens + cache_read_tokens) / api_call_count`,
   grouped by day (`started_at` is a float epoch, not text). `cache_read_tokens` carries most of the prompt, so
   using `input_tokens` alone understates context by 20-30x and hides the real cost.
3. **Worst live sessions** - same table ordered by that ratio. A session holding 150k-270k tokens per call pays
   it again on every one of its 20-100 round-trips; that is the single largest lever.
4. **Instruction weight** - table `system_prompts` (`hash`, `prompt`) holds every distinct system prompt;
   `length(prompt)` shows the drift, and a 17k to 63k char growth is ~12k extra tokens on every call. The per-turn
   skills listing lives in `$HERMES_HOME/.skills_prompt_snapshot.json` (written at start, deleted later, so read it
   inside a live session) and the tool schemas ride along too.
5. **Concurrency** - each live session is a `python -m hermes_cli.main` pair (small parent, 150-250 MB child).
   Count distinct command lines, not process names, and count sessions started hours apart: they are all still
   holding their own history.
6. **Provider health as a count per day, never an impression** - grep `errors.log*` for `502|503|500|timeout|Connection`.
   A *falling* error count while turns get slower rules the provider out; say so explicitly instead of blaming it.
7. **Host, only to exclude it** - CPU load, `\System\Processor Queue Length`, `% Disk Time`, free physical memory,
   Defender scan state, power plan. Queue length 0 with a near-idle disk means the machine is not the bottleneck
   however slow the reply felt.

Report in his shape: the turn number and the multiple in sentence one, the trend table next, then the ranked causes
with the figure that proves each, then a short "checked, not the cause" list carrying values, then what you did not
measure. Name the fix together with the measurement that will show it worked, rather than offering it blind.

Full command set, interpretation table and the wrong turns that look right: `references/turn-latency-forensics.md`.
One-shot report: `scripts/harness_latency_report.py`.

## Whole-estate architecture review ("review MITRA end to end", "make it multi-device")

This is an audit, not an essay. Measure first, then design, and keep both in one report file the user can open.

1. **Measure in parallel batches.** Run these together:
   - code: ahead/behind, dirty count, live gateway argv
   - brain: registry rows vs `.db` files on disk; class, tier and `ref`-prefix histograms of `core/memories`
   - mirror: the latest `mirror.log` total vs the manifest
   - cron jobs and scheduled tasks
   - errors.log, top lines by count
   - Tailscale status
   - the update-signal file
   - the Dropbox store vs `_archive`
   Exact probes: `references/estate-architecture-review.md`.
2. **Rank findings by what breaks multi-device use**, not by what is easiest to fix. Each finding gets a number from step 1, the mechanism in one clause, and the fix.
3. **Design in planes:**
   - Body: git
   - Mind: one always-on writer; clients send API calls online, per-device outbox events offline
   - Device State: never synced
   Dropbox carries text and cold snapshots only.
4. **Lay out the hub/substrate options as a table** scored on cost, AI connectivity, Win/Mac/Android coverage and data locality. Name the trade-off in one sentence. He will ask for another option until the trade-off is explicit, and he wants the comparison, not one pick.
5. **Write a plan where every step has a pass test** (an expected string or count). Split the steps that need no decision from the ones that wait on his choice.
6. **End the report with "Not checked"**, listing devices you could not reach and probes you skipped. Probe table and report sections: `references/estate-architecture-review.md`.
7. **Chat reply:**
   - verdict first, 7 ranked findings at most, the target in a few lines
   - the decision question as a numbered list (he answers with a bare number)
   - the report's absolute path
   Change nothing until he says go. He often wants to discuss the design first, and the memory reclassification changes what MITRA "knows".

## Diagnosing "model unavailable (provider failure)"

That notice is a fallback event, not a health probe and not a dead login. The wording is the
classifier's name for a failure it could not classify, shown to the user as if it named the cause.
Start from the fallback, and treat the provider as the cause only after the logs say so.

1. **Confirm the model answers** before reading any log: `mitra --provider <provider> -m <model> -z "Reply with the single word OK."`
   A live answer rules out auth, quota and model retirement in one call.
2. **Find the switch, not the error.** In `agent.log`, grep the session id for `Fallback activated` and for
   the turn-start line. The switch timestamp against the turn-start timestamp tells you whether it fired
   before any API call. `errors.log` having nothing in that window is the finding, not a dead end.
3. **Read who served the turn.** Count `API call #` lines for that session by `model=` across the window. A
   turn that fell back is served entirely by the fallback model, so attribute its work to that model.
4. **Re-count before quoting.** A failure tally stated once, from one grep, gets recounted with a
   deduplicating pattern before it is written into any note or reply. The same log read two ways produces
   two numbers, and the second reading is the one that survives.
5. **Change the log line, not the config, when the reason is absent.** If the fallback line records the
   switch and drops the cause, the smallest fix is to log the reason. A fallback chain in `config.yaml` and
   a gateway restart are separate decisions, and neither is implied by the diagnosis.

## Diagnosing "Gateway did not answer <method>"

This is a client-side RPC timeout, not a gateway crash: the gateway is often still working and finishes the request after the client has given up.

1. **Pair the timestamps.** In `agent.log`, find `ws accepted peer=<port>` and then `ws response send failed peer=<port> ... method=<method>` for the same port. The gap is how long the gateway really took. A `send_failed_after_response` close means the answer was ready but the client had already hung up.
2. **Find the budget.** `hermes_cli/gateway_client.py` sets `DEFAULT_RPC_TIMEOUT` (30 s), and the sync `GatewayConnection.call_tagged` waits budget + 5. Slow verbs get their own entry in `SLOW_RPC_TIMEOUTS`, which `rpc_budget(method, timeout)` reads; both client paths route through it. `session.create` and `session.resume` build a whole agent (plugin discovery, toolset checks, shell snapshot, memory prefetch), so they need minutes, not the default.
3. **Fix the budget for that verb, not the global default.** Raising the default hides real hangs on cheap verbs. Patch the fork and the live workspace copy, then prove it with `python -c "import hermes_cli.gateway_client as c; print(c.__file__, c.rpc_budget('<method>'))"` from the live venv. The budget lives in the client, so newly opened windows get the fix with no gateway restart; windows already open keep the old budget.
4. **Report the slow phase as a separate, open cause.** Read the log lines inside the gap: a co-tenant session running a long tool, a `snapshot bootstrap failed with exit code 124`, or a `prefetch timed out`. Waiting longer handles the symptom; the slow phase is what would bring the error back.

## Diagnosing a restart that killed a turn

When a reply vanishes mid-turn and the user is told "your request was not
processed", decide first whether the gateway restarted at all: one entry in
`gateway-starts.log` and one live pid means nothing was restarted, and the
"Gateway disconnected" line was written by the client's own socket reader. Go to
`references/gateway-disconnect-forensics.md` Step 0 (provider branch) in that case;
the steps below assume a restart and will send you hunting a launcher that does not exist.

Read the
logs before theorising:

- `$HERMES_HOME/logs/gateway.log` — shutdown phases log in order
  (`notify_active_sessions` → `drain` → `all adapters disconnected` → `SessionDB
  close`). `drain ... timed_out=True` with `active_at_start=N` means N turns were
  **killed**, not paused; the next startup logs them as interrupted and recovers.
- `Received UNKNOWN as a planned gateway stop` plus `parent_pid=<pid>` means another
  process requested the stop — usually a second agent session running
  `gateway restart` as part of its own work. **A restart kills every in-flight turn
  in every session, not just the requester's.**
- `$HERMES_HOME/logs/gateway-exit-diag.log` — `gateway.previous_unclean_exit`
  (prior_pid, last_heartbeat_at) and `asyncio.run.SystemExit` with a `code` field.
  That `code` is the real crash reason; it is the line to fix.
- `gateway-starts.log` is bare epoch timestamps of starts — count it to see restart
  frequency before concluding a cause.
- `gateway.lifecycle_ledger: Previous gateway life (pid=…, started_at=…) exited UNCLEANLY
  (no exit path ran — SIGKILL / OOM / VM death, or a process kill issued by the agent or
  one of its descendants)` says only that **no shutdown path ran**. It names three
  different events and never says which: a deliberate kill (second launcher, Step 2), a
  Windows shutdown, or a **native crash** — an access violation inside the interpreter dies
  without running the shutdown handler and writes this identical line, so "no traceback" is
  not evidence of a kill and `suspected_oom=False last_mem=None` rules out OOM only.
  Classify each entry from Windows before explaining any of them: an `Application Error`
  event naming the faulting module and offset plus a `%LOCALAPPDATA%\CrashDumps\<image>.<pid>.dmp`
  is a crash; a `System` 1074/6006 within a minute or two is a shutdown; neither is a kill.
  Match on **pid** — the dump filename carries the number the ledger names — never on time
  alone. Probes and the reading table: `references/gateway-disconnect-forensics.md` Step 1b.
- The force-kill is usually the client's own auto-start: the CLI boot path runs
  `gateway run --replace` (`hermes_cli/gateway.py`), which calls TerminateProcess on the
  incumbent. It only takes that branch when it cannot attach, and attach requires the
  running gateway to report the **same** `HERMES_HOME` (`gateway/host_attach._identity_matches`).
  A startup line `Local session … receipt refused: profile_mismatch at owned_receipt`
  (often repeated at every boot) is that disagreement.
- **One HERMES_HOME, one gateway, one launcher — two of any of them kill each other's
  turns.** Check the scope before blaming the model: `[Environment]::GetEnvironmentVariable('HERMES_HOME','User')`
  being empty means any process that does not inherit the launcher's env resolves the
  default home, and a second complete product tree there will start its own gateway on
  the same host. Compare `hermes_home` in `$HERMES_HOME/gateway_state.json` against the
  one in `gateway.pid`; equal file paths are the proof that client and server agree.
  Full inventory of launchers, the kill-vs-crash reading table and the repair order:
  `references/gateway-disconnect-forensics.md`.
- **A force-kill leaves sessions behind that still look live.** The dead process releases
  nothing, so `sessions.last_activity_description` stays `receiving stream response` and
  `session_turn_leases` keeps a row whose `holder` names the dead pid. Crash recovery
  (`_recover_unclean_sessions`, `gateway/run_startup.py`) re-runs a marked turn once per
  boot, which is why a session nobody touched starts working again. Decide with message
  timestamps, not the status field, and read the session's own `tool_calls` payloads before
  calling its work destructive. Probes and the release step:
  `references/gateway-disconnect-forensics.md`.

Rules that follow:

- **Do not restart the gateway to land an environment fix** (`HERMES_HOME`, launcher
  retirement). The running process keeps its stale record until it is replaced, so the fix
  only takes effect on the next start — and restarting it from inside a session severs the
  turn you are answering from. Say that one more replacement is expected, and verify then
  that `gateway_state.json` and `gateway.pid` name the same home.
- Before issuing a restart, say that it drops in-flight turns across all sessions;
  batch restart-needing work into one operation instead of restarting per step.
- Serialise migration/update work against live chat. A long-running job in one
  session that restarts the gateway is the usual co-tenant that eats another
  session's turn.
- When a turn disappears, name the process that requested the stop from the logs.
  Blaming the model or the platform when the evidence says otherwise is worse than
  saying nothing.
- **Split the unclean count by cause, and date the first of each.** One total answers no
  question: 37 unclean exits over a week with 4 native crashes in the last day means the
  crash is new and the rest is history, and reporting the mixed number sends the next
  session after a launcher that was never the problem. Count the whole log file, not the
  tail, then give the split and the first occurrence of each cause.
- **For a real crash, bisect what changed before reaching for a debugger.** `git log
  --since=<date of the first crash>` in the fork plus the mtimes of native modules in the
  live venv's `site-packages`: a `.pyd` or `.dll` written hours before the first crash is
  the cheapest suspect, and a crash that starts on exactly one day is a regression rather
  than rot. When the Python caller has a documented fallback (recall returns `[]` on
  `ImportError: mitra_rs`), moving that package out of the venv is a one-rename test; a
  symbolized dump is the next step. Procedure: `references/gateway-disconnect-forensics.md`
  Step 1c.
- **When asked to agree with an existing diagnosis, re-run every count and correlation
  against the logs first.** Answer in the shape "partly, and here is what changed": what
  holds, what is overstated, and the evidence line for each. Agreeing with a plausible
  diagnosis that the logs contradict costs him the next hour.

## End-user installers (install.ps1 / install.sh, in the repo root)

The fork now ships its own installers: `install.ps1` (`-Dir -Ref -Python -Source -AddToPath -Force -Uninstall`)
and `install.sh` (`--dir --bin --ref --python --source --add-path --force --uninstall`). They stage uv and
CPython 3.13 per-user, build the venv, write `mitra`/`mitrah`/`mh` launchers and verify themselves. Rules that
cost a debugging cycle:

- **The install must be editable (`-e`).** `setup.py` deliberately raises on `bdist_wheel`/`sdist` outside a
  Nix build, so `uv pip install <dir>` (non-editable) always dies in setuptools. Use `uv pip install -e <dir>`
  and keep the checkout where the installer put it (`<Dir>/src`).
- **PowerShell 5.1 + `$ErrorActionPreference='Stop'` turns native stderr into a terminating error.** uv, git
  and tar all write progress there. Route every native call through a helper that relaxes the preference for
  the duration and returns the exit code (see `Invoke-Native` in install.ps1).
- **`install.sh` must be mode 100755 in the index** (`git update-index --chmod=+x install.sh`); 100644 breaks
  `./install.sh` from a fresh clone.
- **The repo is private**, so `raw.githubusercontent.com` one-liners 404 anonymously. The supported path is
  clone-once-then-run-the-installer-from-the-checkout; `--source .` / `-Source .` installs from that checkout
  instead of cloning a second copy into `<Dir>/src`.
- **Verify with the repo's own workflow** (`.github/workflows/installer.yml`: ubuntu, macos, windows runners),
  and remember a push that only touches README/INSTALL does not trigger it (paths filter).
- **Read runs without `gh`.** `gh` is not installed; the Actions REST API with the token already in the
  environment does the same work: `.../actions/runs?per_page=15` gives the history with `conclusion` per run,
  `.../runs/<id>/jobs` gives per-job **and per-step** conclusions (the failing step's name is the whole first
  diagnosis), and `curl -sL .../jobs/<job id>/logs` returns the log text. Redirect that to a file under the
  scratch dir — there is no `/tmp` in this shell — and read the failing step's tail, never the whole log. Job
  logs are the only place the real error text lives: a red X in the UI says nothing about which assertion ran.
- **The workflow's prove-step fails on SIGPIPE, not on the installer.** `set -o pipefail` plus any
  `"$M" <cmd> | grep -q pat` (or `| head -n`) makes a *passing* assertion exit non-zero: grep/head leave at the
  first match, the CLI's next `print` raises `BrokenPipeError` (exit 120), or the shell's own `printf` reports
  `write error: Broken pipe`. Capture first, match in the shell: `out=$("$M" cmd)` then
  `grep -Eq 'pat' <<< "$out" >/dev/null`, and page output with `sed -n '1,20p' <<< "$out"`. Never pipe the CLI
  or the captured string anywhere. Prove the pattern locally against a synthetic 400-line emitter before pushing.
- **A prove-step without diagnostics returns the same red X for a real failure.** One `die()` helper that prints
  the captured output (`printf '%s\n' "${2:0:2000}"`) turns the next run into a one-line diagnosis; without it
  each round trip is a guess.
- **GitHub-hosted Windows runners are already elevated**, and `install.ps1` refuses to run as Administrator by
  design. The workflow must pass the documented escape hatch (`-AllowElevated`), for both the install and the
  `-Uninstall` step — the elevation check sits above the uninstall branch, so the uninstall fails the same way.
  The switch prints a warning that the install lands in the administrator profile; real users should not use it.
- **One push per fix, and name the run that proves it.** Every push re-runs the workflow and every failing run
  notifies the user, so three corrective pushes in ten minutes is a dozen "failed" alerts for one bug — and the
  green run that follows does not retract them. Prove the shell logic locally against a synthetic input first,
  push once, and when reporting success quote the run id, head SHA and timestamp. Say in the same breath that
  alerts for earlier red runs are stale. If the number of notifications he reports does not reconcile with the
  runs you can see, name the part you cannot account for instead of implying he misread his own phone.

## Per-device install and update (MITRA Hermes, the hermes fork)

There are **three installers on this estate and they install different products**. Identify which one the
question is about before running anything:

| Target | Installer | Package | Code |
|---|---|---|---|
| **MITRA Hermes** (the agent in chat, current v5.x) | `mitra-device.sh` (Dropbox `My Mitra Harness/`) | `mitra-hermes` | fork `github.com/anirudhvpp-hbrg/mitra-hermes-agent` |
| MITRA v4 / mitra-harness (earlier, separate product) | `install.ps1` / `install.sh` | `mitra-harness` | `MITRA-v4-development/repos/mitra-v4.git` |
| Upstream Hermes (no MITRA plugins, no mitrasql memory) | `hermes-agent.nousresearch.com/install.sh` | `hermes-agent` | NousResearch repo |

`mitra-device.sh [install|update|status]` is idempotent and verified: clone-or-pull the fork (fast-forward
`merge --ff-only`; a diverged tree is warned about, never clobbered), create a Python **3.13** venv (the
default — `--python 3.14` opts into 3.14, anything older is refused), `uv pip install -e` into it, write a
`mitra` launcher plus `env.sh` exporting `HERMES_HOME` and `MITRA_BRAIN_ROOT`, then probe that
`plugins.memory.mitrasql` imports. Re-run it to
update a device; dependency install is skipped unless `pyproject.toml` changed (`--force` overrides).
It never restarts a gateway — the new code loads on the next start.

Rules that bit during the first fleet install:

- **Python 3.13 or 3.14, never 3.12.** Dependency pins are marked `python_version >= '3.13'`; an
  older venv installs with missing packages (`ruamel`, others) and the agent boots with dead memory.
  The scripts default to 3.13 and refuse anything older. If a device reports "missing dependency"
  right after install, check the venv's python before touching anything else.
- **Bundle installs use a git bundle, not a file copy.** `source.bundle` + `git clone <bundle>` gives the
  device a real checkout at the right commit (correct `vgit.<sha>` identity, and the Dropbox installer can
  later fast-forward it). Copying the working tree instead ships stale build artifacts and a wrong version
  string (`v0.22.2` from an old egg-info) - a clone of the bundle has neither.
- **Never reuse the v4 venv.** `~/MitraHermes/.venv` belongs to mitra-harness (3.12); installing the fork
  into it pollutes that product and yields a half-working agent. Default the fork's venv to a disjoint
  path (`hermes-venv`), same for `HERMES_HOME` (`hermes-home`).
- **The installer's brain default now points at an archive.** `mitra-device.sh` / `mitra-device.ps1` default
  `MITRA_BRAIN_ROOT` to `<home>/Dropbox/0. AP Persistent AI Brain/Memory SQLite+Vec DB`, which after the cutover
  holds no `.db` at its top level — the shards sit in `_archive/<stamp>/`. An install that takes the default
  therefore *succeeds*, probes clean, and starts with an empty brain that never says so. **Always pass
  `--brain` / `-Brain` an explicitly local path** (`~/MitraHermes/brain`), seed it (see
  `references/cross-device-install.md`), and treat the brain path as a required argument of every install.
- **The repo is private.** A new device must authenticate once (credential helper or a token URL) before
  the clone works; the script surfaces this as a clone failure.
- **`mitra-hermes-symbiote` is retired; never install it.** The identity/memory/terraform layer is bundled
  in `mitra-hermes` (`plugins/mitra/`, `plugins/memory/mitrasql/`), so skin `mitra`, `memory.provider:
  mitrasql` and `plugins.enabled: [mitra-hermes]` are defaults in `hermes_cli/config_defaults.py`. An
  environment that still has the old wheel registers both entry points twice (two `memory_search` copies,
  two plugin loads): `uv pip uninstall --python <venv python> mitra-hermes-symbiote`. Check with
  `python -c "import importlib.metadata as m; print([d.metadata['Name'] for d in m.distributions()])"`, and
  pass uv the native path (`C:/...`), never an MSYS `/c/...` one — it reports "No virtual environment found".
- **MSYS path conversion is off in git-bash**, so `git -C /c/Users/...` fails with "cannot change to".
  Convert `/c/x` → `C:/x` for git/uv/python before calling them; `cd` (a bash builtin) still takes `/c/...`.
- **A "complete" bundle restores state before code.** `state\` (config.yaml, .env, skills, cron) is
  copied into HERMES_HOME first, filling only missing files, and the agent install runs second — that way
  the installer's own verification already sees the real model/memory config instead of printing
  "no config.yaml yet — run setup", which sends people through setup twice.
- **Say out loud what a state bundle contains.** The zip carries `.env` (provider keys, bot token), so it
  is not emailable; `auth.json` is deliberately excluded because OAuth refresh tokens are per device and
  two devices sharing one can invalidate each other — sign in again with `login-providers.sh`.
- **Windows gets the native twin, not a bash shim:** `mitra-device.ps1` mirrors the `.sh` (clone-or-pull,
  3.14 venv, editable install, `mitra.cmd`, `env.ps1`, memory probe). Two PowerShell traps are baked in:
  a parameter cannot be named `$Home` (that is the read-only automatic `$HOME`; use `$MitraHome`), and
  `& $python ... | Select-Object -First 1` makes `$LASTEXITCODE` non-zero because the early pipeline stop
  kills the child — capture the output into a variable before checking the code.
- **`irm` needs a URL that serves the file, not the repo** (the fork is private, so raw.githubusercontent
  needs a token). `mitra-serve.ps1` starts a hidden `python -m http.server` over the folder, prints the
  exact `iex (irm ...)` / `& ([scriptblock]::Create((irm ...))) -Action status` commands and records its pid
  for `-Stop`. Any host works unchanged (LAN, Tailscale HTTPS, static host); a bare `iex (irm url)` cannot
  pass flags because the remote text carries a `param()` block.

## The reference host is not a `mitra-device` install

This PC runs the harness in a different shape from every other device: the managed venv's editable finder maps
the packages to the **deployed copy** at
`…\MitraData\MitraHermesAgent\installs\<id>\environments\<hash>\workspace` — `C:\Users\aniru\Documents\MitraHermes\hermes-fork`
is the source of truth, not the imported tree (see the section below) — with `HERMES_HOME=%USERPROFILE%\Documents\MitraData\MitraHermesAgent`,
`MITRA_BRAIN_ROOT=C:\MITRA\brain`, and `mitra` / `mitra-guard` shims that heal the venv before each start.
Running `mitra-device.ps1` here creates a **second** install and a second `HERMES_HOME`, and the older `mitra` on
PATH shadows the new one. Update in place instead:

```bash
cd /c/Users/aniru/Documents/MitraHermes/hermes-fork
git pull --ff-only origin main     # refuses to guess on divergence
mitra-guard check                  # venv still matches the locked package set (nemo-relay METADATA is known noise)
mitra gateway restart              # the commit is not live until this runs
```

Gate it with `python -c "import anyio,tools.mcp_tool;print(anyio.open_process._mitra_console_hidden)"` → `True`:
MCP stdio children on Windows spawn their own console window unless anyio's `open_process` is wrapped, and the
wrapper is installed at `tools/mcp_tool` import, so the flag proves the new code loaded.

Per-device procedure (writer vs reader, exact commands for macOS / Windows / LAN-pull, brain seeding, the
verification gates, rollback): `references/cross-device-install.md`.

## Where the live code actually comes from (check before claiming a change is live)

`mitra` does **not** import from `hermes-fork`. The installed editable finder
(`<venv>/Lib/site-packages/__editable___mitra_hermes_*_finder.py`) maps every package to
`…\MitraData\MitraHermesAgent\installs\<id>\environments\<hash>\workspace`, a **copy** of the tree, not a
junction. So:

- an edit in `hermes-fork` reaches nothing until the same file is written into that workspace (keep both in sync);
  `git status` and a passing local `python -c "import …"` prove nothing about the running product.
- prove the edit is live by starting a process from the *live* venv and printing the module's `__file__`
  (`python -c "import agent.<mod>; print(agent.<mod>.__file__)"`), not by reading the source you just wrote.
- the one-shot CLI (`mitra -z`, `mitra chat`) is a **client**: `hermes_cli/gateway_chat.run_gateway_chat` always
  `connect_gateway()`s to the running gateway, so a turn is executed by that long-lived process. New code that
  only a fresh process would see (a new provider, a new transport) looks "unknown" until the gateway learns it.

### Provider plugins are the exception: they load without a restart

Drop a provider plugin at `$HERMES_HOME/plugins/model-providers/<dir>/` (`__init__.py` + `plugin.yaml`) and a
**running** gateway picks it up on the next lookup — the home layer re-stats its plugin dirs on a miss, so no
restart and no bundled-tree edit is needed. Two limits that cost real time:

- **`plugin.yaml` is required.** Without it the directory is skipped silently. The tell is that
  `mitra auth status <id>` works (it resolves the profile directly) while inference says `Unknown provider`
  (that path reads the registry built from manifests).
- **A *changed* plugin file is not re-imported.** The module name is derived from the home key and the directory
  name, so re-running discovery on the same directory returns the cached module. Ship the fix under a new
  directory name (and leave the old one renamed with a `_` prefix, which discovery skips) when you must change a
  plugin a live gateway already imported.
- Bundled provider code that a plugin imports (`agent/<new_adapter>.py`) is imported lazily at first use, so it
  does load fresh in the running process — a restart is only needed for changes to modules the gateway imported
  at startup.

## Prove an install as a stranger would

An install is only proven from outside: fresh clone of the remote, fresh venv, empty home, no companion
package installed. In the live venv everything passes for the wrong reason (editable install, warm caches, a
retired wheel still registering entry points).

```bash
git clone --depth 1 https://github.com/anirudhvpp-hbrg/mitra-hermes-agent.git repo && cd repo
uv venv --python 3.13 .venv && uv pip install --python .venv -e .
HERMES_HOME="$TMPDIR/probe-home" MITRA_BRAIN_ROOT="$TMPDIR/probe-brain" .venv/Scripts/mitra.exe skin list
```

Acceptance signature — each line has an expected string, not a vibe: `--version` → `Mitra Hermes vgit.<sha>`;
`skin list` → `* mitra ... builtin`; `plugins list` → `mitra-hermes │ enabled │ bundled`; `memory` →
`Provider: mitrasql` with `Status: available`. Then prove the data path with a write→search round trip, keep
`HERMES_HOME`/`MITRA_BRAIN_ROOT` on the scratch tree so the real brain is never touched, and delete that tree
afterwards — including the path the shell rewrote (an MSYS `/tmp/x` handed to a native binary can land on
`C:\tmp\x`).

Hiding a retired companion distribution at the discovery layer, and the full recipe: the `repo-consolidation`
skill, file `references/verify-single-install.md`.

## Relocating the runtime or the Mitra docs ("move Mitra Hermes to <folder>")

Split every relocation request into two moves with different risk. Human-read docs can move now. Live runtime (HERMES_HOME, hermes-fork, staging venvs) moves only through a cutover that runs outside any session on that gateway.

1. **Vet the target before agreeing.** Check that it is local and unsynced. `reg query "HKCU\...\Explorer\User Shell Folders" /v Personal` (and the Downloads GUID) shows where known folders are redirected, and `fsutil reparsepoint query <dir>` rules out a junction. Refuse a sync root (OneDrive, Dropbox) for live state, and say why: open SQLite plus -wal files get locked and conflicted, and on-demand (cloud-only) files can make the interpreter vanish. Flag Downloads for Storage Sense (`StorageSense\Parameters\StoragePolicy`, value `01`=on). When he gives a destination, state agree/disagree with the mechanism first, then act on the part you agree with.
2. **List the target first.** Windows is case-insensitive, so an existing `docs`/`skills` folder collides with your `Docs`/`Skills`. Put moved content in a new, unclaimed subfolder and never overwrite.
3. **Move docs as copy → sha256-verify every file → remove the source.** Recreate the empty source folder and leave a `POINTER.md` there. Put a second `POINTER.md` at the destination root that tables every Mitra piece, moved or not, with its live path and what wires it (registry var, .vbs, task). Report planned/moved/failed/skipped counts.
4. **Update the memory note that names the docs home** in the same turn. Otherwise the next session writes to the old folder.
5. **Runtime cutover is a script he runs with the session closed, plus a plain-steps INSTRUCTIONS.md beside it.** Use modes: `check` (read-only), `run`, `verify`, `rollback`, `retire`. Build the edit list from a fresh inventory, never from the runbook. Grep for full old paths, and also for code that builds the default from `LOCALAPPDATA`, because a grep for the full path misses those. Then copy and sha256-verify. Recreate junctions as junctions. Rewrite the path strings in the new copy. Gate on an import test of the new copy *before* touching any outside reference. Switch with backups. Rename the old trees to `*.pre-move-<id>` and leave a POINTER.md in each. Restart the PC. Retire through `to_delete.py` only after 48 h and a passing verify. Test the rewrite and copy logic in memory and on a scratch fixture before handing it over. The existing script is `Documents\Mitra Hermes\Ops Notes\Cutover\mh_cutover.py`; reuse it. Checklist and pitfalls: `references/runtime-relocation.md`.

## Adding a capability library to the live runtime (in-process senses)

The gateway venv is neither the staging venv nor `venv314`. Resolve it before installing anything: it is the venv
whose `Scripts` sits first on `ORIGINAL_PATH` in the session environment, so `which python` inside a session
points at it. On the reference host that is `MitraData\MitraHermesAgent\installs\<id>\environments\<hash>\venv`.

```bash
which python                                                    # -> <live venv>/Scripts/python(.exe)
uv pip install --python "C:/.../environments/<hash>/venv/Scripts/python.exe" numpy openpyxl python-pptx python-docx lxml
python -c "import numpy, openpyxl, pptx, docx, lxml; print(numpy.__version__)"
```

Rules that cost time:

- **`uv pip install --python` needs a native path** (`C:/...`), never an MSYS `/c/...` one, and the managed venv
  has no `pip` of its own to fall back on.
- **Prove it with a round trip, not an import.** Write and re-read an xlsx, a docx and a pptx, and run one real
  numpy operation. An import only proves the wheel unzipped.
- **No restart is needed.** Site-packages is already on the running gateway's `sys.path` and nothing imports
  these at start, so the next import sees them. Do not restart the gateway "to load" a library.
- **`venv_guard\targets.json` does not cover the managed env**, and `guard.py capture` refuses against it
  (`PROBE_FAIL: yaml`) because the guard's probe imports PyYAML while the fork imports `ruamel.yaml` only.
  Do not install PyYAML to satisfy a probe — nothing in the product uses it. Rollback is a before/after dist
  list plus one `uv pip uninstall --python <venv python> <pkgs>`. The captured manifests are
  `Documents\Mitra Hermes\Ops Notes\Infrastructure\harness-env\{before,after}.txt`; restoring the pre-upgrade
  set is `pip install --no-deps -r before.txt` into that venv. Add the env to `targets.json` only if you accept
  that a captured lock gets repaired back and can fight a deliberate managed-env upgrade.
- **Prefer the library that unblocks a per-turn capability** over one that only saves a subprocess hop: recall
  ranking, reranking and artifact reading are per-turn; reporting and conversion are not.

## Manual Deployment ( fallback )

If the intuitive signal fails or a fresh install is needed:

- **Windows:** `powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\Dropbox\1. My Applicaitons\0. Development Phase\My Mitra Harness\install.ps1"`
- **Mac/Linux:** `sh "$HOME/Dropbox/1. My Applicaitons/0. Development Phase/My Mitra Harness/install.sh"`

## Answering "is the harness up to date in git?"

Four checks. A plausible-looking `git log` answers none of them on its own.

```bash
D="C:/Users/aniru/Documents/MitraHermes/hermes-fork"
git -C "$D" remote -v                                            # which remote backs this tree
git -C "$D" fetch --all --prune
git -C "$D" rev-list --left-right --count origin/main...HEAD     # "<behind>\t<ahead>"
git -C "$D" log --oneline origin/main..HEAD                      # what is unpushed
git -C "$D" status --porcelain | wc -l                           # uncommitted surface
```

1. **Unpushed commits.** `rev-list --left-right --count` prints behind then ahead. A
   non-zero second number is work that exists on exactly one machine. Report both
   numbers; "0 behind" alone is not an answer.
2. **Dirty tree.** Count the `status --porcelain` lines, and name the categories —
   modified source, and untracked new files that a push would not carry at all.
3. **Which tree is running.** The deployed code is usually NOT this checkout. Resolve
   the live process and read its command line:
   `powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name like '%python%'\" | Where-Object { $_.CommandLine -like '*gateway*' } | Select-Object ProcessId,CommandLine | Format-List"`
   If the path it names is not the repo — a `staging/vendor/<product>` copy or an
   installed env — then `git status` cannot describe what is live and a `git pull`
   would never deliver those commits to it. Say that in the answer instead of
   presenting repo state as runtime state.
4. **A fork with only `origin` has no upstream to be behind.** Fetch-and-compare
   against the parent project needs a real `upstream` remote; if none is configured,
   say the comparison is unavailable rather than implying the fork tracks upstream.

Prove divergence file-by-file before making a claim about it: `sha256sum` the same
relative path in the repo and in the live tree, and expect *missing* files as well as
differing ones — a whole plugin directory absent from the running tree is the loudest
possible signal and is invisible to every git command.

### Then actually land the commits — the hook refuses quietly

Answering "is it up to date" usually ends with the user saying yes to pushing. The commit is the step that
fails, and it fails in the way that looks like success.

- **Never commit with `-q`.** The lefthook pre-commit gate echoes the subject line and *then* aborts on a lint
error, so the terminal shows a commit message for a commit that does not exist. Verify every time with
  `git log --oneline -1`; if the subject is not yours, read the hook output and fix it.
- **Run the hook's own ruleset, not the default one:** `ruff check --config ./ruff.pre-commit.toml <staged files>`.
  `--fix` clears most of it, but expect a residue with no autofix (an iteration that should use `.items()`, for
  example) — fix that by hand, then re-run `ruff check` *and* `py_compile` on the touched files before retrying
  the commit. Never reach for `--no-verify`.
- **Set the repo-local identity from the history, not from invention:** an unconfigured clone fails the commit,
  and the right author is the one the existing commits carry —
  `git -C "$D" log -1 --format='%an <%ae>'` then `git config user.name/user.email` to match it. Do not sign his
  commits with a name or address he never used.
- **Push and prove the remote moved.** `gh` is not installed here; the configured credential helper handles the
  https remote, so `git push origin main` works as-is. Verify three ways: the push output names the range, then
  `git rev-parse HEAD` equals `git ls-remote origin -h refs/heads/main`, then
  `git rev-list --left-right --count origin/main...HEAD` prints `0	0`.
- **Say what you changed in his files.** A commit that lands someone else's work (a hook-driven `.items()`
  rewrite, a regenerated asset, an identity fix) gets that edit named in the reply — otherwise the next
  session reads a different file than the one that was written.
- **A merged change is not a delivered change on a fleet.** He expects the per-device path in the same answer, not
  on request: which devices change behaviour, which are no-ops, and the exact command each one runs (including
  "this device updates in place, it must not run the installer"). Write the rollout before reporting the commit, and
  keep it in `references/cross-device-install.md` rather than restating it per session — a fix that only reaches the
  machine it was written on reads as unfinished work, and he will ask for the install approach if it is missing.
- **A change that moves or retires an artefact is not delivered until the docs naming the old path change in the
  same push.** He asks "is it updated in the git README?" the moment the code lands, so the doc rows belong to the
  change, not to a follow-up. Three places carry the lie at once, and all three need the edit: the code's fallback
  (`_default_root()` keeps returning the retired store for as long as that directory exists, so a fresh install
  resolves to an archive, starts empty and reports healthy), the README/INSTALL table cell that documents that
  default as if it were live, and the troubleshooting row that names the symptom without the cause ("recall
  returns nothing — empty brain, or the store moved"). Grep for the old path before claiming delivery —
  `grep -rn "<old path fragment>" --include=*.py --include=*.md .` — and treat "the directory still exists" as
  evidence the default is now wrong, not as evidence it is right. Fixing the prose and leaving the code default
  stale is the same defect with better wording, so say which of the two you changed.
- **State where a change is recorded when the repo has no changelog.** There is no CHANGELOG file here, so a fix and
  a doc correction exist only in `git log`. Report the sha and the range (`9369d77..e3fb057`) and say plainly that
  no changelog exists, rather than implying one was updated; offer to add one instead of inventing an entry.

### Adding Rust (native helpers and Python extensions)

Rust lives in the fork as one Cargo workspace (`rust/`): helpers and extensions next to the Python core, never a rewrite of it. Before building, profile the Python path; ship Rust only for a measured hot spot or a helper that must run without Python. Before replacing an existing Python helper, read what it does beyond its headline job — a supervisor that also health-checks, heals and stands down is not replaced by a restart loop. Toolchain (no-MSVC GNU host + WinLibs GCC), maturin/abi3 build, install into the live env, and the traps: `references/rust-layer.md`.

### Installing an app connector or MCP server

The hosted-connector catalog the `manage_connections` tool shows is **not** the MCP catalog, and the reverse is
also true: an app can be absent there and still have a remote MCP entry. Procedure, transport/auth reading and
the restart rule: `references/mcp-server-install.md`.

## Pitfalls & Rules

- **Syncing Junk:** Never commit `__pycache__`, `.db-wal`, or local environment files to the Git repo or sync them via Dropbox. These cause sync conflicts across the fleet and CPU spikes. Keep the SQLite store to ONE file plus its transient `-wal`/`-shm` siblings; never split memory back into a fragment directory (LanceDB/Chroma) inside Dropbox — that is what caused the sync storms.
- **Data Weight:** Do not store multi-gigabyte training corpora (e.g., JSONL files) in Dropbox. Text-based files of this size trigger "Sync Storms" where Dropbox re-syncs the entire file on every append. Move large datasets to a local SSD and reference them via absolute paths.
- **Path Consistency:** Ensure the `install.ps1/sh` script is located in a synced Dropbox folder; otherwise, the auto-update trigger will fail to find the installer.
- **Restart Requirement:** Code updates (the "Body") always require a process restart to take effect. Memories (the "Mind") do not. Restart per *process*, not per product: the gateway and each interactive client import their modules at start from the same editable install, so after a source edit a **newly started** client already runs the new code while the running gateway keeps serving the old module and tabs opened earlier keep the old behaviour. Say which surface picked the change up and which still needs a restart — a fix that visibly works in one place reads as a lie when the other surface still does the old thing (a session-title generator, for example, keeps writing long titles from the gateway while the client that renders them is already new).
- **An editable install means the working tree is the running code — and the running code is whatever was imported.** Before claiming a change is live, check the process start time against the edit (`$HERMES_HOME/gateway.pid`), and remember that uncommitted edits in the fork are what every new process loads; a `git pull` or another agent's checkout can silently change behaviour under a live session.
- **Version Gaps:** If a device has been offline for a long time, always run the manual installer first to ensure the base environment is compatible before enabling intuitive updates.
- **A missing dependency in the live venv kills NEW processes and leaves the running ones working.** `mitra` dying on `ModuleNotFoundError: <pkg>` while the gateway keeps serving means the package is absent from the venv the launcher resolves to — running processes imported it before it vanished and never re-import. Repair with the version `pyproject.toml` PINS, not the latest (`uv pip install --python <venv>/Scripts/python.exe "<pkg>==<pinned>"`), then run `uv pip check --python <venv python>` once to catch every other conflict; latest leaves a hard pin conflict behind. Same rule for `SystemExit: Web UI requires fastapi and uvicorn`: install the extra into the gateway's own venv, then restart — `pm repair`-style fixes are refused when the running process does not own that environment.
- **Do not depend on an unsigned standalone interpreter.** uv's `python-build-standalone` builds are unsigned by construction and are exactly what App Control blocks; a venv built from a signed base (python.org or the Store build) carries a signed `python.exe` and survives. Build each device's runtime from the Python it already has — `mitra_bootstrap.py` plus `python_select.py` in `C:\MITRA\tools` — never by installing another interpreter, and never by keeping one hard-coded path. Record the chosen interpreter, have the shims, `gateway_supervisor.resolve_python()` and the scheduled tasks read that record, drive the 30-minute repair *through* the chosen interpreter, and keep a failover test that poisons the record and proves the CLI still starts. Rebuild-on-a-trusted-base procedure and the four failover assertions: `references/venv-dependency-drift.md`.
- **Never change Smart App Control on your own initiative.** Do not disable it, exclude a path, or offer `sac-off` as the fix — it is one-way. Only the owner flips it; on the reference host he has turned it OFF, so recheck any SAC-era workaround before trusting it there, and keep these rules for devices where it is still on. When a fresh binary is refused, first sign it with `C:\MITRA\tools\sign_binary.ps1` (local cert satisfies the signing gate without trusting the root). When a child dies on a policy block, accomplish the same work on an interpreter the policy already allows: the recorded one in `C:\MITRA\tools\python.selected.json` (`python_select.recorded_path()`). Probe with `import ctypes`, never `-c pass` or `.exists()` — a blocked `_ctypes` DLL still lets the exe start. Never put a ctypes-blocked python (the staging venv built on an unsigned uv base) on a spawn list. Route every child through `agent.interp.allowed_python`; a plugin outside the fork imports it the same way. A slash command that lists every id and no error text died in the child interpreter, not in those sessions. Diagnosis and the fallback contract: `references/venv-dependency-drift.md`.
- **Dominion is granted per device class, never assumed.** A personal Windows box that is not Azure/Entra/domain joined is *self-governing*: MITRA may administer it (own its scheduled task, keep Defender exclusions for its own directories, re-record interpreters after a policy change) once it has been claimed with one elevation. A machine an outside admin governs is *restricted*: change no policy there and run inside it with the fallback chain, stating which class the machine is. Decide from evidence — `dominion.py status` reads elevation, join state, App Control state and the last 24 h of code-integrity blocks. Never disable Smart App Control (one-way, needs a Windows reset) on your own initiative; it is an explicit owner decision, and it is usually unnecessary once the runtime is signed. Mechanics, claim/release and the elevation path: `references/venv-dependency-drift.md`.
- **A scheduled mirror job that does not carry `MITRA_BRAIN_ROOT` mirrors the retired store.** `brain_md.py` falls back to its own `DEFAULT_ROOT` (the SQLite tree archived at cutover), so the task exits 0, writes `Total entries: 0`, and republishes a fresh `MANIFEST.md` every run — a no-op that is also a guaranteed cloud-sync event and a false statement about the brain. Set the variable inside the task's own `.cmd`/`.vbs`, and make the manifest write conditional on the mirrored file list: compare the `|` table rows only, because a "written / unchanged" counter line differs on every run and defeats a whole-body comparison.
- **Verify a dependency repair by starting the real CLI, not by `--version`.** `--version` exercises a shallow import and prints happily from a venv that cannot start; `doctor` is the middle rung, and the TUI banner plus a clean `/exit` in a pty is the proof. Diagnose-and-repair procedure, drift table and the orphan-process count: `references/venv-dependency-drift.md`.
- **Identity assets follow renames:** renaming a product string in code does not update the static renders in the repo — the README banner, icons and any screenshot-backed asset keep showing the old name, so the repo's first pixel contradicts the running app. After an identity rename, grep the repo for images that render that string and regenerate them from the same constant (see the `image-asset-rendering` skill), update the alt text in every localized README, then push and verify the remote blob by hash.


Estate notes relocated from MEMORY.md on 2026-10-21 (verbatim, may be stale): references/estate-notes.md
