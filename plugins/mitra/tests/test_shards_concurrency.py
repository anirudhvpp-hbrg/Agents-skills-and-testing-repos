"""Threads sharing one store must never see each other's rows. Before the fix, shards() under concurrent use sometimes returned another
table's shard files plus the brain folder itself, which then failed to open as a database ("unable to open database file")."""
import tempfile
import threading
import time
import unittest
from pathlib import Path

from plugins.mitra.shards import ShardStore


class SharedStore(unittest.TestCase):
    def test_concurrent_readers_get_exactly_their_own_tables_shards(self):
        root = Path(tempfile.mkdtemp())
        seed = ShardStore(root)
        for i in range(30):
            seed.add("memories", "dev", "src", f"m{i}", f"hm{i}", 1000.0 + i, "user", "fact", f"alpha memory {i}", None)
            seed.add("decisions", "dev", "src", f"d{i}", f"hd{i}", 1000.0 + i, "user", "fact", f"alpha decision {i}", None)
        for k in range(16):      # many shards per table, as in the real brain, widens the window
            seed.add("chunks", "dev", "src", f"c{k}", f"hc{k}", 1000.0 + k, f"scope-{k}", "chunk", f"alpha chunk {k}", None)
            seed.add("enterprise", "dev", "src", f"e{k}", f"he{k}", 1000.0 + k, f"client-{k}", "fact", "alpha enterprise", None, subject=f"client-{k}")
        seed.close()
        want = {t: sorted(str(p) for p in ShardStore(root).shards(t)) for t in ("memories", "decisions", "enterprise", "chunks", "sessions", "nope")}
        lock, holder, stop, wrong = threading.Lock(), {"s": ShardStore(root)}, time.time() + 12, []

        def reader():
            while time.time() < stop:
                with lock:
                    s = holder["s"]
                for t, expected in want.items():
                    try:
                        got = sorted(str(p) for p in s.shards(t))
                    except Exception as exc:
                        wrong.append((t, repr(exc)))
                        continue
                    if got != expected:
                        wrong.append((t, got))

        def churn():
            while time.time() < stop:
                time.sleep(0.2)
                with lock:
                    old, holder["s"] = holder["s"], ShardStore(root)
                old.close()

        threads = [threading.Thread(target=reader) for _ in range(16)] + [threading.Thread(target=churn)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(wrong[:3], [])


if __name__ == "__main__":
    unittest.main()
