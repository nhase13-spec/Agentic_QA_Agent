#!/usr/bin/env python3
"""Skill format, installer, generic playbook, and instruction files."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))
import build_playbook  # noqa: E402
import install_skills  # noqa: E402
from skills_util import list_skills, split_frontmatter, support_dirs  # noqa: E402

LINK_RE = re.compile(r"\]\((\.\./[^)#\s]+)\)")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class TestSkillFormat(unittest.TestCase):
    def test_skills_found(self):
        names = [p.name for p in list_skills(REPO)]
        self.assertEqual(len(names), 14)
        self.assertIn("uaqa-orchestrator", names)
        self.assertEqual([p.name for p in support_dirs(REPO)], ["uaqa-common"])

    def test_frontmatter_follows_agent_skills_spec(self):
        for d in list_skills(REPO):
            with self.subTest(skill=d.name):
                meta, body = split_frontmatter((d / "SKILL.md").read_text(encoding="utf-8"))
                self.assertEqual(meta["name"], d.name, "name must match the folder")
                self.assertRegex(meta["name"], NAME_RE)
                self.assertLessEqual(len(meta["name"]), 64)
                desc = " ".join(str(meta["description"]).split())
                self.assertTrue(desc)
                self.assertLessEqual(len(desc), 1024)
                self.assertTrue(body.strip())

    def test_relative_links_resolve(self):
        for d in list_skills(REPO):
            text = (d / "SKILL.md").read_text(encoding="utf-8")
            for link in LINK_RE.findall(text):
                with self.subTest(skill=d.name, link=link):
                    self.assertTrue((d / link).resolve().is_file())

    def test_no_tool_specific_paths_in_skills(self):
        for f in (REPO / ".claude" / "skills").rglob("*.md"):
            text = f.read_text(encoding="utf-8")
            with self.subTest(file=f.name):
                self.assertNotIn(".cursor/skills", text)
                self.assertNotIn("AskQuestion", text)
                if f.name == "SKILL.md":
                    self.assertNotIn("py -3", text)

    def test_cursor_and_github_folders_are_not_committed_duplicates(self):
        # One committed copy avoids duplicate listings in tools that read several folders.
        self.assertFalse((REPO / ".cursor" / "skills").exists())
        self.assertFalse((REPO / ".github" / "skills").exists())


class TestPlaybook(unittest.TestCase):
    def test_committed_playbook_is_current(self):
        committed = (REPO / "docs" / "generic-playbook.md").read_text(encoding="utf-8")
        self.assertEqual(committed, build_playbook.build(REPO), "run: python3 scripts/python/build_playbook.py")

    def test_playbook_is_tool_neutral_and_complete(self):
        text = build_playbook.build(REPO)
        for d in list_skills(REPO):
            self.assertIn(f"### Stage: {d.name}", text)
        for bad in ("](../uaqa-common", "$ARGUMENTS", ".cursor/skills"):
            self.assertNotIn(bad, text)
        for letter in "ABCDE":
            self.assertIn(f"### Appendix {letter}:", text)

    def test_check_flag_detects_stale_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / "w"
            shutil.copytree(REPO / ".specify", work / ".specify")
            shutil.copytree(REPO / ".claude", work / ".claude")
            shutil.copytree(REPO / "scripts" / "python", work / "scripts" / "python", ignore=shutil.ignore_patterns("tests", "__pycache__"))
            run = lambda *a: subprocess.run([sys.executable, str(work / "scripts/python/build_playbook.py"), *a], capture_output=True, text=True)
            self.assertEqual(run("--check").returncode, 1)  # nothing written yet
            self.assertEqual(run().returncode, 0)
            self.assertEqual(run("--check").returncode, 0)
            (work / "docs/generic-playbook.md").write_text("stale\n")
            self.assertEqual(run("--check").returncode, 1)


class TestInstaller(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.project = Path(self._tmp.name) / "project"
        self.project.mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "install_skills.py"), "--project-root", str(self.project), *args],
            capture_output=True, text=True)

    def test_each_target_gets_all_skills_and_working_links(self):
        for target, rel in install_skills.TARGETS.items():
            with self.subTest(target=target):
                proc = self.run_cli("--target", target)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                dest = self.project / rel
                self.assertEqual(len(list(dest.glob("*/SKILL.md"))), 14)
                self.assertTrue((dest / "uaqa-common/references/safety-and-profile.md").is_file())
                for skill in dest.glob("*/SKILL.md"):
                    for link in LINK_RE.findall(skill.read_text(encoding="utf-8")):
                        self.assertTrue((skill.parent / link).resolve().is_file(), f"{skill}: {link}")

    def test_all_and_comma_lists(self):
        self.assertEqual(self.run_cli("--target", "all").returncode, 0)
        for rel in install_skills.TARGETS.values():
            self.assertTrue((self.project / rel / "uaqa-intake/SKILL.md").is_file())

    def test_existing_skills_skipped_then_forced(self):
        self.run_cli("--target", "claude")
        marker = self.project / ".claude/skills/uaqa-intake/SKILL.md"
        marker.write_text("local edit\n")
        out = json.loads(self.run_cli("--target", "claude").stdout)
        self.assertEqual(out["targets"]["claude"]["skills"]["uaqa-intake"], "skipped (exists)")
        self.assertEqual(marker.read_text(), "local edit\n")
        self.run_cli("--target", "claude", "--force")
        self.assertNotEqual(marker.read_text(), "local edit\n")

    def test_dry_run_writes_nothing(self):
        out = json.loads(self.run_cli("--target", "claude", "--dry-run").stdout)
        self.assertEqual(out["targets"]["claude"]["skills"]["uaqa-intake"], "would install")
        self.assertFalse((self.project / ".claude").exists())

    def test_unknown_target_rejected(self):
        proc = self.run_cli("--target", "vim")
        self.assertEqual(proc.returncode, 2)
        self.assertIn("unknown target", proc.stderr)

    def test_duplicate_warning_when_claude_folder_also_present(self):
        self.run_cli("--target", "claude")
        out = json.loads(self.run_cli("--target", "cursor").stdout)
        self.assertTrue(any("listed twice" in w for w in out["warnings"]))

    @unittest.skipIf(os.name == "nt", "symlinks need privileges on Windows")
    def test_symlink_mode(self):
        self.assertEqual(self.run_cli("--target", "copilot", "--symlink").returncode, 0)
        self.assertTrue((self.project / ".github/skills/uaqa-plan").is_symlink())
        self.assertTrue((self.project / ".github/skills/uaqa-plan/SKILL.md").is_file())

    def test_runtime_install_runs_end_to_end_in_another_project(self):
        proc = self.run_cli("--target", "claude", "--with-runtime")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse((self.project / ".specify/qa-profile.yml").exists())
        self.assertFalse((self.project / "scripts/python/tests").exists())
        py = lambda script, *a: subprocess.run(
            [sys.executable, str(self.project / "scripts/python" / script), *a],
            cwd=str(self.project), capture_output=True, text=True)
        setup = py("setup_qa_feature.py", "--ticket", "PROJ-1", "--domain", "general")
        self.assertEqual(setup.returncode, 0, setup.stderr)
        flow = py("qa_flow.py", "next", "--json")
        self.assertEqual(flow.returncode, 0, flow.stderr)
        self.assertEqual(json.loads(flow.stdout)["suggested_skill"], "uaqa-intake --only PRE")
        self.assertTrue((self.project / "specs/PROJ-1/spec.md").is_file())


class TestInstructionFiles(unittest.TestCase):
    def test_claude_md_imports_agents_md(self):
        self.assertTrue((REPO / "CLAUDE.md").read_text(encoding="utf-8").startswith("@AGENTS.md"))

    def test_copilot_instructions_point_to_shared_rules(self):
        text = (REPO / ".github" / "copilot-instructions.md").read_text(encoding="utf-8")
        for needle in ("AGENTS.md", ".specify/constitution.md", "docs/generic-playbook.md", "read-only"):
            self.assertIn(needle, text)

    def test_docs_link_to_portability(self):
        self.assertIn("PORTABILITY.md", (REPO / "README.md").read_text(encoding="utf-8"))
        self.assertIn("PORTABILITY.md", (REPO / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertTrue((REPO / "PORTABILITY.md").is_file())


if __name__ == "__main__":
    unittest.main()
