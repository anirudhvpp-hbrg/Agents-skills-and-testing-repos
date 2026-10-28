"""Subprocess worker for test_close_race: readers use a store while another thread keeps closing it.
Before the fix, "shards" ended the process with an access violation (SQLite connection closed under a running statement).
A tolerated Python exception is fine; a crash is not.

    python -m plugins.mitra.tests._close_race_worker <shards|graph|commitments|ledger> [seconds]
"""
import sys
import tempfile
import threading
import time
from pathlib import Path


def build(kind: str):
    root = Path(tempfile.mkdtemp())
    if kind == "shards":
        from plugins.mitra.shards import ShardStore
        store = ShardStore(root)
        for i in range(400):
            store.add("memories", "dev", "src", f"id{i}", f"h{i}", 1000.0 + i, "user", "fact", f"alpha beta gamma number {i}", None)

        def use():
            store.fts("memories", "alpha", 20)
            store.shards("memories")
            store.has("memories", "h1")
        return use, store.close
    if kind == "graph":
        from plugins.mitra.graph import GraphStore
        store = GraphStore(root)
        for i in range(60):
            store.upsert(f"entity {i}")

        def use():
            store.find("entity", 10)
            store.get("entity 3")
            store.stats()
        return use, store.close
    if kind == "commitments":
        from plugins.mitra.commitments import Commitments
        led = Commitments(root / "c.db")
        led.capture("Run the soak test and then fix the proposer login.")

        def use():
            led.rows()
            led.capture("Fix item number 7 in the harness.")
        return use, led.close
    from plugins.mitra.learning_ledger import Ledger
    led = Ledger(root / "l.db")
    sid = led.add_source("some source text for the ledger", "user", "s1")

    def use():
        led._all("sources")
        led._get("sources", sid)
        led.count("sources")
    return use, led.close


def main(kind: str, seconds: float) -> int:
    use, close = build(kind)
    stop = time.monotonic() + seconds
    errors: set[str] = set()

    def reader() -> None:
        while time.monotonic() < stop:
            try:
                use()
            except Exception as exc:
                errors.add(type(exc).__name__)

    def closer() -> None:
        while time.monotonic() < stop:
            try:
                close()
            except Exception as exc:
                errors.add(type(exc).__name__)
            time.sleep(0.001)

    threads = [threading.Thread(target=reader) for _ in range(6)] + [threading.Thread(target=closer)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("finished", kind, "tolerated errors:", sorted(errors))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "shards", float(sys.argv[2]) if len(sys.argv) > 2 else 3.0))
