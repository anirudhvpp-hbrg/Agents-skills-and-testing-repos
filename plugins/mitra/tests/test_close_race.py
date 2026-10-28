"""A store being closed while another thread queries it must never take the process down (it used to: access violation).

Each case runs in a child process, because the failure being guarded against is a native crash that would kill the test runner too.
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class CloseRace(unittest.TestCase):
    def run_worker(self, kind: str, seconds: float = 3.0):
        env = dict(os.environ, PYTHONPATH=str(ROOT))
        return subprocess.run([sys.executable, "-W", "ignore", "-m", "plugins.mitra.tests._close_race_worker", kind, str(seconds)],
                              cwd=ROOT, env=env, capture_output=True, text=True, timeout=120, check=False)

    def test_each_store_survives_being_closed_under_readers(self):
        for kind in ("shards", "graph", "commitments", "ledger"):
            with self.subTest(store=kind):
                r = self.run_worker(kind)
                self.assertEqual(r.returncode, 0, f"{kind} crashed or failed (exit {r.returncode}): {r.stderr[-400:]}")
                self.assertIn("finished " + kind, r.stdout)


if __name__ == "__main__":
    unittest.main()
