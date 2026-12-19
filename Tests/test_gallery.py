"""La muestra visual de la primera entrega es inmutable y acotada."""

import json
import unittest
from unittest.mock import patch

from PIL import Image

from Tools.Packaging.getafe import ZIP_MEMBERS, sha
from Tools.Packaging.package import ROOT, collect_gallery


class VisualBaseline(unittest.TestCase):
    def setUp(self):
        self.base = ROOT / "Docs/Mapping/FidelityReports"
        self.record = json.loads((self.base / "v0.1.0-alpha.1.json").read_text(encoding="utf-8"))
        self.model = {"files": {"scene.glb": self.record["glb"]}, "credits": self.record["credits"]}
        self.notices = {
            "THIRD_PARTY_NOTICES.md": ROOT / "THIRD_PARTY_NOTICES.md",
            "three-MIT.txt": ROOT / "Assets/Licenses/three-MIT.txt",
        }

    def test_baseline_and_receipts(self):
        data = self.record
        directory = self.base / "Centro"
        expected = {p.relative_to(directory).as_posix() for p in directory.rglob("*.png")}
        self.assertEqual(expected, set(data["images"]))
        self.assertEqual(len(expected), 22)
        self.assertEqual(len(set(data["images"].values())), len(expected))
        self.assertLess(sum((directory / k).stat().st_size for k in expected), 25 * 1024**2)
        for name, checksum in data["images"].items():
            f = directory / name
            self.assertEqual(sha(f), checksum)
            with Image.open(f) as im:
                self.assertNotIn(34853, im.getexif())
        self.assertNotEqual(data["glb"], data["before_glb"])
        with patch(
            "Tools.Packaging.package.sha", side_effect=lambda p: data["html"] if p == "viewer" else sha(p)
        ):
            entries = collect_gallery(self.model, "viewer", self.notices)
        self.assertEqual(set(entries), ZIP_MEMBERS["Getafe-Vistas.zip"])

    def test_wrong_model_rejected_before_publication(self):
        self.model["files"]["scene.glb"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "otro modelo"):
            collect_gallery(self.model, "viewer", self.notices)
