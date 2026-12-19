"""Verificación aislada del suministro del piloto, sin acceso a los proveedores."""

import io
import unittest
import urllib.error
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from Tools.AssetManagement import snapshot
from WorldBuilder import acquire
from WorldBuilder.core import Region, read


class ProviderTest(unittest.TestCase):
    def setUp(self):
        self.url = acquire.sources(Region.load("getafe-centro"))["osm.json"]

    def error(self, code, headers=None):
        return urllib.error.HTTPError(self.url, code, "Gateway", headers or {}, None)

    @patch("WorldBuilder.acquire.time.sleep")
    @patch("WorldBuilder.acquire.urllib.request.build_opener")
    def test_gateway_one_retry_with_same_query(self, opener, sleep):
        response = io.BytesIO(b"complete")
        response.status = 200
        call = opener.return_value.open
        call.side_effect = [self.error(502), response]
        self.assertEqual(acquire.fetch(self.url), b"complete")
        sleep.assert_called_once_with(15)
        first, second = [r.args[0] for r in call.call_args_list]
        self.assertEqual(first.get_method(), "GET")
        self.assertEqual(second.get_method(), "POST")
        self.assertEqual(second.full_url + "?" + second.data.decode(), self.url)

    @patch("WorldBuilder.acquire.time.sleep")
    @patch("WorldBuilder.acquire.urllib.request.build_opener")
    def test_respect_limits_and_do_not_repeat_authentication_errors(self, opener, sleep):
        for error in (self.error(429), self.error(403), self.error(503, {"Retry-After": "120"})):
            opener.return_value.open.side_effect = error
            with self.assertRaises(urllib.error.HTTPError):
                acquire.fetch(self.url)
        sleep.assert_not_called()
        self.assertEqual(opener.return_value.open.call_count, 3)


class SnapshotTest(unittest.TestCase):
    def test_frozen_sources_match_lock(self):
        m = snapshot.metadata()
        r = Region.load("getafe-centro")
        for name, value in read(r.lock)["sha256"].items():
            self.assertEqual(value, m["members"][name])

    def test_reject_unaudited_snapshot(self):
        m = snapshot.metadata()
        for change in (
            {"tag": "another/tag"},
            {"bytes": 10_000_000},
            {"sha256": "bad"},
            {"members": m["members"] | {"mdt.tif": "e" * 64}},
            {"members": m["members"] | {"private.gml": "e" * 64}},
        ):
            with (
                patch.object(
                    snapshot,
                    "read",
                    side_effect=lambda p, c=change: (m | c) if p == snapshot.LOCK else read(p),
                ),
                self.assertRaises(ValueError),
            ):
                snapshot.metadata()

    def test_offline_never_calls_download_or_extracts_corrupt_zip(self):
        with (
            TemporaryDirectory() as d,
            patch.object(snapshot, "acquire") as download,
            patch.object(snapshot, "verify_zip") as unzip,
        ):
            work = Path(d)
            p = work / "archives" / snapshot.metadata()["tag"] / snapshot.INPUT
            p.parent.mkdir(parents=True)
            p.write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                snapshot.restore(work, True)
            download.assert_not_called()
            unzip.assert_not_called()
            self.assertFalse((work / "sources").exists())

    def test_preserve_local_changes(self):
        with (
            TemporaryDirectory() as d,
            patch.object(snapshot, "check_asset"),
            patch.object(snapshot, "verify_zip") as unzip,
        ):
            work = Path(d)
            osm = work / "sources/getafe-centro/osm.json"
            osm.parent.mkdir(parents=True)
            osm.write_bytes(b"owner edits")
            with self.assertRaisesRegex(ValueError, "modificación local"):
                snapshot.restore(work, True)
            unzip.assert_not_called()
            self.assertEqual(osm.read_bytes(), b"owner edits")
