"""An instruction the user gave cannot silently disappear. The central test replays the failure it was built for."""
import tempfile
import unittest
from pathlib import Path

from plugins.mitra.commitments import Commitments, extract, handle

REAL_MESSAGE = ("Also read the complete conversation on Self-directed learner assessment and learn and take over that conversation into you and "
                "create a final harness and memory architecture which are custom built and highly integratable, full functional, secure and "
                "deeply tested in all the scenarios i run on and you can use some old LLM conversations form Dropbox to make them robust")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.c = Commitments(Path(self.tmp.name) / "c.db")
        self.addCleanup(self.c.close)


class Extraction(unittest.TestCase):
    def test_the_message_that_was_partly_skipped_yields_every_part(self):
        text = " | ".join(extract(REAL_MESSAGE)).lower()
        for part in ("read the complete conversation", "create a final harness", "use some old llm conversations"):
            self.assertIn(part, text)

    def test_plain_statements_and_chatter_are_not_captured(self):
        self.assertEqual(extract("Thanks, that looks good."), [])
        self.assertEqual(extract("ok"), [])

    def test_compound_requests_are_split(self):
        self.assertGreaterEqual(len(extract("Run the tests and then commit it. Also update the docs.")), 3)


class Gate(Base):
    def test_open_item_blocks_a_report_that_says_nothing_was_skipped(self):
        self.c.capture(REAL_MESSAGE)
        verdict = self.c.gate("All done. Nothing was skipped.")
        self.assertFalse(verdict["ok"])
        self.assertTrue(any("OPEN" in p for p in verdict["problems"]))

    def test_the_agent_cannot_skip_an_item(self):
        (cid,) = self.c.capture("Read the history and use it.")[:1]
        self.assertFalse(hasattr(self.c, "skip") or hasattr(self.c, "drop"))
        self.assertIn("error", handle(self.c, "commitments_update", {"id": cid, "state": "skipped", "note": "too big"}))
        self.assertIn("error", handle(self.c, "commitments_update", {"id": cid, "state": "waived", "note": "I decided"}))
        with self.assertRaises(ValueError):
            self.c.waive(cid, "")                  # even the user's waiver must carry their words
        self.assertEqual(self.c.rows()[0]["state"], "open")

    def test_done_needs_evidence(self):
        (cid,) = self.c.capture("Run the soak test.")[:1]
        with self.assertRaises(ValueError):
            self.c.done(cid, "  ")
        self.c.done(cid, "ran 25 min, 0 failures")
        self.assertTrue(self.c.gate("report")["ok"])

    def test_blocked_must_be_named_in_the_report(self):
        (cid,) = self.c.capture("Test against the production model.")[:1]
        self.c.block(cid, "needs a valid OAuth login")
        self.assertFalse(self.c.gate("Everything else is finished.")["ok"])
        self.assertTrue(self.c.gate(f"BLOCKED [C{cid}]: needs a valid OAuth login")["ok"])

    def test_reclassifying_is_visible_and_needs_a_reason(self):
        (cid,) = self.c.capture("Please keep it brief and clear.")[:1]
        with self.assertRaises(ValueError):
            self.c.not_actionable(cid, "")
        self.c.not_actionable(cid, "style preference, not a task")
        self.assertFalse(self.c.gate("done")["ok"])          # still has to be shown to the user

    def test_only_the_users_words_close_an_item_they_did_not_finish(self):
        self.c.capture("Build the telemetry pipeline.")
        self.c.capture("Actually drop the telemetry pipeline, not now.")
        states = {r["text"]: r["state"] for r in self.c.rows()}
        self.assertEqual(states["Build the telemetry pipeline."], "waived")

    def test_id_prefix_collisions_do_not_satisfy_the_gate(self):
        ids = [self.c.capture(f"Fix item number {n} in the harness.")[0] for n in range(1, 12)]
        for cid in ids:
            self.c.block(cid, "needs input")
        self.assertFalse(self.c.gate("BLOCKED [C11]")["ok"])    # naming C11 must not cover C1


