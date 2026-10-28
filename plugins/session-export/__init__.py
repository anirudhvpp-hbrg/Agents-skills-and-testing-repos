"""/session-export — deterministic MITRA session export.

Runs the canonical script (Dropbox brain ``tools/export_sessions.py``) and returns its
verification JSON. Same code path every time, so the output is reproducible:

  /session-export          export changed sessions + verify
  /session-export full     rewrite every session, then verify
  /session-export check    verify only, change nothing
  /session-export help     this text

Never reports success without the verification dict (counts + consolidated sha256).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(
    os.environ.get(
        "MITRA_EXPORT_SCRIPT",
        r"C:\Users\aniru\Dropbox\0. AP Persistent AI Brain\tools\export_sessions.py",
    )
)
HOME = Path(
    os.environ.get("HERMES_HOME")
    or r"C:\Users\aniru\Documents\MitraData\MitraHermesAgent"
)
# A first full export of a 285-session store takes about three minutes in one worker process.
# The old 900 s ceiling cut the old per-session-spawn version off at ~85 files, which is why
# the command reported a partial export as a failure for days. Keep the headroom.
TIMEOUT = int(os.environ.get("MITRA_EXPORT_TIMEOUT", "1800"))

HELP = (
    "/session-export — export every MITRA session to markdown, consolidated and verified\n"
    f"  script : {SCRIPT}\n"
    f"  python : {sys.executable}\n"
    "  usage  : /session-export [full|check|help]\n"
    "           (bare = export what changed; `full` rewrites every session)\n"
)


def _interpreter() -> str:
    """The interpreter running this CLI.

    It is, by definition, one the application-control policy allowed to start, and it carries
    the harness, so it can both run the export script and be reused as the script's worker.
    The previous build hard-coded the staging venv python, which Smart App Control blocks on
    `import ctypes` — the command then failed before the export began.
    """
    return sys.executable or "python"


def _run(script_args: list[str]) -> str:
    if not SCRIPT.is_file():
        return f"/session-export: script missing at {SCRIPT}"
    py = _interpreter()
    env = {**os.environ, "HERMES_HOME": str(HOME), "MITRA_PYTHON": py}
    try:
        proc = subprocess.run(
            [py, str(SCRIPT), *script_args],
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
            env=env,
        )
    except subprocess.TimeoutExpired:
        return (
            f"/session-export: timed out after {TIMEOUT}s — a partial export was written and is "
            "resumable; run /session-export again (it exports only what changed)"
        )
    except OSError as exc:
        return f"/session-export: could not start {py}: {exc}"
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    start = out.find("{")
    report = None
    if start >= 0:
        try:
            report = json.loads(out[start:])
        except ValueError:
            report = None
    if report is None:
        return (
            f"/session-export: ran but produced no verification JSON (exit {proc.returncode})\n"
            f"{out[-800:]}\n{err[-500:]}"
        )
    if report.get("error"):
        return f"/session-export: FAILED — {report['error']}"
    lines = [f"/session-export: ok={report.get('ok')}"]
    labels = (
        ("target", "target"),
        ("sessions_in_store", "sessions in store"),
        ("sessions_present", "sessions exported"),
        ("sessions_empty", "sessions with no messages"),
        ("sessions_missing", "sessions missing"),
        ("per_session_files", "per-session files"),
        ("exported_now", "written this run"),
        ("skipped_unchanged", "already current"),
        ("empty_sessions", "sessions with no messages"),
        ("failed_sessions", "failed"),
        ("consolidated_bytes", "consolidated bytes"),
        ("consolidated_sha256", "consolidated sha256"),
        ("consolidated_rebuilt", "consolidated rebuilt"),
    )
    for key, label in labels:
        if key in report and report[key] is not None:
            value = report[key]
            if key == "consolidated_bytes":
                value = f"{value:,}"
            lines.append(f"  {label:<26}: {value}")
    for sid, why in (report.get("failed_sample") or {}).items():
        lines.append(f"  failed {sid}: {why[:160]}")
    if report.get("missing_sample"):
        for sid in report["missing_sample"][:5]:
            lines.append(f"  missing {sid}")
    if not report.get("ok") and err:
        lines.append(f"  stderr: {err[-400:]}")
    return "\n".join(lines)


def _handle_slash(raw_args: str) -> str:
    argv = (raw_args or "").strip().split()
    if argv and argv[0] in {"help", "-h", "--help"}:
        return HELP
    if argv and argv[0] == "check":
        return _run(["--check"])
    if argv and argv[0] in {"full", "--full"}:
        return _run(["--full"])
    return _run([])


def register(ctx) -> None:
    ctx.register_command(
        "session-export",
        handler=_handle_slash,
        description="Export every MITRA session to markdown in the brain folder, verified.",
        args_hint="[full|check|help]",
    )
