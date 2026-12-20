"""Controles de procedencia, versión e integridad de la galería del paseo."""

import json
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from Tools.Packaging import getafe, publish
from Tools.Packaging.gallery import REPORT, VISITS, check_png, review_browser, review_pair


def render(glb):
    return {
        "scene": glb,
        "width": 1440,
        "engine": "Blender 5.2.6 LTS · Cycles",
        "samples": 14,
        "frames": {
            name: {
                "light": [7, -6, 9],
                "exposure": -0.36,
                "sky": 0.39,
                "camera": [[41, -41, 0], [60, -10, 2], 24, 0],
                "sha256": glb,
            }
            for name in getafe.PAIRS
        },
    }


def session(mobile):
    return {
        "html": "c" * 64,
        "full_test": True,
        "browser": "Chromium",
        "network_requests": 0,
        "page_errors": 0,
        "offline": True,
        "direct_file": True,
        "mobile_emulation": mobile,
        "visits": VISITS,
        "images": {("mobile-" if mobile else "") + k + ".png": "d" * 64 for k in getafe.SHOTS},
    }


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        record = json.loads((REPORT / (getafe.LEGACY_TAG + ".json")).read_text(encoding="utf-8"))
        self.before = render(record["glb"])
        self.after = render("b" * 64)

    def test_compare_versions_and_size(self):
        review_pair(self.before, self.after, self.after["scene"])
        for bad in (
            {"width": 1280},
            {"samples": 8},
            {"engine": "inventado"},
            {"frames": {}},
            {"scene": "x" * 64},
        ):
            with self.assertRaises(ValueError):
                review_pair(self.before, self.after | bad, self.after["scene"])
        with self.assertRaises(ValueError):
            review_pair(self.after, self.before, self.before["scene"])

    def test_reject_image_reuse_and_different_viewpoint(self):
        for key in ("camera", "light", "sky", "exposure", "sha256"):
            after = deepcopy(self.after)
            frame = after["frames"]["portada"]
            frame[key] = self.before["frames"]["portada"][key] if key == "sha256" else None
            with self.assertRaises(ValueError):
                review_pair(self.before, after, after["scene"])

    def test_gallery_inventory_by_version(self):
        views = "Getafe-Vistas.zip"
        legacy = getafe.approved_members(views, getafe.LEGACY_TAG)
        previous = getafe.approved_members(views, getafe.PRIOR_TAG)
        current = getafe.approved_members(views, getafe.DEFAULT_TAG)
        self.assertEqual(len([s for s in legacy if s.endswith(".png")]), 22)
        self.assertEqual(len([s for s in previous if s.endswith(".png")]), 34)
        self.assertEqual(len([s for s in current if s.endswith(".png")]), 44)
        self.assertEqual(len(getafe.PREVIEWS), 10)
        self.assertEqual(len(current - previous), 10)
        self.assertLess(previous, current)
        self.assertEqual(
            getafe.EXTRA - getafe.PRIOR_EXTRA,
            {
                "Teatro-ahora.png",
                "Teatro-antes.png",
                "Getafe-Central-ahora.png",
                "Getafe-Central-antes.png",
            },
        )
        self.assertIn("Antes/acceso-teatro.png", current - previous)
        self.assertIn("Visor/mobile-estacion.png", current - previous)
        self.assertLessEqual(set(getafe.PREVIEWS.values()), current)
        self.assertIn("Comparar.html", current - legacy)
        self.assertIn("Antes/hospitalillo.png", legacy - current)

    def test_only_matching_browser_sessions(self):
        for mobile in (False, True):
            proof = session(mobile)
            review_browser(proof, proof["html"], mobile)
            for delta in [
                {"page_errors": 1},
                {"offline": False},
                {"network_requests": 1},
                {"images": {}},
                {"mobile_emulation": not mobile},
                {"visits": {}},
                {"html": "e" * 64},
                {"full_test": False},
            ]:
                with self.assertRaises(ValueError):
                    review_browser(proof | delta, proof["html"], mobile)

    def test_png_modified_wrong_size_or_metadata(self):
        with TemporaryDirectory() as name:
            path = Path(name) / "test.png"
            picture = Image.new("RGB", (36, 24))
            picture.save(path)
            check_png(path, picture.size, getafe.sha(path))
            with self.assertRaises(ValueError):
                check_png(path, (42, 28), getafe.sha(path))
            with self.assertRaises(ValueError):
                check_png(path, picture.size, "f" * 64)
            exif = Image.Exif()
            exif[315] = "no guardar autor personal"
            picture.save(path, exif=exif)
            with self.assertRaises(ValueError):
                check_png(path, picture.size, getafe.sha(path))

    def test_publish_requires_direct_file_and_same_previews(self):
        pictures = {
            s: f"{i:064x}"
            for i, s in enumerate(sorted(getafe.ZIP_MEMBERS["Getafe-Vistas.zip"]))
            if s.endswith(".png")
        }
        browser = [session(False), session(True)]
        files = {
            "Getafe-Vistas.zip": {"members": pictures},
            "Getafe-Centro.html": {"sha256": browser[0]["html"]},
            "Getafe-Mapa.zip": {"members": {"scene.glb": self.after["scene"]}},
            "Getafe-Centro.png": {"sha256": pictures["Visor/hospitalillo.png"]},
        }
        files.update({name: {"sha256": pictures[path]} for name, path in getafe.PREVIEWS.items()})
        manifest = {
            "files": files,
            "version": getafe.DEFAULT_TAG,
            "credits": ["OSM"],
            "checks": {"browser": browser[0]},
        }
        comparison = {
            "images": pictures,
            "credits": ["OSM"],
            "version": getafe.DEFAULT_TAG,
            "glb": self.after["scene"],
            "html": browser[0]["html"],
            "browser": browser,
        }
        publish.check_comparison(manifest, comparison)
        browser[1]["direct_file"] = False
        with self.assertRaisesRegex(ValueError, "apertura directa"):
            publish.check_comparison(manifest, comparison)
        browser[1]["direct_file"] = True
        files["Hospitalillo-ahora.png"]["sha256"] = pictures["Antes/portada.png"]
        with self.assertRaisesRegex(ValueError, "vista previa"):
            publish.check_comparison(manifest, comparison)
