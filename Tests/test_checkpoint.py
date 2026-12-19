import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from Scripts.checkpoint import REQUIRED, ROOT, STATUS, VIEWS, github_state, inspect_docs, verify_cache


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        for name in REQUIRED:
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dest)

    def test_current_catalog(self):
        data, errors = inspect_docs()
        self.assertEqual(errors, [])
        self.assertIn("G05.1", data["goals"])
        self.assertIn("VR-0001", data["views"])

    def test_malformed_goals_and_duplicate_views(self):
        path = self.root / "GOALS.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace("| Pending |", "| Almost |"), encoding="utf-8"
        )
        with (self.root / VIEWS).open("a", encoding="utf-8") as f:
            f.write("\n| VR-0001 | Received |\n")
        _, errors = inspect_docs(self.root)
        self.assertTrue(any("Goal inválido" in e for e in errors))
        self.assertTrue(any("Petición inválida" in e for e in errors))

    def test_missing_checkpoint_order(self):
        with (self.root / STATUS).open("a", encoding="utf-8") as f:
            f.write("\n## CP-001 · error\n")
        self.assertTrue(any("únicos" in e for e in inspect_docs(self.root)[1]))

    def test_missing_inputs_are_distinct_from_corruption(self):
        self.assertEqual(verify_cache(self.root)["sources"], "ausente")
        folder = self.root / "WorldData/manifests"
        folder.mkdir(parents=True)
        (folder / "getafe-centro.lock.json").write_text(
            json.dumps({"sha256": {"file": "a", "../unsafe": "b"}})
        )
        result = verify_cache(self.root)
        self.assertEqual(result["sources"]["missing"], ["file"])
        self.assertEqual(result["sources"]["mismatches"], ["../unsafe"])

    def test_unknown_remote_not_reported_as_empty(self):
        with patch("Scripts.checkpoint.query", side_effect=FileNotFoundError):
            self.assertEqual(github_state()["runs"], {"unknown": "FileNotFoundError"})
