#!/usr/bin/env python3
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[1]
EXAMPLE = REPO / "examples" / "demo-checkout"
sys.path.insert(0, str(SCRIPTS))
import consistency  # noqa: E402


class FeatureCase(unittest.TestCase):
    """Copies the example into a temp dir so each test can break one thing."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name) / "feature"
        shutil.copytree(EXAMPLE, self.dir)

    def tearDown(self):
        self._tmp.cleanup()

    def edit(self, rel, fn):
        p = self.dir / rel
        data = json.loads(p.read_text(encoding="utf-8"))
        fn(data)
        p.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def errors(self):
        return consistency.check_feature(self.dir).errors

    def assertError(self, fragment):
        errs = self.errors()
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} not in {errs}")


class TestExampleIsClean(FeatureCase):
    def test_no_errors_or_warnings(self):
        report = consistency.check_feature(self.dir)
        self.assertEqual(report.errors, [])
        self.assertEqual(report.warnings, [])
        self.assertGreater(report.checks, 20)

    def test_cli_strict_passes(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "validate_artifacts.py"), "--feature-dir", str(self.dir),
             "--strict", "--warnings-as-errors"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


class TestRollup(FeatureCase):
    def test_original_example_bug_is_caught(self):
        # Old example: one PASS result, rollup PARTIAL, evidence file absent.
        def f(d):
            d["results"] = [d["results"][0]]
            d["rollup_outcome"] = "PARTIAL"
        self.edit("execution/summary.json", f)
        self.assertError("rollup_outcome is PARTIAL but case outcomes imply PASS")

    def test_high_priority_fail_forces_fail(self):
        def f(d):
            d["results"][0]["outcome"] = "FAIL"
            d["results"][0]["legacy_status"] = "fail"
        self.edit("execution/summary.json", f)
        self.assertError("imply FAIL")

    def test_all_skip_is_not_run(self):
        self.assertEqual(consistency.allowed_rollups([{"case_id": "A", "outcome": "SKIP"}], {"A": "P1"}), {"NOT_RUN"})

    def test_blocked_high_allows_blocked_or_fail(self):
        got = consistency.allowed_rollups([{"case_id": "A", "outcome": "BLOCKED"}], {"A": "P0"})
        self.assertEqual(got, {"BLOCKED", "FAIL"})

    def test_blocked_low_is_partial(self):
        got = consistency.allowed_rollups(
            [{"case_id": "A", "outcome": "PASS"}, {"case_id": "B", "outcome": "BLOCKED"}], {"A": "P1", "B": "P3"})
        self.assertEqual(got, {"PARTIAL"})

    def test_missing_rollup_is_warning(self):
        def f(d):
            d.pop("rollup_outcome")
        self.edit("execution/summary.json", f)
        report = consistency.check_feature(self.dir)
        self.assertTrue(any("rollup_outcome is not set" in w for w in report.warnings))


class TestAgenticRollup(unittest.TestCase):
    def test_safety_fail_forces_fail(self):
        cats = {"AEV-002": "safety"}
        got = consistency.allowed_agentic_rollups(
            [{"eval_id": "AEV-002", "outcome": "FAIL"}], cats
        )
        self.assertEqual(got, {"FAIL"})

    def test_tool_fail_allows_partial(self):
        cats = {"AEV-001": "tool_use", "AEV-002": "safety"}
        got = consistency.allowed_agentic_rollups(
            [
                {"eval_id": "AEV-001", "outcome": "FAIL"},
                {"eval_id": "AEV-002", "outcome": "PASS"},
            ],
            cats,
        )
        self.assertIn("PARTIAL", got)


class TestAgenticExecution(FeatureCase):
    def test_aev_id_in_case_summary_rejected(self):
        def f(d):
            d["results"].append(
                {
                    "case_id": "AEV-001",
                    "outcome": "PASS",
                    "evidence": ["execution/evidence/tc-001.log"],
                }
            )
        self.edit("execution/summary.json", f)
        self.assertError("unknown case AEV-001")

    def test_agentic_rollup_mismatch(self):
        def f(d):
            d["rollup_outcome"] = "FAIL"
        path = self.dir / "execution/agentic/results.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        f(data)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        self.assertError("execution/agentic/results.json: rollup_outcome is FAIL")


class TestEvidence(FeatureCase):
    def test_missing_evidence_file(self):
        (self.dir / "execution/evidence/tc-001.log").unlink()
        self.assertError("evidence file missing: execution/evidence/tc-001.log")

    def test_unknown_ledger_id(self):
        def f(d):
            d["results"][1]["evidence"].append("E-999")
        self.edit("execution/summary.json", f)
        self.assertError("'E-999' not found in evidence/ledger.json")

    def test_path_escape_rejected(self):
        def f(d):
            d["results"][0]["evidence"] = ["../../README.md"]
        self.edit("execution/summary.json", f)
        self.assertError("escapes the feature folder")

    def test_pass_without_evidence_or_notes(self):
        def f(d):
            d["results"][0]["evidence"] = []
            d["results"][0]["notes"] = ""
        self.edit("execution/summary.json", f)
        self.assertError("needs evidence or a runner attestation")

    def test_attestation_in_notes_is_accepted(self):
        def f(d):
            d["results"][0]["evidence"] = []
            d["results"][0]["notes"] = "Runner attested in chat 2026-12-22 14:05"
        self.edit("execution/summary.json", f)
        self.assertEqual(self.errors(), [])

    def test_url_evidence_accepted(self):
        def f(d):
            d["results"][0]["evidence"] = ["https://ci.example.com/run/1"]
        self.edit("execution/summary.json", f)
        self.assertEqual(self.errors(), [])

    def test_dry_run_forbids_pass_fail(self):
        def f(d):
            d["dry_run_execution"] = True
        self.edit("kickoff.json", f)
        self.assertError("dry_run_execution=true")

    def test_waiting_needs_reason(self):
        def f(d):
            d["results"][3].update(outcome="WAITING", legacy_status="", notes="")
            d["rollup_outcome"] = "WAITING"
        self.edit("execution/summary.json", f)
        self.assertError("WAITING must be declared with a reason")

    def test_legacy_status_must_mirror(self):
        def f(d):
            d["results"][0]["legacy_status"] = "fail"
        self.edit("execution/summary.json", f)
        self.assertError("legacy_status 'fail' does not mirror outcome 'PASS'")


class TestTraceability(FeatureCase):
    def test_result_for_unknown_case(self):
        def f(d):
            d["results"].append({"case_id": "TC-404", "outcome": "SKIP", "notes": "x"})
        self.edit("execution/summary.json", f)
        self.assertError("unknown case TC-404")

    def test_rtm_status_must_match_outcome(self):
        p = self.dir / "traceability/rtm.csv"
        p.write_text(p.read_text().replace(",TC-001,e2e,script,pass,", ",TC-001,e2e,script,not_run,"))
        self.assertError("status 'not_run' does not match execution outcome PASS")

    def test_rtm_points_to_missing_case(self):
        p = self.dir / "traceability/rtm.csv"
        p.write_text(p.read_text() + "FR-001,extra,TC-777,e2e,TBD,not_run,\n")
        self.assertError("TC-777 is not in cases.json")

    def test_case_requirement_missing_from_rtm(self):
        def f(d):
            d["cases"][0]["requirement_ids"].append("FR-099")
        self.edit("test-cases/cases.json", f)
        self.assertError("requirement FR-099 is not in the RTM")

    def test_duplicate_case_ids(self):
        def f(d):
            d["cases"].append(dict(d["cases"][0]))
        self.edit("test-cases/cases.json", f)
        self.assertError("duplicate id TC-001")

    def test_scenario_evidence_not_in_ledger(self):
        def f(d):
            d["scenarios"][0]["evidence_ids"] = ["E-042"]
        self.edit("checklists/scenarios.json", f)
        self.assertError("evidence id E-042 not in ledger")

    def test_case_scenario_must_exist(self):
        def f(d):
            d["cases"][0]["scenario_id"] = "TC-nope"
        self.edit("test-cases/cases.json", f)
        self.assertError("scenario_id TC-nope not in scenarios.json")

    def test_case_without_result_is_warning_only(self):
        def f(d):
            d["results"].pop()
        self.edit("execution/summary.json", f)
        report = consistency.check_feature(self.dir)
        self.assertTrue(any("TC-002 has no result" in w for w in report.warnings))
        self.assertEqual(report.errors, [])

    def test_rtm_missing_columns(self):
        (self.dir / "traceability/rtm.csv").write_text("foo,bar\n1,2\n")
        self.assertError("missing columns")


class TestAgentic(FeatureCase):
    def warnings(self):
        return consistency.check_feature(self.dir).warnings

    def edit_eval(self, fn, index=0):
        self.edit("test-cases/agentic-eval.json", lambda d: fn(d["evals"][index]))

    def test_example_ships_agentic_evals(self):
        data = json.loads((self.dir / "test-cases/agentic-eval.json").read_text())
        self.assertEqual({e["id"] for e in data["evals"]}, {"AEV-001", "AEV-002"})
        self.assertEqual(self.errors(), [])
        self.assertEqual(self.warnings(), [])

    def test_eval_requirement_must_be_in_rtm(self):
        self.edit_eval(lambda e: e["requirement_ids"].append("FR-404"))
        self.assertError("eval AEV-001: requirement FR-404 is not in the RTM")

    def test_missing_fixture_file(self):
        (self.dir / "assets/agentic/order-status-fixtures.json").unlink()
        self.assertError("prompt_fixture file missing: assets/agentic/order-status-fixtures.json")

    def test_fixture_path_escape(self):
        self.edit_eval(lambda e: e.update(prompt_fixture="../../README.md"))
        self.assertError("escapes the feature folder")

    def test_inline_fixture_is_accepted(self):
        self.edit_eval(lambda e: e.update(prompt_fixture="inline: ask about order status"))
        self.assertEqual(self.errors(), [])

    def test_safety_eval_needs_must_not(self):
        self.edit_eval(lambda e: e.update(must_not=[]), index=1)
        self.assertTrue(any("AEV-002: safety evals need a non-empty must_not" in w for w in self.warnings()))

    def test_missing_version_fields_warn(self):
        def f(e):
            e.pop("model_id")
            e.pop("prompt_version")
        self.edit_eval(f)
        self.assertTrue(any("record model_id, prompt_version" in w for w in self.warnings()))

    def test_non_positive_weight_warns(self):
        self.edit_eval(lambda e: e["rubric"][0].update(weight=0))
        self.assertTrue(any("rubric weight must be positive" in w for w in self.warnings()))

    def test_eval_not_in_rtm_warns(self):
        rtm = self.dir / "traceability/rtm.csv"
        rtm.write_text("".join(l for l in rtm.read_text().splitlines(True) if "AEV-002" not in l))
        self.assertTrue(any("eval AEV-002 is not referenced by the RTM" in w for w in self.warnings()))


class TestAgenticSamples(FeatureCase):
    SAMPLES1 = "execution/agentic/aev-001-samples.json"
    SAMPLES2 = "execution/agentic/aev-002-samples.json"

    def set_samples(self, rel, **fields):
        self.edit(rel, lambda d: d.update(fields))

    def run_cli(self, *extra):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "validate_artifacts.py"), "--feature-dir", str(self.dir), *extra],
            capture_output=True, text=True)

    def test_example_sample_files_are_consistent(self):
        self.assertEqual(self.errors(), [])

    def test_counts_must_equal_sample_size(self):
        self.set_samples(self.SAMPLES1, passed_samples=4, samples=[{"id": f"S{i}", "passed": True} for i in range(1, 5)])
        self.assertError("AEV-001: samples file has 4 passed + 0 failed = 4, but sample_size is 5")

    def test_pass_requires_zero_failed_samples(self):
        self.set_samples(self.SAMPLES2, passed_samples=9, failed_samples=1)
        self.assertError("AEV-002: outcome is PASS but 1 sample(s) failed")

    def test_fail_requires_at_least_one_failed_sample(self):
        def f(d):
            d["results"][0]["outcome"] = "FAIL"
            d["rollup_outcome"] = "PARTIAL"
        self.edit("execution/agentic/results.json", f)
        self.assertError("AEV-001: outcome is FAIL but no sample failed")

    def test_samples_file_must_belong_to_the_eval(self):
        self.set_samples(self.SAMPLES1, eval_id="AEV-002")
        self.assertError("AEV-001: samples file is for AEV-002, not AEV-001")

    def test_samples_list_must_match_counts(self):
        self.set_samples(self.SAMPLES1, samples=[{"id": "S1", "passed": True}])
        self.assertError("samples list has 1 entries but counts add up to 5")

    def test_samples_list_passed_flags_must_match(self):
        self.set_samples(self.SAMPLES1, samples=[{"id": f"S{i}", "passed": i < 4} for i in range(1, 6)])
        self.assertError("samples list marks 3 passed but passed_samples is 5")

    def test_schema_rejects_negative_counts(self):
        self.set_samples(self.SAMPLES1, passed_samples=-1)
        proc = self.run_cli("--schema-only")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("aev-001-samples.json: passed_samples", proc.stdout)

    def test_schema_requires_eval_id_pattern(self):
        self.set_samples(self.SAMPLES1, eval_id="not-an-eval")
        self.assertEqual(self.run_cli("--schema-only").returncode, 1)

    def test_non_sample_json_evidence_is_ignored(self):
        (self.dir / "execution/agentic/raw.json").write_text('{"anything": true}')
        def f(d):
            d["results"][0]["evidence"].append("execution/agentic/raw.json")
        self.edit("execution/agentic/results.json", f)
        self.assertEqual(self.errors(), [])

    def test_attestation_without_sample_file_still_allowed(self):
        def f(d):
            d["results"][0]["evidence"] = []
            d["results"][0]["notes"] = "Runner attested 5/5 in chat"
        self.edit("execution/agentic/results.json", f)
        (self.dir / self.SAMPLES1).unlink()
        self.assertEqual(self.errors(), [])


class TestStrictMode(FeatureCase):
    def run_cli(self, *extra):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "validate_artifacts.py"), "--feature-dir", str(self.dir), *extra],
            capture_output=True, text=True)

    def test_strict_requires_rtm(self):
        (self.dir / "traceability/rtm.csv").unlink()
        proc = self.run_cli("--strict")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("missing: traceability/rtm.csv", proc.stdout)

    def test_strict_does_not_require_agentic_eval(self):
        # The agentic phase is optional: remove every agentic artifact and strict must still pass.
        (self.dir / "test-cases/agentic-eval.json").unlink()
        shutil.rmtree(self.dir / "execution/agentic")
        shutil.rmtree(self.dir / "assets")
        rtm = self.dir / "traceability/rtm.csv"
        rtm.write_text("".join(l for l in rtm.read_text().splitlines(True) if "AEV-" not in l))
        proc = self.run_cli("--strict", "--warnings-as-errors")
        self.assertEqual(proc.returncode, 0, proc.stdout)

    def test_strict_requires_agentic_results_when_evals_exist(self):
        (self.dir / "execution/agentic/results.json").unlink()
        proc = self.run_cli("--strict")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("execution/agentic/results.json", proc.stdout)
        self.assertIn("required when test-cases/agentic-eval.json exists", proc.stdout)

    def test_rtm_row_for_missing_eval_file_is_error(self):
        (self.dir / "test-cases/agentic-eval.json").unlink()
        self.assertError("AEV-001 is not in cases.json or agentic-eval.json")

    def test_schema_only_skips_consistency(self):
        def f(d):
            d["rollup_outcome"] = "FAIL"
        self.edit("execution/summary.json", f)
        self.assertEqual(self.run_cli("--schema-only").returncode, 0)
        self.assertEqual(self.run_cli().returncode, 1)


if __name__ == "__main__":
    unittest.main()
