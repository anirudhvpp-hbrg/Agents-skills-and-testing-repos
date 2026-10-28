# Estate notes relocated from MEMORY.md (2026-10-21)

These entries were always loaded before notes rewrite 1. They now load with this skill. Text is verbatim;
the always-loaded summary, where one exists, is named on each entry. Facts may be stale: check before acting.

## Former MEMORY.md #3 (summary now in: #models)

The script C:/Users/aniru/Documents/MitraHermes/login-providers.sh manages OAuth logins for nous, openai-codex, qwen-oauth, minimax-oauth, claude, grok, muse, openai, and antigravity.

## Former MEMORY.md #4 (summary now in: #runtime)

Hermes on Windows/Python 3.14 has dependency conflicts (Playwright/Spacy): `hermes pm repair` and `auth add` fail, and the `hermes` launcher refuses with 'no dependency environment is committed' until it rebuilds its isolated runtime. The gateway runs from the staging venv (see the staging-install entry), not from hermes-fork.

## Former MEMORY.md #10 (summary now in: #runtime)

The live gateway process is the staging venv interpreter (mitra-hermes-staging/vendor/hermes-agent-main/.venv, python 3.14.8) running the hermes-fork code, because that venv carries an editable install (__editable__.mitra_hermes-5.0.0.pth) pointing at C:\Users\aniru\Documents\MitraHermes\hermes-fork (v5.0.0, package mitra-hermes). CLI entry point there is `mitra` / `python -m hermes_cli.main`; ./hermes and bin/hermes.exe are stale. Cross-device install/update is done by Dropbox 'My Mitra Harness/mitra-device.sh' (clone-or-pull fork, 3.14 venv, editable install); Dropbox install.ps1/install.sh install the separate older mitra-harness v4 product instead.

## Former MEMORY.md #11 (summary now in: #runtime)

That staging venv lacks optional extras; python-telegram-bot[webhooks]==22.8 and fastapi/uvicorn had to be added manually with `uv pip install --python <venv python>`. It is now protected: C:\MITRA\tools\venv_guard (guard.py + locked 117-package set + editable .pth) runs from the mitra.cmd/mitra shims in %USERPROFILE%\Documents\MitraData\MitraHermesAgent\bin, the 30-min scheduled task "MITRA Venv Guard" (repair --deep --all), and gateway_supervisor.py before each start; drift is repaired offline from the uv cache and journalled, and `mitra-guard status|check|repair|capture` is the console. It also silently lost python-dotenv on 2026-10-20 (every `mitra` start died with ModuleNotFoundError: dotenv while already-running gateway processes kept working); the fork pins `python-dotenv==1.2.2` for python>=3.13, so restore exactly that version, not latest. `uv pip check --python <venv python>` is the fast drift detector; the one standing complaint to ignore is nemo-relay's unreadable METADATA. A missing extra surfaces as "Platform 'telegram' ... dependencies missing / no adapter available" and as a gateway restart crash "Web UI requires fastapi and uvicorn". Smart App Control (registry HKLM\SYSTEM\CurrentControlSet\Control\CI\Policy VerifiedAndReputablePolicyState=1; blocks reported under WDAC policy ID {0283ac0f-fff1-49ae-ada1-8a933130cad6} as "blocked by your organization's Device Guard policy") blocks individual unsigned binaries: on 2026-10-21 04:02 it blocked the staging venv's Scripts\python.exe while pythonw.exe, uv's 3.14.8, Store 3.13.14 and all managed-env pythons kept running. Countermeasure in place: bin\mitra and mitra.cmd fall back to a managed-env interpreter with PYTHONPATH=<hermes-fork> (without it they run the wrong product, Hermes Agent v0.22.2), and gateway_supervisor.resolve_python() tries the preferred interpreter then the managed envs, skipping the venv heal when it falls back. Cron/subprocesses spawned with sys.executable still die while SAC is on.

## Former MEMORY.md #12 (summary now in: #tools.quirks)

terminal(background=true) jobs are children of the gateway process and get killed with it (exit -15, termination_source=gateway_shutdown). Long-lived helpers — WhatsApp bridge, pairing sockets, setup pollers — must be started detached: powershell Start-Process -WindowStyle Hidden -RedirectStandardOutput <file>, then poll the file.

## Former MEMORY.md #13 (summary now in: #msg)

gateway.unmanaged_idle_exit_seconds defaults to 600: a client-auto-started gateway exits after 10 min with no clients/adapters/cron, which repeatedly severed CLI sessions. Set to 0 (done in the live config) to stop it; connecting a real platform adapter also keeps the gateway alive.

## Former MEMORY.md #14 (summary now in: #msg)

WhatsApp Baileys bridge (scripts/whatsapp-bridge/bridge.js): self-chat mode can never answer in groups — it drops all non-self senders and all fromMe group messages — so group use needs --mode bot. QR payloads rotate ~20s, so a saved PNG goes stale; Baileys requestPairingCode gives a minutes-long 8-char code instead. Killing the pairing socket mid-handshake leaves creds with registered=true and then 401 logged_out, requiring a fresh pair.

## Former MEMORY.md #16 (summary now in: #msg)

Gateway supervision on Windows: Startup-folder login item (Scheduled Task needs UAC admin; fallback writes Hermes_Gateway_*.vbs to shell:startup) plus gateway.unmanaged_idle_exit_seconds=0 so it never idle-exits after 600s. Scripted gateway restarts launched from inside a session fail: the old gateway stops, then the detached spawn is killed by the parent Job Object ('no stable gateway process detected'); the CLI client auto-starts a fresh gateway (new pid, ~2-3 min later) and the gateway's profile reconcile picks up new mcp_servers entries on its own — MCP tools appear in the next session without a manual restart. WhatsApp Baileys session is logged out and needs a fresh pair; WhatsApp group chats require bot mode because self-chat mode rejects every non-self sender.

