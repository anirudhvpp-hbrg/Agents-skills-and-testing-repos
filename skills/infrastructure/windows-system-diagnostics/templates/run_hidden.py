"""Console-free launcher for Windows scheduled tasks (replaces wscript + .vbs).

Task Scheduler runs pythonw.exe here; pythonw has no console window, so no task
flashes a terminal, and VBScript leaves the path entirely (Windows 11 logs a
deprecation alert on every script-host run).

Why a dispatcher instead of a longer task action: `schtasks /change /tr` caps
the action at 261 characters, so the argv has to live in the script. Edit TASKS
for each job; the task action stays short:

    pythonw.exe C:\path\tools\run_hidden.py --task mirror

Each run appends a start line, the child's output and an exit line to its own
log, which is what keeps an unattended job diagnosable afterwards.
"""

from __future__ import annotations

import subprocess
import sys
from datetime import datetime
from pathlib import Path

TOOLS = Path(r"C:\path\tools")
PY = Path(r"C:\path\to\interpreter\python.exe")

# name -> (log file, argv)
TASKS: dict[str, tuple[Path, list[str]]] = {
    "example": (TOOLS / "example.log", [str(PY), str(TOOLS / "job.py"), "run"]),
}

TIMEOUT_S = 1800


def run(log_path: Path, command: list[str]) -> int:
    stamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S%z")
    log = None
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log = log_path.open("a", encoding="utf-8")
    except OSError:
        log = None

    def emit(line: str) -> None:
        if log:
            log.write(line + "\n")
            log.flush()

    # Fail loudly on a moved install instead of running nothing.
    missing = [p for p in command
               if (p.lower().endswith(".exe") or p.lower().endswith(".py")) and not Path(p).exists()]
    if missing:
        emit(f"[{stamp}] MISSING: {', '.join(missing)}")
        emit(f"[{stamp}] exit=127")
        if log:
            log.close()
        return 127

    emit(f"[{stamp}] start: {' '.join(command)}")
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=TIMEOUT_S)
        for line in ((proc.stdout or "") + (proc.stderr or "")).splitlines():
            emit("  " + line)
        status = proc.returncode
    except subprocess.TimeoutExpired:
        emit(f"  TIMEOUT after {TIMEOUT_S}s")
        status = 124
    except OSError as exc:
        emit(f"  SPAWN FAILED: {exc}")
        status = 127
    emit(f"[{datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S%z')}] exit={status}")
    if log:
        log.close()
    return status


def main(argv: list[str]) -> int:
    if "--task" not in argv or argv.index("--task") + 1 >= len(argv):
        print(f"usage: run_hidden.py --task {{{'|'.join(TASKS)}}}", file=sys.stderr)
        return 2
    name = argv[argv.index("--task") + 1]
    entry = TASKS.get(name)
    if not entry:
        print(f"unknown task '{name}'; known: {', '.join(TASKS)}", file=sys.stderr)
        return 2
    return run(*entry)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
