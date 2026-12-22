#!/usr/bin/env python3
"""Stage-by-stage progression tests for qa_flow.suggest()."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
        self.assertEqual(payload["suggested_skill"], "uaqa-sources")
        pending = [r["stage"] for r in payload["stages"] if not r["done"]]
        self.assertIn("sources", pending)
        self.assertIn("signoff", pending)


class TestSetupThenFlow(unittest.TestCase):
    """setup_qa_feature leaves spec stage pending; flow suggests INT after PRE."""

    def test_fresh_setup_spec_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "work"
            shutil.copytree(REPO / ".specify", work / ".specify")
            (work / ".specify" / "domains").mkdir(exist_ok=True)
            shutil.copy(REPO / ".specify" / "domains" / "general.yml", work / ".specify" / "domains" / "general.yml")
            scripts = work / "scripts" / "python"
            scripts.mkdir(parents=True)
            for name in ("common.py", "setup_qa_feature.py", "qa_flow.py"):
                shutil.copy(REPO / "scripts" / "python" / name, scripts / name)

            sys.path.insert(0, str(scripts))
            import importlib

            import common as common_mod

            argv = ["setup_qa_feature.py", "--name", "flow-test", "--domain", "general"]
            with mock.patch.object(common_mod, "repo_root", return_value=work), mock.patch.object(
                sys, "argv", argv
            ):
                setup_mod = importlib.import_module("setup_qa_feature")
                rc = setup_mod.main()
            self.assertEqual(rc, 0)
            specs = work / "specs"
            feat = next(p for p in specs.iterdir() if p.is_dir())
            intake = json.loads((feat / "checklists" / "intake-complete.json").read_text())
            self.assertFalse(intake["complete"])
            self.assertEqual(
                qa_flow.suggest(qa_flow.status_for(feat)),
                "uaqa-intake --only PRE",
            )
            _write_artifact(feat, "preflight/status.json")
            self.assertEqual(
                qa_flow.suggest(qa_flow.status_for(feat)),
                "uaqa-intake --only INT",
            )


if __name__ == "__main__":
    unittest.main()