class Persistence(Base):
    def test_open_items_survive_a_restart_and_return_in_the_prompt(self):
        self.c.capture("Read all my old conversations and use them.")
        path = self.c.path
        self.c.close()
        again = Commitments(path)
        self.addCleanup(again.close)
        self.assertIn("OPEN", again.render_open())
        self.assertIn("old conversations", again.render_open())

    def test_duplicate_messages_do_not_pile_up(self):
        self.c.capture("Run the soak test.")
        self.c.capture("Run the soak test.")
        self.assertEqual(len(self.c.rows()), 1)

    def test_empty_ledger_renders_nothing(self):
        self.assertEqual(self.c.render_open(), "")


if __name__ == "__main__":
    unittest.main()


class ProviderWiring(unittest.TestCase):  # Windows keeps SQLite files locked briefly, so cleanup errors are ignored here
    def setUp(self):
        import os
        from unittest import mock
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        env = mock.patch.dict(os.environ, {"MITRA_COMMITMENTS_PATH": str(Path(self.tmp.name) / "c.db"), "MITRA_COMMITMENTS": "1"})
        env.start()
        self.addCleanup(env.stop)
        from plugins.mitra.memory import MitraSQLProvider
        self.p = MitraSQLProvider(root=Path(self.tmp.name) / "brain")
        self.p.add = lambda *a, **k: True
        self.p._session_id = "s1"
        self.addCleanup(self.p.shutdown)

    def test_instruction_is_captured_and_comes_back_in_every_prompt(self):
        self.p.sync_turn("Please read all my old conversations and use them.", "On it.", session_id="s1")
        self.assertIn("old conversations", self.p.system_prompt_block())
        self.assertIn("old conversations", self.p.prefetch("anything"))

    def test_a_false_completion_claim_is_recorded_and_shown_next_turn(self):
        self.p.sync_turn("Read the history and fix the tests.", "All done. Nothing was skipped.", session_id="s1")
        self.assertTrue(self.p._gate_failure)
        self.assertIn("failed the check", self.p.system_prompt_block())

    def test_tools_exist_and_close_an_item_with_evidence(self):
        import json
        self.p.sync_turn("Run the soak test.", "", session_id="s1")
        names = [s["name"] for s in self.p.get_tool_schemas()]
        self.assertIn("commitments_update", names)
        out = json.loads(self.p.handle_tool_call("commitments_update", {"id": 1, "state": "done", "note": "ran 25 min"}))
        self.assertTrue(out.get("ok"), out)
        self.assertNotIn("soak test", self.p.system_prompt_block())

    def test_kill_switch_removes_everything(self):
        import os
        from unittest import mock
        with mock.patch.dict(os.environ, {"MITRA_COMMITMENTS": "0"}):
            self.p.sync_turn("Run the soak test.", "", session_id="s1")
            self.assertNotIn("commitment", self.p.system_prompt_block().lower())
            self.assertNotIn("commitments_list", [s["name"] for s in self.p.get_tool_schemas()])


class FromRealCorrections(unittest.TestCase):
    """Shapes taken from the user's own corrections in the archived sessions (paraphrased; no private content)."""

    def test_recheck_is_an_instruction(self):
        self.assertTrue(extract("It is not saved, recheck"))

    def test_a_stated_limit_is_a_requirement(self):
        for msg in ("I said I need only two files: the design file and the attribute file.", "Make the watchdog run every 1 hour, not 5 minutes."):
            with self.subTest(msg=msg):
                self.assertTrue(extract(msg))

    def test_remove_everywhere_is_kept_whole(self):
        (clause,) = extract("I told you to remove the old titles across the HTML. Sweep it clean.")[:1]
        self.assertIn("remove the old titles across the html", clause.lower())

    def test_a_promise_to_finish_is_kept(self):
        self.assertTrue(extract("Never stop until you have achieved what you promised."))


