"""Tests for plugins/mitra/native.py. Run from the repo root with any supported Python:

    python -m unittest plugins.mitra.tests.test_native -v

Set MITRA_RS_BUILD_DIR to a directory holding ``mitra_rs/`` (``__init__.py`` + the compiled extension) to
also run the integration test against a real build.
"""
from __future__ import annotations

import json
import os
import sqlite3
import struct
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

from plugins.mitra import native


def _fake_module(root: Path, body: str) -> Path:
    pkg = root / "mitra_rs"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text(textwrap.dedent(body), encoding="utf-8")
    # _locate() wants a compiled file next to __init__.py; any file with the right name does for a fake
    (pkg / "mitra_rs.pyd").write_bytes(b"fake")
    return root


class NativeTestBase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "home"
        self.build = Path(self.tmp.name) / "build"
        self.build.mkdir()
        patcher = mock.patch.dict(os.environ, {"HERMES_HOME": str(self.home)})
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("MITRA_NATIVE", None)
        self._forget_mitra_rs()
        self.addCleanup(self._forget_mitra_rs)
        saved = list(sys.path)
        self.addCleanup(lambda: sys.path.__setitem__(slice(None), saved))

    @staticmethod
    def _forget_mitra_rs() -> None:
        # the package AND its compiled submodule: a stale ``mitra_rs.mitra_rs`` makes the next package
        # import skip binding the submodule name and fail with NameError in its __init__
        for name in [m for m in sys.modules if m == "mitra_rs" or m.startswith("mitra_rs.")]:
            del sys.modules[name]

    def use(self, body: str) -> native.NativeLayer:
        _fake_module(self.build, body)
        sys.path.insert(0, str(self.build))
        return native.NativeLayer()


class Degradation(NativeTestBase):
    def test_missing_module_means_python_fallback(self):
        # a live install may exist in this interpreter's site-packages, so make the module genuinely absent
        with mock.patch.object(native.importlib.util, "find_spec", return_value=None):
            layer = native.NativeLayer()
            self.assertFalse(layer.available())
        self.assertIsNone(layer.vec_topk([("x.db", "t")], b"\0\0\x80?", 3))
        self.assertEqual(layer.health()["state"], "unavailable")

    def test_off_switch(self):
        layer = self.use(f"def api_version(): return {native.REQUIRED_API}")
        with mock.patch.dict(os.environ, {"MITRA_NATIVE": "off"}):
            self.assertFalse(layer.available())
            self.assertEqual(layer.health()["state"], "off")

    def test_a_build_that_kills_its_process_cannot_take_the_parent_down(self):
        # Simulates the access violation seen in the gateway: the canary child dies, the parent lives.
        layer = self.use("import os\ndef api_version():\n    os._exit(139)\n")
        self.assertFalse(layer.available())
        self.assertIn("canary", layer.health()["reason"])

    def test_wrong_api_version_is_refused(self):
        layer = self.use(f"def api_version(): return {native.REQUIRED_API + 1}")
        self.assertFalse(layer.available())

    def test_old_build_without_api_version_is_refused(self):
        layer = self.use("def vec_topk(*a, **k): return []")
        self.assertFalse(layer.available())

    def test_a_canary_that_ran_on_another_python_proves_nothing(self):
        # tools/policy_python.py redirects a blocked child interpreter; such a verdict must not be trusted
        layer = self.use(f"def api_version(): return {native.REQUIRED_API}")
        fake = mock.Mock(returncode=0, stderr="", stdout=json.dumps({"ok": True, "api": native.REQUIRED_API, "py": "2.7", "features": [], "build": []}))
        with mock.patch.object(native.subprocess, "run", return_value=fake):
            self.assertFalse(layer.available())
        self.assertIn("redirected", layer.health()["reason"])

    def test_failed_verdict_is_remembered_so_a_bad_build_costs_one_child(self):
        self.use("import os\ndef api_version():\n    os._exit(1)\n")
        native.NativeLayer().available()
        with mock.patch.object(native.subprocess, "run", side_effect=AssertionError("canary re-run")):
            self.assertFalse(native.NativeLayer().available())


_GOOD = """
import sys
def api_version(): return __API__
def features(): return ["vec_topk_ex", "cache_stats", "clear_cache"]
def build_info(): return ("0", "3.0", "test")
def cached_rows(): return 0
def refresh_errors(): return 0
def clear_cache(): pass
class PanicException(BaseException): pass
MODE = {"raise": None}
def vec_topk_ex(shards, query, k, scope=None, memory_class=None):
    if MODE["raise"]: raise MODE["raise"]
    return [(shards[0][0], shards[0][1], 1, 0.5)]
""".replace("__API__", str(native.REQUIRED_API))


class Breaker(NativeTestBase):
    def ready(self) -> native.NativeLayer:
        # canary needs a real vec_topk_ex over real databases, so trust the fake and skip it
        with mock.patch.dict(os.environ, {"MITRA_NATIVE": "on"}):
            layer = self.use(_GOOD)
            self.assertTrue(layer.available())
        return layer

    def test_ready_layer_serves_calls(self):
        self.assertEqual(self.ready().vec_topk([("a.db", "t")], b"x", 1), [("a.db", "t", 1, 0.5)])

    def test_has_gates_on_feature_names(self):
        layer = self.ready()
        self.assertTrue(layer.has("clear_cache"))
        self.assertFalse(layer.has("not_a_feature"))

    def test_panics_are_caught_and_trip_the_breaker(self):
        layer = self.ready()
        import mitra_rs
        mitra_rs.MODE["raise"] = mitra_rs.PanicException("boom")       # a BaseException, like pyo3's
        for _ in range(native.FAILURE_LIMIT):
            self.assertIsNone(layer.vec_topk([("a.db", "t")], b"x", 1))
        self.assertFalse(layer.available(), "breaker should be open")
        self.assertTrue(layer.health()["breaker_open"])
        mitra_rs.MODE["raise"] = None
        layer._open_until = 0                                          # cooldown over
        self.assertIsNotNone(layer.vec_topk([("a.db", "t")], b"x", 1))

    def test_ctrl_c_is_never_swallowed(self):
        layer = self.ready()
        import mitra_rs
        mitra_rs.MODE["raise"] = KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            layer.vec_topk([("a.db", "t")], b"x", 1)


