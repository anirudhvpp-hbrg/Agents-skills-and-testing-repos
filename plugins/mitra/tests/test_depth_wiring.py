"""The opt-in depth layer (beliefs, as_of, token budget) and the guarantee that, flag off, the provider is unchanged."""
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from plugins.mitra import depth_wiring
from plugins.mitra.memory import MitraSQLProvider

HITS = [{"text": f"memory number {i} " + "x" * 200, "kind": "fact", "scope": "user", "ts": i, "class": "atomic", "ref": None} for i in range(6)]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ledger_file = Path(self.tmp.name) / "ledger" / "l.db"
        env = {"MITRA_LEDGER_PATH": str(self.ledger_file), "MITRA_COMMITMENTS_PATH": str(Path(self.tmp.name) / "c.db")}
        self.env = mock.patch.dict(os.environ, env)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.p = MitraSQLProvider(root=Path(self.tmp.name) / "brain")
        self.p.search_all = lambda *a, **k: list(HITS)
        self.addCleanup(lambda: depth_wiring.close(self.p))

    def call(self, name, **args):
        return json.loads(self.p.handle_tool_call(name, args))


class FlagOff(Base):
    def test_schemas_and_results_are_unchanged(self):
        with mock.patch.dict(os.environ, {depth_wiring.FLAG: "0", "MITRA_COMMITMENTS": "0"}):
            names = [s["name"] for s in self.p.get_tool_schemas()]
            self.assertEqual(names, ["memory_search", "memory_add", "memory_graph"])
            props = self.p.get_tool_schemas()[0]["parameters"]["properties"]
            self.assertNotIn("max_tokens", props)
            out = self.call("memory_search", query="q", max_tokens=1, subject="s")
            self.assertEqual(set(out), {"results"})
            self.assertEqual(len(out["results"]), 6)
            self.assertIn("unknown tool", self.p.handle_tool_call("memory_believe", {"subject": "a", "text": "b"}))
            self.assertFalse(self.ledger_file.exists())


class FlagOn(Base):
    def setUp(self):
        super().setUp()
        p = mock.patch.dict(os.environ, {depth_wiring.FLAG: "1"})
        p.start()
        self.addCleanup(p.stop)

    def test_schema_gains_the_options_and_the_tool(self):
        schemas = self.p.get_tool_schemas()
        self.assertIn("memory_believe", [s["name"] for s in schemas])
        self.assertTrue({"max_tokens", "subject", "as_of"} <= set(schemas[0]["parameters"]["properties"]))

    def test_budget_skips_and_counts_what_it_omits(self):
        full = self.call("memory_search", query="q")
        self.assertEqual(len(full["results"]), 6)
        small = self.call("memory_search", query="q", max_tokens=150)
        self.assertLess(len(small["results"]), 6)
        self.assertEqual(len(small["results"]) + small["omitted"], 6)

    def test_bad_budget_is_refused(self):
        for bad in (0, -3, "10", 1.5):
            self.assertIn("error", self.call("memory_search", query="q", max_tokens=bad))

    def test_reading_never_creates_the_ledger(self):
        out = self.call("memory_search", query="q", subject="nobody")
        self.assertEqual(out["beliefs"], [])
        self.assertFalse(self.ledger_file.exists())

    def test_belief_is_recorded_and_revised_without_deleting_history(self):
        first = self.call("memory_believe", subject="framework", text="Anirudh loves React")
        self.assertTrue(first["saved"], first)
        t0 = time.time()
        time.sleep(0.05)
        second = self.call("memory_believe", subject="framework", text="Anirudh now uses Vue")
        self.assertTrue(second["saved"], second)
        now = self.call("memory_search", query="q", subject="framework")["beliefs"]
        self.assertEqual([b["text"] for b in now], ["Anirudh now uses Vue"])
        before = self.call("memory_search", query="q", subject="framework", as_of=t0)["beliefs"]
        self.assertEqual([b["text"] for b in before], ["Anirudh loves React"])
        self.assertEqual(depth_wiring.ledger(self.p).count("beliefs"), 2)

    def test_scopes_do_not_leak(self):
        self.call("memory_believe", subject="s", text="client A secret plan", scope="client-a")
        other = self.call("memory_search", query="q", subject="s", scope="client-b")["beliefs"]
        self.assertEqual(other, [])

    def test_missing_fields_are_reported_not_raised(self):
        self.assertIn("error", self.call("memory_believe", subject="", text="x"))

    def test_ledger_chain_verifies_after_use(self):
        self.call("memory_believe", subject="a", text="one")
        self.call("memory_believe", subject="a", text="two")
        self.assertTrue(depth_wiring.ledger(self.p).verify_audit())


if __name__ == "__main__":
    unittest.main()