class EventLog(Base):
    """Design rule from the user's memory architecture (#43): no durable state only in a cache."""

    def setUp(self):
        super().setUp()
        import os
        from unittest import mock
        p = mock.patch.dict(os.environ, {"MITRA_EVENTS_DIR": str(Path(self.tmp.name) / "events")})
        p.start()
        self.addCleanup(p.stop)
        self.c.close()
        self.c = Commitments(Path(self.tmp.name) / "c2.db")
        self.addCleanup(self.c.close)

    def test_deleting_the_database_loses_nothing(self):
        a, b, d = (self.c.capture(t)[0] for t in ("Run the soak test.", "Build the telemetry pipeline.", "Fix the proposer login."))
        self.c.done(a, "ran 25 min")
        self.c.block(b, "needs OAuth")
        before = [(r["text"], r["state"], r["note"]) for r in self.c.rows()]
        self.c.close()
        (Path(self.tmp.name) / "c2.db").unlink()
        rebuilt = Commitments.rebuild(self.c.events, Path(self.tmp.name) / "restored.db")
        self.addCleanup(rebuilt.close)
        self.assertEqual([(r["text"], r["state"], r["note"]) for r in rebuilt.rows()], before)
        self.assertEqual(rebuilt.rows(("open",))[0]["id"], d)

    def test_a_waiver_survives_a_rebuild(self):
        self.c.capture("Build the telemetry pipeline.")
        self.c.capture("Actually drop the telemetry pipeline, not now.")
        rebuilt = Commitments.rebuild(self.c.events, Path(self.tmp.name) / "r.db")
        self.addCleanup(rebuilt.close)
        self.assertEqual(rebuilt.rows()[0]["state"], "waived")

    def test_old_rows_are_written_into_the_log_once(self):
        import sqlite3
        legacy = Path(self.tmp.name) / "legacy.db"
        con = sqlite3.connect(legacy)
        con.execute("create table commitments(id integer primary key autoincrement, session text, text text not null, "
                    "state text not null default 'open', note text not null default '', created real not null, updated real not null)")
        con.execute("insert into commitments(session,text,created,updated) values('s','Run the old task.',1.0,1.0)")
        con.commit()
        con.close()
        first = Commitments(legacy)
        first.close()
        second = Commitments(legacy)
        self.addCleanup(second.close)
        rebuilt = Commitments.rebuild(second.events, Path(self.tmp.name) / "r2.db")
        self.addCleanup(rebuilt.close)
        self.assertEqual([r["text"] for r in rebuilt.rows()], ["Run the old task."])


class SessionScope(Base):
    """A conversation sees its own instructions in full and only a count of the others; nothing is hidden or lost."""

    def test_other_conversations_are_counted_not_shown(self):
        self.c.capture("Run the soak test.", "dev-session")
        self.c.capture("Fix the venue list for Friday.", "chat-a")
        block = self.c.render_open("chat-a")
        self.assertIn("venue", block)
        self.assertNotIn("soak", block)
        self.assertIn("1 unresolved instruction(s) from other conversations", block)

    def test_a_report_is_only_judged_against_its_own_conversation(self):
        self.c.capture("Run the soak test.", "dev-session")
        self.assertTrue(self.c.gate("All done.", "chat-a")["ok"])
        self.assertFalse(self.c.gate("All done.", "dev-session")["ok"])
        self.assertFalse(self.c.gate("All done.")["ok"])            # unscoped stays strict

    def test_unscoped_listing_still_shows_everything(self):
        self.c.capture("Run the soak test.", "dev-session")
        self.c.capture("Fix the venue list.", "chat-a")
        self.assertEqual(len(self.c.rows()), 2)


class MoreVerbs(unittest.TestCase):
    def test_cover_and_friends_are_instructions(self):
        for msg in ("Cover inbound Telegram turns driven by a test.", "Confirm the gateway restarts cleanly.", "Stress the recall path for ten minutes."):
            with self.subTest(msg=msg):
                self.assertTrue(extract(msg))
