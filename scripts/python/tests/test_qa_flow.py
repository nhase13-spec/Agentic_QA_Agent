#!/usr/bin/env python3
"""Stage-by-stage progression tests for qa_flow.suggest()."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))
import qa_flow  # noqa: E402


def _write_artifact(feature: Path, rel: str) -> None:
    path = feature / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if rel == "checklists/intake-complete.json":
        path.write_text(json.dumps({"complete": True}) + "\n", encoding="utf-8")
    elif rel.endswith(".json"):
        path.write_text("{}\n", encoding="utf-8")
    elif rel.endswith(".csv"):
        path.write_text("requirement_id,test_case_id,status\nFR-1,TC-1,not_run\n", encoding="utf-8")
    else:
        path.write_text("done\n", encoding="utf-8")


class TestQaFlowSuggest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.feature = Path(self._tmp.name) / "feature"

    def tearDown(self):
        self._tmp.cleanup()

    def _suggest(self) -> str:
        return qa_flow.suggest(qa_flow.status_for(self.feature))

    def test_empty_feature_suggests_preflight(self):
        self.feature.mkdir()
        self.assertEqual(self._suggest(), "uaqa-intake --only PRE")

    def test_template_spec_without_intake_flag_suggests_int(self):
        self.feature.mkdir(parents=True)
        (self.feature / "preflight").mkdir()
        (self.feature / "preflight" / "status.json").write_text("{}\n", encoding="utf-8")
        (self.feature / "spec.md").write_text("# template\n", encoding="utf-8")
        self.assertEqual(self._suggest(), "uaqa-intake --only INT")

    def test_intake_complete_false_still_suggests_int(self):
        self.feature.mkdir(parents=True)
        (self.feature / "preflight").mkdir(parents=True)
        (self.feature / "preflight" / "status.json").write_text("{}\n", encoding="utf-8")
        checklist = self.feature / "checklists"
        checklist.mkdir(parents=True)
        (checklist / "intake-complete.json").write_text(
            json.dumps({"complete": False}) + "\n", encoding="utf-8"
        )
        self.assertEqual(self._suggest(), "uaqa-intake --only INT")

    def test_progression_matches_stage_order(self):
        self.feature.mkdir()
        for stage_id, skill, rel, _pred in qa_flow.STAGES:
            with self.subTest(stage=stage_id):
                self.assertEqual(
                    self._suggest(),
                    skill,
                    f"expected next skill before writing {rel}",
                )
                _write_artifact(self.feature, rel)
        self.assertEqual(self._suggest(), "uaqa-bridge")

    def test_cli_next_json_on_example(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS / "qa_flow.py"),
                "next",
                "--feature-dir",
                str(REPO / "examples" / "demo-checkout"),
                "--json",
            ],
            cwd=str(REPO),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        first_pending = next(r for r in payload["stages"] if not r["done"])
        self.assertEqual(payload["suggested_skill"], first_pending["skill"])
        self.assertIn(payload["suggested_skill"], {skill for _, skill, _, _ in qa_flow.STAGES})
        # The example stops before sign-off, so sign-off is always pending.
        self.assertIn("signoff", [r["stage"] for r in payload["stages"] if not r["done"]])


class TestSetupThenFlow(unittest.TestCase):
    """Run the real scripts in a throwaway copy of the repo (no mocks, no sys.path changes).

    repo_root() resolves from the script's own location, so copying the scripts
    into the temp tree makes them operate on that tree.
    """

    def _run(self, work: Path, script: str, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(work / "scripts" / "python" / script), *args],
            cwd=str(work), capture_output=True, text=True, check=False,
        )

    def test_fresh_setup_spec_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            shutil.copytree(REPO / ".specify", work / ".specify", ignore=shutil.ignore_patterns("feature.json", "qa-profile.yml"))
            shutil.copytree(REPO / "scripts" / "python", work / "scripts" / "python",
                            ignore=shutil.ignore_patterns("tests", "__pycache__"))

            proc = self._run(work, "setup_qa_feature.py", "--name", "flow-test", "--domain", "general")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            feat = next(p for p in (work / "specs").iterdir() if p.is_dir())
            intake = json.loads((feat / "checklists" / "intake-complete.json").read_text())
            self.assertFalse(intake["complete"])

            def next_skill() -> str:
                out = self._run(work, "qa_flow.py", "next", "--json")
                self.assertEqual(out.returncode, 0, out.stderr)
                return json.loads(out.stdout)["suggested_skill"]

            self.assertEqual(next_skill(), "uaqa-intake --only PRE")
            _write_artifact(feat, "preflight/status.json")
            self.assertEqual(next_skill(), "uaqa-intake --only INT")


if __name__ == "__main__":
    unittest.main()