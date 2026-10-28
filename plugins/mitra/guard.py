"""Never close a SQLite connection under a thread that is using it.

Python's sqlite3 allows a connection to be shared between threads (check_same_thread=False) but does not stop one thread from
closing it while another is mid-statement. That ends the whole process with an access violation (0xC0000005); it was reproduced in
isolation (plugins/mitra/tests/test_close_race.py) and is exactly the kind of crash that takes a gateway down with no Python traceback.

Usage: give the owner an ``InFlight`` as ``self._inflight``, decorate every method that touches a connection with ``@guarded``, and
implement ``close()`` as ``self._inflight.close_when_idle(self._really_close)``.
"""
from __future__ import annotations

import functools
import threading
import time


class InFlight:
    def __init__(self) -> None:
        self._idle = threading.Condition()
        self._busy = 0
        self._closing = False
        self._local = threading.local()

    def depth(self) -> int:
        return getattr(self._local, "depth", 0)

    def close_when_idle(self, really_close, wait_s: float = 10.0) -> bool:
        """Run ``really_close`` once nothing is in flight; new operations wait meanwhile. Returns False (and does nothing) when called from
        inside an operation or when an operation outlives ``wait_s``: a leaked connection beats a crashed process."""
        with self._idle:
            if self.depth():
                return False
            self._closing = True
            deadline = time.monotonic() + wait_s
            while self._busy and time.monotonic() < deadline:
                self._idle.wait(0.05)
            try:
                if self._busy:
                    return False
                really_close()
                return True
            finally:
                self._closing = False
                self._idle.notify_all()


def guarded(method):
    """Mark an operation as in flight. Operations an operation calls on the same object are not counted again, or a close in
    progress would deadlock them."""
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        fl: InFlight = self._inflight
        if fl.depth():
            return method(self, *args, **kwargs)
        with fl._idle:
            while fl._closing:
                fl._idle.wait(0.05)
            fl._busy += 1
        fl._local.depth = 1
        try:
            return method(self, *args, **kwargs)
        finally:
            fl._local.depth = 0
            with fl._idle:
                fl._busy -= 1
                fl._idle.notify_all()
    return wrapper


def serialized(method):
    """Run one operation at a time on this object (``self._lock``). For stores whose statements are tiny and whose connection is
    shared between threads: concurrent use of one connection raised sporadic InterfaceError / IndexError under load."""
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return wrapper