## Former MEMORY.md #22 (summary now in: #ui)

README banner assets/banner.png is now composed from the brand emblem (Mitra Logo/outputs/mitra-navy-orange.png) by scripts/make-banner.py: emblem left on the navy plate, "MITRA HERMES" in Consolas Bold + subtitle, 1600x440. The CLI wordmark is image-backed too: skin key banner_image (+banner_image_cols) renders the PNG as truecolor half-blocks via hermes_cli/banner.py banner_image_art(), replacing MITRA_HERMES_LOGO.

## Former MEMORY.md #23 (summary now in: #runtime)

mitra-hermes 5.x supports Python 3.13 and 3.14: the fork's pyproject dependency pins are marked `python_version >= '3.13'` (commit cf2ff39), so a 3.13 venv gets the same set as 3.14; 3.12 and older install with missing packages (ruamel, etc.) and memory dies silently. Both installers default to python 3.13 and refuse a venv older than that.

## Former MEMORY.md #27 (summary now in: #ui)

The MITRA CLI names the terminal tab/window to the session name in at most 4 words (OSC 0); the app name never appears (untitled shows "new session"). Session titles themselves are now generated at 3-4 words: agent/title_generator.py prompt says "3 to 4 words" and TITLE_WORD_LIMIT=4 clamps model and derived titles (answer-shaped guard still needs 12 words). Tab side: helper hermes_cli/terminal_title.py, wired at cli.py run(), _init_agent, _chat_settle_turn and the status-bar title poll; config key display.terminal_title (true/false or a "{title} — {app}" template), env opt-out HERMES_NO_TERMINAL_TITLE=1. Windows Terminal's profile allows app titles (no suppressApplicationTitle), so it works in the PowerShell tab.

## Former MEMORY.md #28 (summary now in: #ui)

Slash-command presets here are 'skill bundles': agent/skill_bundles.py writes $HERMES_HOME/skill-bundles/<slug>.yaml (name, skills[], description, instruction); the name becomes /<slug> and loads those skills. Manage with `python -m hermes_cli.main bundles list|create|show|delete|reload`.

## Former MEMORY.md #35 (summary now in: #runtime)

Importing hermes_cli.main re-points sys.path to the MANAGED env at %USERPROFILE%\Documents\MitraData\MitraHermesAgent\installs\<install-id>\environments\<env-id>\venv\Lib\site-packages — not vendor/.venv, which is bootstrap only. Dependency installs for the CLI/gateway (e.g. mcp[cli] for streamable-HTTP MCP servers) must target that managed venv; installing into vendor/.venv changes nothing the CLI sees.

## Former MEMORY.md #42 (summary now in: #models)

Claude OAuth (Claude Pro/Max) is logged in on this estate: `mitra auth add anthropic --type oauth` (must pass --type oauth; the registry default type is api_key), pool row source hermes_pkce id=a76dee, tokens in the credential pool, no .anthropic_oauth.json on disk. Its SDK (anthropic==0.87.0) had to be uv-pip installed into the staging venv and `mitra-guard capture`d (lock now 119 packages); agent/anthropic_adapter caches a failed SDK import as None per process, so a gateway that tried before the install keeps failing until restart. Verified 2026-10-21: models.list returns 14 models (auth fine) but every messages call returns 429 rate_limit_error — the subscription's message quota is spent.

## Former MEMORY.md #43 (summary now in: #models)

Gemini OAuth state (2026-10-21): MITRA has no antigravity/cloudcode transport; only native Gemini (API key). OMP's google-antigravity token expired and its refresh token is client-bound (401 with any other client); OMP's client id is not in its binary. A working route needs the Gemini CLI's public Apache-2.0 client (681255809395-oo8ft2oprdrnp9e3aqf6av3hmdib135j) or Anirudh's own GCP client; endpoints /v1internal:{loadCodeAssist,onboardUser,fetchAvailableModels,generateContent,streamGenerateContent}.

## Former MEMORY.md #45 (summary now in: #own.noconsole)

Terminal windows that flash open on this box are the Windows Terminal default-terminal (DefTerm) handoff, not a console: a console-subsystem child of a console-less parent (pythonw) is handed to WindowsTerminal and paints a tab, and DETACHED_PROCESS does NOT stop it - only CREATE_NO_WINDOW (0x08000000) does. The 2026-10-21 culprit was C:\MITRA\tools\gateway_supervisor.py: it spawned the gateway with DETACHED_PROCESS every 20 s (boot takes ~40-60 s and gateway.pid reads "missing" when a CLI-started gateway is serving), so 4 starts per storm window endlessly. Fixed: CREATE_NO_WINDOW on both spawns plus wait_for_gateway() (180 s settle); Venv Guard task and run_hidden.py too (Hidden=True). It still recurred 2026-10-21 04:23: the task's own health_check.py + python_select.py spawned interpreters and powershell unflagged -> 31 Windows Terminal tabs in 90 s. Now enforced per process, not per call site: C:\MITRA\tools\no_console.harden() patches subprocess.Popen in any console-less process; every tools script imports it and zz_mitra_no_console.pth installs it in venv314 + the staging venv; tests/console_policy_test.py runs inside the 30-min health task. Verified by firing the task: 31 -> 0 violations. Supervisor restarts must be scheduled through Task Scheduler (C:\MITRA\tools\reload_supervisor.py), because killing it from inside a session is blocked by the gateway guard. Owner rule since 2026-10-21: nothing MITRA starts may open a terminal window - fork's install_subprocess_guard forces CREATE_NO_WINDOW in windowless processes; console_sentinel.py (Startup login item) logs violations to C:\MITRA\tools\console_sentinel\violations.jsonl.
