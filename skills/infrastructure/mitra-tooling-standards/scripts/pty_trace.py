"""Spawn a command in a real Windows ConPTY and capture the raw terminal stream.

Why this exists: a pipe is not a terminal. When a CLI's stdout is a pipe, `isatty(1)`
is False, so it skips or buffers everything terminal-facing - OSC window/tab titles
(ESC ] 0 ; <text> BEL), cursor moves, prompt redraws, colours. A test that runs the
command with subprocess and greps stdout therefore proves nothing about what a user's
tab actually receives. This runs it under ConPTY and hands back the bytes.

Requires pywinpty in the interpreter (imports as `winpty`); the Mitra venv has it.

Examples
--------
  # what titles does the CLI set in its first 40 s?
  python pty_trace.py --seconds 40 --grep "\\x1b]0;" -- mitra --cli

  # type a message, submit it, watch the title change
  python pty_trace.py --seconds 90 --send "reply with ok" --grep "\\x1b]0;" -- mitra --cli

  # dump everything for later inspection
  python pty_trace.py --seconds 20 --dump raw.txt -- mitra --resume <session-id>

Exit code: 0 when --grep matched (or was not given), 1 when it never matched.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import threading
import time


def _escaped(text: str, limit: int = 4000) -> str:
    return text[-limit:].replace("\x1b", "\\e")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=30.0)
    ap.add_argument("--grep", default="", help="regex to look for in the stream")
    ap.add_argument("--dump", default="", help="write the raw stream here")
    ap.add_argument("--send", default="", help="text to type once the child is up")
    ap.add_argument("--send-after", type=float, default=8.0)
    ap.add_argument("--enter-gap", type=float, default=1.0)
    ap.add_argument("--rows", type=int, default=40)
    ap.add_argument("--cols", type=int, default=130)
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    args = ap.parse_args()

    cmd = args.cmd[1:] if args.cmd and args.cmd[0] == "--" else args.cmd
    if not cmd:
        ap.error("give a command after --")

    from winpty import PtyProcess  # imported late so --help works without it

    proc = PtyProcess.spawn(cmd, dimensions=(args.rows, args.cols), cwd=os.getcwd())
    chunks: list[str] = []
    stop = threading.Event()

    def reader() -> None:
        # PtyProcess.read() blocks indefinitely once the child goes quiet: a main loop
        # that calls it directly can never reach its own deadline. Read off-thread.
        while not stop.is_set():
            try:
                chunk = proc.read(4096)
            except Exception:
                return
            if chunk:
                chunks.append(chunk)

    threading.Thread(target=reader, daemon=True).start()

    started = time.time()
    typed_at: float | None = None
    enter_at: float | None = None
    matched = False
    pattern = re.compile(args.grep) if args.grep else None

    while time.time() - started < args.seconds:
        time.sleep(0.25)
        stream = "".join(chunks)
        if args.send and typed_at is None and time.time() - started > args.send_after:
            proc.write(args.send)  # text only
            typed_at = time.time()
        elif typed_at is not None and enter_at is None and time.time() - typed_at > args.enter_gap:
            proc.write("\r")  # Enter as its OWN write; "text\r" in one write is typed, not sent
            enter_at = time.time()
        if pattern is not None and pattern.search(stream):
            matched = True
            break
        if not proc.isalive():
            break

    stop.set()
    try:
        proc.terminate(force=True)
    except Exception:
        pass

    stream = "".join(chunks)
    if args.dump:
        with open(args.dump, "w", encoding="utf-8", errors="replace") as fh:
            fh.write(stream)

    if pattern is not None:
        hits = pattern.findall(stream)
        print(f"grep={args.grep!r} hits={len(hits)} first={hits[:3]}")
    print(f"bytes={len(stream)} elapsed={time.time() - started:.0f}s")
    print("--- tail ---")
    print(_escaped(stream))
    # The pty parent dying does not always reap the child triad (host exe, python, grandchild):
    # list processes created after `started` and stop the ones you spawned before you leave.
    return 0 if (pattern is None or matched) else 1


if __name__ == "__main__":
    sys.exit(main())
