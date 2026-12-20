import base64
import gzip
import hashlib
import html
import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from Scripts.checkpoint import (
    RELEASE,
    REQUIRED,
    ROOT,
    STATUS,
    VIEWS,
    check_download,
    check_published,
    compare_cache,
    github_state,
    inspect_docs,
    read_release,
    verify_cache,
)
from Tools.Packaging.package import EMBED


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

    def test_partial_cache_is_distinct_from_a_new_checkout(self):
        manifest = self.root / "WorldData/manifests/getafe-centro.lock.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"sha256": {"osm.json": "1" * 64, "mdt.tif": "2" * 64}}))
        self.assertNotIn("incomplete", verify_cache(self.root)["sources"])
        target = self.root / ".world/sources/getafe-centro"
        target.mkdir(parents=True)
        partial = verify_cache(self.root)["sources"]
        self.assertTrue(partial["incomplete"])
        self.assertNotIn("manifest_sha256", partial)
        self.assertEqual(partial["missing"], ["osm.json", "mdt.tif"])

    def test_partial_region_without_its_manifest_requires_review(self):
        path = self.root / ".world/output/getafe-centro"
        (path / "cells").mkdir(parents=True)
        self.assertEqual(verify_cache(self.root)["model"], "ausente")
        (path / "scene.glb").write_bytes(b"partial")
        with self.assertRaisesRegex(ValueError, "manifiesto"):
            verify_cache(self.root)

    def test_cached_viewer_is_compared_to_the_export_even_without_any_release(self):
        path = self.root / ".world/output/getafe-centro"
        viewer = self.root / ".world/viewer/Getafe-Centro.html"
        path.mkdir(parents=True)
        viewer.parent.mkdir(parents=True)
        notice = (ROOT / "Assets/Licenses/three-MIT.txt").read_text(encoding="utf-8")
        page = ["default-src 'none'", "script-src 'unsafe-inline'", html.escape(notice, quote=False)]
        hashes = {}
        for name in sorted(EMBED):
            blob = name.encode()
            (path / name).write_bytes(blob)
            checksum = hashlib.sha256(blob).hexdigest()
            hashes[name] = checksum
            encoded = base64.b64encode(gzip.compress(blob)).decode()
            page.append(
                f'<script type="application/octet-stream" id="{name}" data-sha="{checksum}">{encoded}</script>'
            )
        viewer.write_bytes("\n".join(page).encode("utf-8"))
        region = path / "manifest.json"
        region.write_text(json.dumps({"files": hashes}))
        result = verify_cache(self.root)
        self.assertEqual(result["viewer_check"]["glb_sha256"], hashes["scene.glb"])
        self.assertEqual(set(result["viewer_check"]["embedded"]), EMBED)
        (path / "scene.glb").write_bytes(b"new")
        hashes["scene.glb"] = hashlib.sha256(b"new").hexdigest()
        region.write_text(json.dumps({"files": hashes}))
        with self.assertRaisesRegex(ValueError, "visor"):
            verify_cache(self.root)

    def test_comparison_identifies_a_candidate_without_rejecting_it(self):
        manifest = {
            "files": {
                "Getafe-Fuentes.zip": {"members": {"getafe-centro.lock.json": "1" * 64}},
                "Getafe-Mapa.zip": {"members": {"manifest.json": "2" * 64, "scene.glb": "3" * 64}},
                "Getafe-Centro.html": {"sha256": "4" * 64},
            }
        }
        local = {
            "sources": {"manifest_sha256": "1" * 64},
            "model": {"manifest_sha256": "2" * 64},
            "glb_sha256": "3" * 64,
            "html_sha256": "4" * 64,
        }
        self.assertEqual(set(compare_cache(local, manifest).values()), {"coincide"})
        candidate = local | {"html_sha256": "5" * 64, "model": "ausente"}
        self.assertEqual(
            compare_cache(candidate, manifest),
            {"sources": "coincide", "model": "sin verificar", "glb": "coincide", "html": "distinto"},
        )

    def test_only_one_active_goal(self):
        path = self.root / "GOALS.md"
        text = path.read_text(encoding="utf-8").replace("| Pending |", "| Active |", 2)
        path.write_text(text, encoding="utf-8")
        self.assertTrue(any("un Goal activo" in e for e in inspect_docs(self.root)[1]))

    def test_unavailable_download_is_optional_but_incomplete_is_an_error(self):
        record = read_release(self.root)
        self.assertEqual(check_download(self.root, record), "ausente")
        path = self.root / ".world/downloads" / record["version"]
        path.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "incompleto"):
            check_download(self.root, record)
        self.assertEqual(list(path.iterdir()), [])

    def test_invalid_release_record(self):
        record = read_release(self.root)
        path = self.root / RELEASE
        for changes in ({"version": "../otro"}, {"commit": "HEAD"}, {"assets": {}}):
            path.write_text(json.dumps(record | changes), encoding="utf-8")
            with self.assertRaises(ValueError):
                read_release(self.root)
        for key, value in (("bytes", -1), ("sha256", "incompleto")):
            item = record["assets"]["manifest.json"]
            original = item[key]
            item[key] = value
            path.write_text(json.dumps(record), encoding="utf-8")
            self.assertTrue(any(str(RELEASE) in e for e in inspect_docs(self.root)[1]))
            item[key] = original

    def test_remote_inventory_and_moved_tag(self):
        record = read_release(self.root)
        ref = {"object": {"type": "commit", "sha": record["commit"]}}
        remote = {
            "draft": False,
            "prerelease": record["prerelease"],
            "published_at": record["published_at"],
            "tag_name": record["version"],
            "target_commitish": record["commit"],
            "assets": [
                {
                    "name": name,
                    "size": row["bytes"],
                    "state": "uploaded",
                    "digest": "sha256:" + row["sha256"],
                }
                for name, row in record["assets"].items()
            ],
        }

        def check():
            with patch("Scripts.checkpoint.query", side_effect=[json.dumps(ref), json.dumps(remote)]):
                check_published(record)

        check()
        remote["draft"] = True
        with self.assertRaisesRegex(ValueError, "publicación"):
            check()
        remote["draft"] = False
        remote["assets"][0]["digest"] = "sha256:" + "0" * 64
        with self.assertRaisesRegex(ValueError, "Adjunto remoto"):
            check()
        remote["assets"].pop()
        with self.assertRaisesRegex(ValueError, "Inventario"):
            check()
        ref["object"]["sha"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "etiqueta"):
            check()

    def test_milestone_counters_checked_independently_only_on_full_listing(self):
        def status(count):
            rows = [{"number": i + 1, "milestone": 2, "pr": i == 0} for i in range(count)]

            def respond(*args):
                if "issues?" in args[2]:
                    return json.dumps(rows)
                if "milestones?" in args[2]:
                    return json.dumps([{"number": 1, "open_issues": 3}, {"number": 2, "open_issues": 2}])
                return "[]"

            with patch("Scripts.checkpoint.query", side_effect=respond):
                return github_state()

        snapshot = status(2)
        first, second = snapshot["milestones"]
        self.assertEqual(first["open_issues"], 3)
        self.assertEqual(first["open_in_query"], [])
        self.assertEqual(second["open_in_query"], [1, 2])
        self.assertEqual([i["number"] for i in snapshot["issues"]], [2])
        self.assertNotIn("open_in_query", status(100)["milestones"][0])

    def test_unknown_remote_not_reported_as_empty(self):
        with patch("Scripts.checkpoint.query", side_effect=FileNotFoundError):
            self.assertEqual(github_state()["runs"], {"unknown": "FileNotFoundError"})
