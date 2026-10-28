"""The one gateway between MITRA's Python code and its native (Rust) layer.

Nothing else imports ``mitra_rs`` or launches a sidecar binary. Callers ask this module and get either a
result or ``None``; ``None`` always means "use the pure-Python path", so the harness behaves identically
(only slower) on a machine where the native layer is missing, outdated, broken or switched off.

Why a gateway instead of ``import mitra_rs`` at the call site:

* A native crash is not an exception. An access violation kills the whole gateway and every session on it,
  and no ``try`` can stop that. So before a build is trusted in-process it is exercised once in a CHILD
  process (the canary); a child that dies, hangs or answers wrongly marks that exact build as unusable, and
  the verdict is remembered per (build file, Python version) so a bad build costs one child, not a crash
  loop.
* Rust panics surface as ``pyo3_runtime.PanicException``, a ``BaseException`` that ``except Exception`` does
  not catch. Every call here catches it and counts it.
* A circuit breaker stops calling a failing layer for a cooldown instead of failing every recall.
* ``api_version`` and ``features`` let the Python and Rust halves evolve independently: an incompatible
  build is refused, a newer build with extra features is used as is, and optional behaviour is gated on a
  feature name, never on a version number.

Switches: ``MITRA_NATIVE=off`` never uses it, ``on`` trusts it without the canary, anything else is ``auto``.
Run ``python -m plugins.mitra.native`` for a JSON health report.
"""
from __future__ import annotations

import importlib.util
import json
import logging
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Iterable

log = logging.getLogger(__name__)

REQUIRED_API = 2            # mitra_rs.api_version() this Python code was written against
FAILURE_LIMIT = 3           # consecutive failed calls before the breaker opens
COOLDOWN_S = 300            # how long an open breaker refuses calls
CANARY_TIMEOUT_S = 90       # a healthy canary takes well under a second
CANARY_RETRY_S = 3600       # a failed verdict is re-tried after this long (it may have been load, not the build)
MODULE = "mitra_rs"
SIDECARS = ("supervise", "ingest", "watch", "sandbox")   # mitra-<name>[.exe], see rust/

# Run in a child interpreter. Exits 0 and prints one JSON line only if the build is sane AND survives
# concurrent use; anything else (including the process dying) is a failed verdict.
_CANARY = r"""
import json, os, random, sqlite3, struct, sys, tempfile, threading
sys.path.insert(0, sys.argv[1])
import mitra_rs
need = int(sys.argv[2])
api = mitra_rs.api_version()
if api != need:
    print(json.dumps({"ok": False, "why": "api %s != %s" % (api, need)})); sys.exit(3)
rnd = random.Random(7)
dim = 16
def unit():
    v = [rnd.uniform(-1, 1) for _ in range(dim)]
    n = sum(x * x for x in v) ** 0.5
    return [x / n for x in v]
blob = lambda v: struct.pack("<%df" % len(v), *v)
d = tempfile.mkdtemp(prefix="mitra-canary-")
paths = []
for name in ("a.db", "b.db"):
    p = os.path.join(d, name)
    c = sqlite3.connect(p)
    c.execute("PRAGMA journal_mode=WAL")
    for t in ("alpha", "beta"):
        c.execute("CREATE TABLE %s (id INTEGER PRIMARY KEY, vector BLOB, scope TEXT, memory_class TEXT)" % t)
        c.executemany("INSERT INTO %s VALUES (?,?,?,?)" % t, [(i, blob(unit()), "u", "f") for i in range(1, 301)])
    c.commit(); c.close()
    paths.append(p)
pairs = [(p, t) for p in paths for t in ("alpha", "beta")]
target = unit()
errors = []
def worker():
    try:
        for _ in range(40):
            got = mitra_rs.vec_topk_ex(pairs, blob(target), 10)
            assert len(got) == 10 and all(len(h) == 4 for h in got)
            assert all(got[i][3] >= got[i + 1][3] for i in range(9)), "not sorted"
    except BaseException as e:
        errors.append(repr(e))
ts = [threading.Thread(target=worker) for _ in range(6)]
[t.start() for t in ts]; [t.join() for t in ts]
if errors:
    print(json.dumps({"ok": False, "why": errors[0]})); sys.exit(4)
# brute-force reference over one shard/table
c = sqlite3.connect(paths[0])
best = max(((sum(a * b for a, b in zip(target, struct.unpack("<%df" % dim, v))), i)
            for i, v in c.execute("SELECT id, vector FROM alpha")))
top = mitra_rs.vec_topk_ex([(paths[0], "alpha")], blob(target), 1)[0]
if top[2] != best[1] or top[1] != "alpha":
    print(json.dumps({"ok": False, "why": "wrong top hit %r vs %r" % (top, best)})); sys.exit(5)
info = {"ok": True, "api": api, "py": "%d.%d" % sys.version_info[:2],
        "features": list(mitra_rs.features()), "build": list(mitra_rs.build_info())}
print(json.dumps(info))
"""