class Sidecars(NativeTestBase):
    def test_finds_binary_in_env_dir_and_reports_missing_as_none(self):
        exe = "mitra-watch" + (".exe" if os.name == "nt" else "")
        bin_dir = Path(self.tmp.name) / "bin"
        bin_dir.mkdir()
        (bin_dir / exe).write_bytes(b"")
        with mock.patch.dict(os.environ, {"MITRA_BIN_DIR": str(bin_dir)}):
            self.assertEqual(native.NativeLayer.sidecar("watch"), bin_dir / exe)
            self.assertIsNone(native.NativeLayer.sidecar("no-such-helper"))


@unittest.skipUnless(os.environ.get("MITRA_RS_BUILD_DIR"), "set MITRA_RS_BUILD_DIR to test a real build")
class ShardStoreIntegration(NativeTestBase):
    """ShardStore.vec_topk through the real native layer: rows come back from the right table and corpus."""

    def store(self):
        from plugins.mitra.shards import ShardStore

        sys.path.insert(0, os.environ["MITRA_RS_BUILD_DIR"])
        vec = lambda *v: struct.pack(f"<{len(v)}f", *v)
        store = ShardStore(Path(self.tmp.name) / "brain")
        store.root.mkdir(parents=True)
        self.addCleanup(store.close)             # Windows cannot delete a database a connection still holds
        files = {}
        for corpus in ("alpha", "beta"):
            path = store.root / (corpus + ".db")
            files[corpus] = path
            for table, rows in (("memories", [("m-near", vec(1, 0)), ("m-far", vec(0, 1))]),
                                ("decisions", [("d-near", vec(0.9, 0.1)), ("d-far", vec(0, -1))])):
                conn = store.table_conn(path, table)
                for i, (text, v) in enumerate(rows):
                    conn.execute(f"INSERT INTO {table} (hash, ts, scope, kind, text, vector) VALUES (?,?,?,?,?,?)",
                                 (corpus + table + str(i), 1.0, "user", "note", corpus + ":" + text, v))
                conn.commit()
        # BOTH tables live in the same files, which the path-keyed mapping of the old code could not tell apart
        store.shards = lambda table: [files["alpha"], files["beta"]]
        return store, vec

    def test_each_hit_is_read_from_the_table_it_came_from(self):
        store, _vec = self.store()
        hits = store.vec_topk(("memories", "decisions"), [1.0, 0.0], 4)
        # query (1,0): the two m-near rows (cosine 1.0) then the two d-near rows (0.99). A mapping that labels every
        # hit with one table would still return self-consistent rows, so assert the exact identity of the results.
        self.assertEqual(sorted((t, row[1]) for t, row in hits), sorted([
            ("memories", "alpha:m-near"), ("memories", "beta:m-near"),
            ("decisions", "alpha:d-near"), ("decisions", "beta:d-near")]))

    def test_corpus_limits_the_search_before_the_top_k_is_taken(self):
        store, _vec = self.store()
        hits = store.vec_topk(("memories", "decisions"), [1.0, 0.0], 2, corpus="beta")
        self.assertEqual(len(hits), 2, "k=2 must be filled from beta alone")
        self.assertTrue(all(row[1].startswith("beta:") for _, row in hits))

    def test_unavailable_native_layer_returns_empty_so_the_caller_falls_back(self):
        store, _vec = self.store()
        with mock.patch.dict(os.environ, {"MITRA_NATIVE": "off"}):
            native.layer._mod, native.layer._state = None, "unloaded"
            try:
                self.assertEqual(store.vec_topk(("memories",), [1.0, 0.0], 3), [])
            finally:
                native.layer._state = "unloaded"


@unittest.skipUnless(os.environ.get("MITRA_RS_BUILD_DIR"), "set MITRA_RS_BUILD_DIR to test a real build")
class RealBuild(NativeTestBase):
    def test_matches_brute_force_and_tells_tables_apart(self):
        sys.path.insert(0, os.environ["MITRA_RS_BUILD_DIR"])
        layer = native.NativeLayer()
        self.assertTrue(layer.available(), layer.health())
        db = Path(self.tmp.name) / "one.db"
        con = sqlite3.connect(db)
        vec = lambda *v: struct.pack(f"<{len(v)}f", *v)
        for table, rows in (("alpha", [(1, vec(1, 0)), (2, vec(0, 1))]), ("beta", [(1, vec(0.8, 0.2))])):
            con.execute(f"CREATE TABLE {table} (id INTEGER PRIMARY KEY, vector BLOB, scope TEXT, memory_class TEXT)")
            con.executemany(f"INSERT INTO {table} VALUES (?,?,?,?)", [(i, v, "u", "f") for i, v in rows])
        con.commit()
        con.close()
        got = layer.vec_topk([(str(db), "alpha"), (str(db), "beta")], vec(1, 0), 3)
        self.assertEqual([(t, i) for _, t, i, _ in got], [("alpha", 1), ("beta", 1), ("alpha", 2)])


if __name__ == "__main__":
    unittest.main()
