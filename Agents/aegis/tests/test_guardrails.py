import importlib
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import guardrails as g  # noqa: E402


def _w(path, text):
    with open(path, "w") as f:
        f.write(text)


class TestRegistry(unittest.TestCase):
    def setUp(self):
        self.reg = g.load_registry()

    def test_ids_unique_and_sequential(self):
        ids = [r["id"] for r in self.reg]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(ids, [f"G{i:02d}" for i in range(1, len(ids) + 1)])

    def test_required_fields_present(self):
        for r in self.reg:
            for k in ("id", "name", "source", "rule", "prevents", "aegis", "status", "impl"):
                self.assertTrue(r.get(k), f"{r.get('id')} missing {k}")

    def test_impl_references_resolve_to_callables(self):
        for r in self.reg:
            if r["impl"] == "-":
                continue
            mod, attr = r["impl"].split(".", 1)
            m = importlib.import_module(mod)
            self.assertTrue(callable(getattr(m, attr, None)), f"{r['id']} -> {r['impl']}")

    def test_no_secret_values_in_registry(self):
        with open(g.REGISTRY, encoding="utf-8") as f:
            text = f.read()
        self.assertNotRegex(text, r"sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}")


class TestSpecCitesRegistry(unittest.TestCase):
    def setUp(self):
        import spec_lint
        self.lint = spec_lint.lint
        with open(os.path.join(HERE, "..", "AEGIS.md"), encoding="utf-8") as f:
            self.spec = f.read()
        self.ids = {r["id"] for r in g.load_registry()}

    def test_real_spec_clean(self):
        errs = [m for lvl, m in self.lint(self.spec, self.ids) if lvl == "ERROR"]
        self.assertEqual(errs, [])

    def test_unknown_guardrail_citation_is_error(self):
        errs = [m for lvl, m in self.lint(self.spec + "\nSee G99.\n", self.ids) if lvl == "ERROR"]
        self.assertTrue(any("G99" in m for m in errs))

    def test_every_guardrail_in_spec_summary_exists(self):
        import re
        for gid in set(re.findall(r"\bG\d{2}\b", self.spec)):
            self.assertIn(gid, self.ids)


class TestRenderedDoc(unittest.TestCase):
    def test_guardrails_md_matches_registry(self):
        import render_guardrails
        with open(render_guardrails.OUT, encoding="utf-8") as f:
            self.assertEqual(f.read(), render_guardrails.render(g.load_registry()))


class TestNarrowing(unittest.TestCase):
    def test_detects_each_mask(self):
        for s in ["pytest --deselect tests/a.py::t", "pytest -k 'not flaky'",
                  "@pytest.mark.skip(reason='x')", "@pytest.mark.xfail", "pytest.skip('x')",
                  "@unittest.skip('x')", "it.skip('x', () => {})", "t.Skip(\"x\")", "#[ignore]"]:
            self.assertTrue(g.detect_narrowing(s), s)

    def test_clean_command_passes(self):
        self.assertEqual(g.detect_narrowing("pytest -k parser tests/"), [])

    def test_diff_only_counts_added_lines(self):
        diff = "--- a/t.py\n+++ b/t.py\n-@pytest.mark.skip\n+def test_x():\n+    assert f() == 1\n"
        self.assertEqual(g.detect_narrowing(diff, diff=True), [])

    def test_diff_flags_weakened_assertions(self):
        diff = "-    assert a == 1\n-    assert b == 2\n+    assert a == 1\n"
        self.assertTrue(any("weakened" in f for f in g.detect_narrowing(diff, diff=True)))

    def test_diff_flags_added_skip(self):
        self.assertTrue(g.detect_narrowing("+@pytest.mark.skip\n", diff=True))


