import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from Tools.AssetManagement import catalogue, check_graph, install, require_public, safe_path, verify
from WorldBuilder.core import ROOT, Invalid, digest, read


class Assets(unittest.TestCase):
    def setUp(self):
        self.rows = catalogue()
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.work = Path(d.name)

    def test_graph_sort_and_missing_required_asset(self):
        result = check_graph(self.rows[::-1])
        ids = [a["id"] for a in result]
        self.assertLess(ids.index("mdt05-centro"), ids.index("hitos-centro"))
        self.assertLess(ids.index("hitos-centro"), ids.index("postales-centro"))
        with self.assertRaises(Invalid):
            check_graph(self.rows[1:])

    def test_graph_cycles_duplicates_and_invalid_url(self):
        first = self.rows[0]
        for change in (
            {"requires": [first["id"]]},
            {"sha256": "0"},
            {"origin": "http://example.org"},
            {"origin": "https://name@foo.example/"},
            {"mode": "public"},
        ):
            with self.subTest(change=change), self.assertRaises(Invalid):
                check_graph([{**first, **change}])
        with self.assertRaises(Invalid):
            check_graph([first, first])

    def test_rights_gate(self):
        first = self.rows[0]
        for mode in ("account", "individual", "compiled-only", "prohibited", "original"):
            with self.subTest(mode=mode), self.assertRaises(Invalid):
                require_public({**first, "mode": mode})
        with self.assertRaises(Invalid):
            require_public({**first, "license": "CC0"})
        with self.assertRaises(Invalid):
            require_public({**first, "path": "private/analysis.json"})

    def test_path_rules(self):
        for unsafe in ("..", "../outside", "a/../outside", "a//b", "/tmp/file", "C:/file", "x\\y", "a./x"):
            with self.subTest(path=unsafe), self.assertRaises(Invalid):
                safe_path(self.work, unsafe)
        with patch.object(Path, "is_symlink", return_value=True), self.assertRaises(Invalid):
            safe_path(self.work, "foo/bar")

    def test_offline_assets_and_links(self):
        result = verify(self.work, local_only=True)
        self.assertEqual(len(result), 4)
        self.assertEqual(
            result["three-notice"].read_bytes(), (ROOT / "Assets/Licenses/three-MIT.txt").read_bytes()
        )
        with self.assertRaises(Invalid):
            verify(self.work)

    def test_unknown_reference_in_adjacent_frontage(self):
        real = ROOT / "Assets/Original/getafe-centro.json"
        bad = read(real)
        bad["frontages"]["w405341898"]["references"] = ["sin-procedencia"]
        with (
            patch("Tools.AssetManagement.read", side_effect=lambda p: bad if p == real else read(p)),
            self.assertRaisesRegex(Invalid, "sin referencia"),
        ):
            verify(self.work, local_only=True)

    def test_idempotent_install_and_tamper(self):
        fake = self.work / "region.dat"
        fake.write_bytes(b"synthetic")
        item = {**self.rows[0], "sha256": digest(fake.read_bytes())}
        with (
            patch("Tools.AssetManagement.verify", return_value={item["id"]: fake}),
            patch("Tools.AssetManagement.catalogue", return_value=[item]),
        ):
            a = install(self.work)
            path = self.work / a[item["id"]]["path"]
            before = path.stat().st_mtime_ns
            self.assertEqual(a, install(self.work))
            self.assertEqual(path.stat().st_mtime_ns, before)
            fake.write_bytes(b"corrupt")
            with self.assertRaises(Invalid):
                install(self.work)
            self.assertEqual(read(self.work / "installed/active.json")["assets"], a)
            self.assertEqual(path.read_bytes(), b"synthetic")
