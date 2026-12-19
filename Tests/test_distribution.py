"""Ensayos con paquetes sintéticos pequeños. Ninguna petición a GitHub."""

import io
import json
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from Scripts.checkpoint import check_download
from Tools.Packaging import getafe
from Tools.Packaging.package import make_zip, public_manifest
from WorldBuilder.core import digest


class Response(io.BytesIO):
    status = 200


class Distribution(unittest.TestCase):
    def setUp(self):
        d = TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.src = self.root / "server"
        self.src.mkdir()
        self.tag = getafe.DEFAULT_TAG
        self.manifest = {
            "version": self.tag,
            "repository": getafe.REPO,
            "commit": "d" * 40,
            "unreal": None,
            "type": "technical",
            "region": "getafe-centro",
            "region_sha256": "a" * 64,
            "format": getafe.FORMAT,
            "files": {},
        }
        for name in sorted(getafe.BASE):
            p = self.src / name
            row = {}
            if name in getafe.ZIP_MEMBERS:
                row["members"] = make_zip(p, {k: k.encode() for k in getafe.ZIP_MEMBERS[name]})
            else:
                p.write_text(name)
            row.update(sha256=getafe.sha(p), bytes=p.stat().st_size)
            self.manifest["files"][name] = row
        (self.src / "manifest.json").write_text(json.dumps(self.manifest))
        self.expected = getafe.sha(self.src / "manifest.json")
        sums = "".join(f"{getafe.sha(p)}  {p.name}\n" for p in sorted(self.src.iterdir()))
        (self.src / "SHA256SUMS.txt").write_bytes(sums.encode())
        self.cache = self.root / "incoming"
        self.urls = []

    def serve(self, url):
        self.urls.append(url)
        return Response((self.src / url.rsplit("/", 1)[1]).read_bytes())

    def test_roundtrip_repeated_install_and_tamper(self):
        manifest = getafe.inspect_dir(self.src, expected=self.expected)
        dest = self.root / "install"
        folder = getafe.install(self.src, dest, manifest, getafe.BASE)
        scene = folder / "Getafe-Mapa/scene.glb"
        self.assertEqual(scene.read_bytes(), b"scene.glb")
        self.assertEqual(folder, getafe.install(self.src, dest, manifest, getafe.BASE))
        scene.write_bytes(b"edited")
        with self.assertRaises(ValueError):
            getafe.install(self.src, dest, manifest, getafe.BASE)
        self.assertEqual(scene.read_bytes(), b"edited")

    def test_download_is_selective_and_resumes(self):
        with patch.object(getafe, "request", side_effect=self.serve):
            _, chosen = getafe.download(self.cache, self.tag, ["visor"], self.expected)
            self.assertIn("Getafe-Centro.html", chosen)
            self.assertFalse((self.cache / "Getafe-Mapa.zip").exists())
            getafe.download(self.cache, self.tag, ["visor"], self.expected)
            self.assertEqual(sum(u.endswith(".html") for u in self.urls), 1)
            (self.cache / "Getafe-Centro.html").write_bytes(b"damaged")
            getafe.download(self.cache, self.tag, ["visor", "mapa"], self.expected)
            self.assertEqual(sum(u.endswith(".html") for u in self.urls), 2)
            self.assertTrue((self.cache / "Getafe-Mapa.zip").is_file())
            with self.assertRaises(ValueError):
                getafe.download(self.cache, "v1.0.0", ["mapa"], None)

    def test_checkpoint_matches_public_files_and_rejects_tampering(self):
        record = {
            "version": self.tag,
            "commit": self.manifest["commit"],
            "assets": {
                p.name: {"sha256": getafe.sha(p), "bytes": p.stat().st_size} for p in self.src.iterdir()
            },
        }
        folder = self.root / ".world/downloads" / self.tag
        folder.parent.mkdir(parents=True)
        self.src.rename(folder)
        self.assertEqual(check_download(self.root, record), "verificada")
        path = folder / "Getafe-Centro.html"
        previous = path.read_bytes()
        path.write_bytes(b"X" * len(previous))
        with self.assertRaisesRegex(ValueError, "verificación local"):
            check_download(self.root, record)
        self.assertEqual(path.read_bytes(), b"X" * len(previous))
        path.write_bytes(previous)
        record["assets"]["Getafe-Centro.html"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "contradice"):
            check_download(self.root, record)

    def test_wrong_trust_anchor_or_incomplete_list(self):
        with self.assertRaises(ValueError):
            getafe.inspect_dir(self.src, expected="0" * 64)
        (self.src / "SHA256SUMS.txt").write_text("")
        with self.assertRaises(ValueError):
            getafe.inspect_dir(self.src)

    def test_private_export_and_incomplete_scope(self):
        for scope, mode in [("region", "private-study"), ("cell", "technical")]:
            with self.assertRaises(ValueError):
                public_manifest({"id": "getafe-centro", "distribution": mode, "scope": scope})

    def test_manifest_cannot_add_other_files(self):
        self.manifest["files"]["private.zip"] = {"sha256": "a" * 64, "bytes": 22}
        with self.assertRaises(ValueError):
            getafe.validate_manifest(self.manifest, self.tag)

    def test_unexpected_and_corrupt_archive_members(self):
        key = "Getafe-Mapa.zip"
        path = self.src / key
        row = self.manifest["files"][key]
        row["members"]["scene.glb"] = "e" * 64
        with self.assertRaises(ValueError):
            getafe.verify_zip(path, row)
        with zipfile.ZipFile(path, "a") as z:
            z.writestr("../out", b"blocked")
        with self.assertRaises(ValueError):
            getafe.verify_zip(path, row, self.root / "extract")
        self.assertFalse((self.root / "out").exists())

    def test_version_size_and_expected_source(self):
        for delta in [
            {"format": "other"},
            {"repository": "another/owner"},
            {"commit": "HEAD"},
            {"unreal": "5.9"},
        ]:
            with self.assertRaises(ValueError):
                getafe.validate_manifest({**self.manifest, **delta}, self.tag)
        self.manifest["files"]["Getafe-Centro.html"]["bytes"] = 2**31
        with self.assertRaises(ValueError):
            getafe.validate_manifest(self.manifest, self.tag)
        self.assertFalse(getafe.allowed("http://github.com/x"))
        self.assertFalse(getafe.allowed("https://github.com.example.org/test"))
        self.assertTrue(getafe.allowed("https://release-assets.githubusercontent.com/download"))

    def test_interrupted_transfer_preserves_previous_file(self):
        p = self.root / "approved"
        p.write_bytes(b"old")
        with (
            patch.object(getafe, "request", return_value=Response(b"short")),
            self.assertRaises(ValueError),
        ):
            getafe.acquire("https://github.com/example", p, 8, digest(b"complete"))
        self.assertEqual(p.read_bytes(), b"old")