def _home() -> Path:
    return Path(os.environ.get("HERMES_HOME") or (Path.home() / ".hermes")).expanduser()


class NativeLayer:
    """Process-wide handle on the Rust layer. Thread-safe; every public method is cheap after first use."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._mod: Any = None
        self._state = "unloaded"        # unloaded | ready | unavailable | off
        self._reason = ""
        self._info: dict[str, Any] = {}
        self._fails = 0
        self._open_until = 0.0
        self._calls = 0
        self._errors = 0

    # ------------------------------------------------------------------ loading
    @staticmethod
    def _mode() -> str:
        value = (os.environ.get("MITRA_NATIVE") or "auto").strip().lower()
        return value if value in ("off", "on", "auto") else "auto"

    @staticmethod
    def _locate() -> tuple[Path, Path] | None:
        """(directory to put on sys.path, the compiled extension file) without importing anything."""
        try:
            spec = importlib.util.find_spec(MODULE)
        except (ImportError, ValueError):
            return None
        if spec is None or not spec.origin:
            return None
        origin = Path(spec.origin)
        if spec.submodule_search_locations:                       # package: <site>/mitra_rs/__init__.py + ext
            ext = next(iter(sorted(origin.parent.glob(MODULE + "*.pyd")) + sorted(origin.parent.glob(MODULE + "*.so"))), None)
            return (origin.parent.parent, ext) if ext else None
        return origin.parent, origin                              # flat extension module

    def _verdict_file(self) -> Path:
        return _home() / "cache" / "mitra-native-canary.json"

    def _build_key(self, ext: Path) -> str:
        st = ext.stat()
        major, minor = sys.version_info[:2]
        return f"{ext.name}|{st.st_size}|{int(st.st_mtime)}|py{major}.{minor}|api{REQUIRED_API}"

    def _run_canary(self, root: Path, ext: Path) -> tuple[bool, str, dict[str, Any]]:
        key = self._build_key(ext)
        path = self._verdict_file()
        try:
            cached = json.loads(path.read_text(encoding="utf-8")).get(key)
        except (OSError, ValueError, AttributeError):
            cached = None
        if cached and (cached.get("ok") or time.time() - float(cached.get("ts", 0)) < CANARY_RETRY_S):
            return bool(cached.get("ok")), str(cached.get("why", "cached verdict")), cached.get("info") or {}
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        try:
            done = subprocess.run([sys.executable, "-I", "-c", _CANARY, str(root), str(REQUIRED_API)],
                                  capture_output=True, text=True, timeout=CANARY_TIMEOUT_S, creationflags=flags, check=False,
                                  cwd=tempfile.gettempdir())
            line = (done.stdout.strip().splitlines() or ["{}"])[-1]
            try:
                result = json.loads(line)
            except ValueError:
                result = {}
            ok = done.returncode == 0 and bool(result.get("ok"))
            why = "" if ok else (result.get("why") or "canary exited {}: {}".format(done.returncode, (done.stderr or "")[-300:].strip()))
            # The harness redirects a child interpreter that application control blocks (tools/policy_python.py).
            # A canary that quietly ran on a DIFFERENT Python proves nothing about the one that will load the
            # extension, so a mismatch is a failed verdict, not a pass.
            here = f"{sys.version_info[0]}.{sys.version_info[1]}"
            if ok and result.get("py") != here:
                ok, why = False, "canary ran on Python {} but this process is {} (child interpreter was redirected)".format(result.get("py"), here)
        except subprocess.TimeoutExpired:
            ok, result, why = False, {}, f"canary timed out after {CANARY_TIMEOUT_S}s"
        except OSError as exc:
            ok, result, why = False, {}, f"canary could not start: {exc}"
        record = {"ok": ok, "ts": time.time(), "why": why, "info": result if ok else {}}
        try:
            try:
                book = json.loads(path.read_text(encoding="utf-8"))
                book = book if isinstance(book, dict) else {}
            except (OSError, ValueError):
                book = {}
            book = {k: v for k, v in book.items() if isinstance(v, dict) and time.time() - float(v.get("ts", 0)) < 30 * 86400}
            book[key] = record
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(book), encoding="utf-8")
            os.replace(tmp, path)
        except OSError:
            pass                                                   # the verdict just is not remembered
        return ok, why, record["info"]

    def _load(self) -> None:
        with self._lock:
            if self._state != "unloaded":
                return
            mode = self._mode()
            if mode == "off":
                self._state, self._reason = "off", "MITRA_NATIVE=off"
                return
            found = self._locate()
            if found is None:
                self._state, self._reason = "unavailable", f"{MODULE} is not installed for this Python"
                return
            root, ext = found
            info: dict[str, Any] = {}
            if mode == "auto":
                ok, why, info = self._run_canary(root, ext)
                if not ok:
                    self._state, self._reason = "unavailable", f"canary refused this build: {why}"
                    log.warning("native layer disabled: %s", self._reason)
                    return
            try:
                module = importlib.import_module(MODULE)
                api = int(module.api_version())
            except BaseException as exc:                           # incl. an old build with no api_version
                if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                    raise
                self._state, self._reason = "unavailable", f"outdated or unreadable build ({type(exc).__name__}: {exc})"
                return
            if api != REQUIRED_API:
                self._state, self._reason = "unavailable", f"api version {api}, need {REQUIRED_API}; rebuild rust/"
                return
            self._mod, self._state = module, "ready"
            self._info = info or {"api": api, "features": list(module.features()), "build": list(module.build_info())}

    # ------------------------------------------------------------------ use
    def available(self) -> bool:
        self._load()
        return self._state == "ready" and time.time() >= self._open_until

    def has(self, feature: str) -> bool:
        """Does the loaded build provide *feature*? Gate optional behaviour on this, not on versions."""
        self._load()
        return self._state == "ready" and feature in (self._info.get("features") or [])

    def _call(self, name: str, *args: Any, **kwargs: Any) -> Any:
        """Run one native function behind the breaker. ``None`` means unavailable or failed."""
        if not self.available():
            return None
        with self._lock:
            self._calls += 1
        try:
            result = getattr(self._mod, name)(*args, **kwargs)
        except BaseException as exc:                               # PanicException is a BaseException
            if isinstance(exc, (KeyboardInterrupt, SystemExit, GeneratorExit)):
                raise
            with self._lock:
                self._errors += 1
                self._fails += 1
                if self._fails >= FAILURE_LIMIT:
                    self._open_until = time.time() + COOLDOWN_S
                    self._fails = 0
                    log.warning("native layer paused for %ss after repeated failures (last: %s: %s)",
                                COOLDOWN_S, type(exc).__name__, exc)
            return None
        with self._lock:
            self._fails = 0
        return result

    def vec_topk(self, shards: Iterable[tuple[str, str]], query: bytes, k: int,
                 scope: str | None = None, memory_class: str | None = None) -> list[tuple[str, str, int, float]] | None:
        """Global top-k cosine over every row of ``(db_path, table)`` shards: ``[(path, table, id, sim)]``."""
        out = self._call("vec_topk_ex", list(shards), query, int(k), scope, memory_class)
        return None if out is None else list(out)

    def clear_cache(self) -> None:
        if self.has("clear_cache"):
            self._call("clear_cache")

    # ------------------------------------------------------------------ sidecars
    @staticmethod
    def sidecar(name: str) -> Path | None:
        """Path of the ``mitra-<name>`` helper executable, or ``None``. Searched: $MITRA_BIN_DIR, the agent
        home's ``bin``, then the Cargo release directory of this checkout."""
        exe = "mitra-{}{}".format(name, ".exe" if os.name == "nt" else "")
        roots = [os.environ.get("MITRA_BIN_DIR"), str(_home() / "bin"),
                 str(Path(__file__).resolve().parents[2] / "rust" / "target" / "release")]
        for root in roots:
            if root and (Path(root) / exe).is_file():
                return Path(root) / exe
        return None

    # ------------------------------------------------------------------ reporting
    def health(self) -> dict[str, Any]:
        self._load()
        report: dict[str, Any] = {
            "mode": self._mode(), "state": self._state, "reason": self._reason,
            "breaker_open": time.time() < self._open_until, "calls": self._calls, "errors": self._errors,
            "python": ".".join(map(str, sys.version_info[:3])), "required_api": REQUIRED_API,
            "sidecars": {n: str(p) if (p := self.sidecar(n)) else None for n in SIDECARS},
        }
        if self._state == "ready":
            report.update(self._info)
            if self.has("cache_stats"):
                report["cached_rows"] = self._call("cached_rows")
                report["refresh_errors"] = self._call("refresh_errors")
        return report


layer = NativeLayer()


if __name__ == "__main__":                                         # pragma: no cover
    print(json.dumps(layer.health(), indent=2))