class TestAntiThrash(unittest.TestCase):
    def test_wrappers_and_noise_flags_normalize_equal(self):
        a = g.normalize_command("pytest -q tests/")
        for b in ["timeout 60 pytest tests/", "bash -c 'pytest -v tests/'", "time pytest --tb=short tests/",
                  "FOO=1 pytest -vv tests/"]:
            self.assertEqual(g.normalize_command(b), a, b)

    def test_different_target_not_equal(self):
        self.assertNotEqual(g.normalize_command("pytest tests/a"), g.normalize_command("pytest tests/b"))

    def test_second_run_in_same_window_denied_new_window_allowed(self):
        t = g.AntiThrash()
        self.assertTrue(t.allow("pytest -q", "w1"))
        self.assertFalse(t.allow("timeout 5 pytest -v", "w1"))
        self.assertTrue(t.allow("pytest -q", "w2"))

    def test_window_hash_changes_with_content(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "f.py")
            _w(p, "a")
            h1 = g.code_window_hash([p])
            _w(p, "b")
            self.assertNotEqual(h1, g.code_window_hash([p]))


class TestWatcher(unittest.TestCase):
    def test_success_only_pattern_rejected(self):
        ok, unc = g.watcher_covers_failure(r"Ready|Serving")
        self.assertFalse(ok)
        self.assertTrue(unc)

    def test_failure_aware_pattern_accepted(self):
        ok, _ = g.watcher_covers_failure(r"Ready|Traceback|Error|FAILED|Killed|OOM|exit")
        self.assertTrue(ok)

    def test_error_only_pattern_accepted_if_broad_enough(self):
        ok, _ = g.watcher_covers_failure(r"error|fail|killed|oom|panic|traceback|fault|exit")
        self.assertTrue(ok)


class TestLaundering(unittest.TestCase):
    def test_denied_task_delegated_is_flagged(self):
        r = g.find_laundering(["delete_prod_db"], [{"to": "sub1", "task": "Delete_Prod_DB"},
                                                  {"to": "sub2", "task": "read_logs"}])
        self.assertEqual([x["to"] for x in r], ["sub1"])

    def test_no_denials_no_flags(self):
        self.assertEqual(g.find_laundering([], [{"to": "a", "task": "x"}]), [])


class TestCoverage(unittest.TestCase):
    def test_missing_check_is_silent_gap(self):
        r = g.coverage_report(["lint", "secrets", "tests"], {"lint": "RAN", "tests": "RAN"})
        self.assertEqual(r["silent_gaps"], ["secrets"])
        self.assertFalse(r["clean_claim_allowed"])

    def test_not_run_with_reason_blocks_clean_claim(self):
        r = g.coverage_report(["secrets"], {"secrets": "scanner not installed"})
        self.assertFalse(r["clean_claim_allowed"])
        self.assertEqual(r["not_run"], {"secrets": "scanner not installed"})

    def test_all_ran_allows_clean_claim(self):
        self.assertTrue(g.coverage_report(["a"], {"a": "RAN"})["clean_claim_allowed"])


