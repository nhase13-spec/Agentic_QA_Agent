#!/usr/bin/env python3
import json
import tempfile
import unittest
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common  # noqa: E402


class TestSafeNames(unittest.TestCase):
    def test_ticket_ok(self):
        self.assertEqual(common.safe_feature_folder_name("PROJ-123"), "PROJ-123")

    def test_rejects_traversal(self):
        with self.assertRaises(ValueError):
            common.safe_feature_folder_name("../etc")


class TestRelativize(unittest.TestCase):
    def test_external_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            other = Path(tmp) / "elsewhere" / "feat"
            other.mkdir(parents=True)
            rel = common.relativize_to_repo(root, other)
            self.assertTrue(rel.replace("\\", "/").endswith("elsewhere/feat"))


class TestYamlDomains(unittest.TestCase):
    def test_load_general_domain(self):
        root = common.repo_root()
        data = common.load_domain(root, "general")
        self.assertEqual(data.get("id"), "general")
        ext = data.get("extensions") or {}
        self.assertIsInstance(ext, dict)


if __name__ == "__main__":
    unittest.main()