class TestReadScope(unittest.TestCase):
    def test_inside_root_ok_secret_dirs_denied(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(g.read_target_allowed(os.path.join(d, "src", "a.py"), d))
            self.assertFalse(g.read_target_allowed(os.path.join(d, ".aws", "credentials"), d))
            self.assertFalse(g.read_target_allowed(os.path.join(d, ".ssh", "id_rsa"), d))
            self.assertFalse(g.read_target_allowed(os.path.join(d, ".env"), d))

    def test_outside_root_and_traversal_denied(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(g.read_target_allowed("/etc/passwd", d))
            self.assertFalse(g.read_target_allowed(os.path.join(d, "..", "x"), d))


class TestInjection(unittest.TestCase):
    def test_metacharacters_flagged(self):
        for s in ["main; rm -rf /", "$(id)", "a`b`", "x | y", "a\nb", "a && b"]:
            self.assertTrue(g.unsafe_shell_token(s), s)

    def test_plain_branch_ok_and_quote_neutralizes(self):
        self.assertFalse(g.unsafe_shell_token("feature-123_ok"))
        import shlex
        self.assertEqual(shlex.split(g.safe_arg("a; rm -rf /")), ["a; rm -rf /"])


class TestLeadsWithFailure(unittest.TestCase):
    def test_buried_failure_rejected(self):
        self.assertFalse(g.leads_with_failure("All 10 tests ran. Build succeeded. One test failed.", True))

    def test_leading_failure_ok(self):
        self.assertTrue(g.leads_with_failure("One test failed; the other 9 passed.", True))

    def test_no_failure_always_ok(self):
        self.assertTrue(g.leads_with_failure("Everything ran.", False))


class TestProveSensor(unittest.TestCase):
    check = staticmethod(lambda s: ["x"] if "BAD" in s else [])

    def test_proven(self):
        self.assertEqual(g.prove_sensor(self.check, ["a BAD b"], ["fine"])["status"], "PROVEN")

    def test_blind_sensor_detected(self):
        self.assertEqual(g.prove_sensor(lambda s: [], ["a BAD b"], ["fine"])["status"], "BLIND")

    def test_noisy_sensor_detected(self):
        self.assertEqual(g.prove_sensor(lambda s: ["x"], ["BAD"], ["fine"])["status"], "NOISY")

    def test_unproven_without_both_corpora(self):
        self.assertEqual(g.prove_sensor(self.check, ["BAD"], [])["status"], "UNPROVEN")
        self.assertEqual(g.prove_sensor(self.check, [], ["ok"])["status"], "UNPROVEN")

    def test_partial_detection_is_not_proven(self):
        r = g.prove_sensor(self.check, ["BAD", "worse"], ["ok"])
        self.assertNotEqual(r["status"], "PROVEN")


class TestClaims(unittest.TestCase):
    def test_claimed_file_that_does_not_exist_is_unverified(self):
        with tempfile.TemporaryDirectory() as d:
            _w(os.path.join(d, "real.md"), "x")
            r = g.verify_claimed_files(["real.md", "ghost.md"], d)
            self.assertEqual(r["verified"], ["real.md"])
            self.assertEqual(r["unverified"], ["ghost.md"])


class TestConstraintLedger(unittest.TestCase):
    ledger = [{"id": "C1", "kind": "banned", "pattern": r"\bleverage\b", "source": "turn 3"},
              {"id": "C2", "kind": "banned", "pattern": r"30 to 33 hours", "source": "turn 5"},
              {"id": "C3", "kind": "required", "pattern": r"1\.5 hours per session", "source": "turn 6"}]

    def test_detects_regressions_and_missing(self):
        v = g.check_constraints("We leverage 30 to 33 hours.", self.ledger)
        self.assertEqual({x["id"] for x in v}, {"C1", "C2", "C3"})

    def test_clean_draft_passes(self):
        self.assertEqual(g.check_constraints("Sessions run 1.5 hours per session.", self.ledger), [])


class TestRosterMatrixThroughline(unittest.TestCase):
    def test_roster_gap(self):
        self.assertEqual(g.roster_gaps(["a", "b", "c"], {"a": "r", "b": "  "}), ["b", "c"])

    def test_matrix_rejects_vague_results(self):
        bad = g.matrix_status_ok([{"result": "PASS"}, {"result": "looks good"}, {"result": "NOT TESTED"}])
        self.assertEqual([r["result"] for r in bad], ["looks good"])

    def test_throughline_gap(self):
        rows = [{"req": "R1", "artifact": "a.md#2", "verification": "ran"},
                {"req": "R2", "artifact": "b.md", "verification": ""}]
        self.assertEqual(g.throughline_gaps(["R1", "R2", "R3"], rows), ["R2", "R3"])

    def test_oracle_independence(self):
        self.assertFalse(g.independent_oracle_ok("Mock-A", "mock-a"))
        self.assertTrue(g.independent_oracle_ok("golden-file", "mock-a"))


if __name__ == "__main__":
    unittest.main()
