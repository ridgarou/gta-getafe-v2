"""Controles sin motor del intercambio de celdas, planos de apoyo y recuperación."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from Tools.Unreal.cells import Source, ground_z, local_to_ue, unreal_cm
from Tools.Unreal.prepare import cell_mask, contacts, map_contract, materialize
from WorldBuilder.core import Invalid, Region
from WorldBuilder.glb import GLB, unpack, verify

REGION = Region.load("getafe-centro")
CELL = {"name": "e437800_n4461900", "bounds": [0, -100, 100, 0], "triangles": {"ground": 1}}
GROUND = CELL["name"] + "_ground"


def triangle():
    original = GLB(REGION)
    rows = {
        "p": np.array([[1, 2, 1], [1, 2, 3], [3, 4, 1]], dtype="<f4"),
        "indices": np.array([0, 1, 2], dtype="<u4"),
        "color": np.array([[121, 242, 73, 255]] * 3, dtype="u1"),
        "n": np.array([[-0.70710678, 0.70710678, 0]] * 3, dtype="<f4"),
    }
    original.add(GROUND, {"solid": rows}, {})
    return original, rows


class AxesAndFloorTests(unittest.TestCase):
    def test_one_reflection_and_world_origin(self):
        np.testing.assert_array_equal(unreal_cm(np.eye(3)), [[0, 100, 0], [0, 0, 100], [-100, 0, 0]])
        self.assertAlmostEqual(np.linalg.det(unreal_cm(np.eye(3)) / 100), -1)
        for east, north, z in [(6.5, -103.5, -2.05), (-13, -96, -1.88), (41, -41, -1.94), (103.8, 5.2, -1)]:
            ll = REGION.lonlat(east, north)
            expected = REGION.unreal(*ll, REGION.origin[2] + z)
            np.testing.assert_allclose(unreal_cm((east, z, -north)), expected, rtol=0, atol=1e-5)

    def test_crop_and_restore(self):
        source, rows = triangle()
        probe = {"xy_m": [1.5, -1.5], "cost": 1, "terrain_z_cm": 247}
        data, info = Source(source.bytes(), REGION).cell(CELL, [probe])
        self.assertEqual(info["location_cm"], [-5000, 5000, 0])
        self.assertEqual(info["triangles"], 1)
        self.assertEqual(verify(data), {"meshes": 1, "triangles": 1, "materials": 1})
        doc, _ = unpack(data)
        self.assertEqual(doc["extras"]["origin"], [437850, 4461950, 625])
        a = doc["accessors"][0]
        view = doc["bufferViews"][a["bufferView"]]
        _, blob = unpack(data)
        coords = np.frombuffer(blob, offset=view["byteOffset"], count=9, dtype="<f4").reshape(-1, 3)
        np.testing.assert_array_equal(local_to_ue(coords, [50, 0, 50]), unreal_cm(rows["p"]))
        contacts([probe])
        self.assertEqual(probe["feet_cm"], [-150, 150, 250])
        self.assertEqual(probe["delta_cm"], 3)

    def test_only_top_upward_facing_surface(self):
        _, rows = triangle()
        p = rows["p"]
        faces = np.array([0, 1, 2, 3, 4, 5, 8, 7, 6])
        surface = np.concatenate([p, p + [0, 1, 0], p + [0, 3, 0]])
        self.assertAlmostEqual(ground_z(surface, faces, 1.5, -1.5), 3.5)
        self.assertIsNone(ground_z(surface, faces, 2.5, -2.5))
        self.assertIsNone(ground_z(p, rows["indices"][::-1], 1.5, -1.5))

    def test_unverified_controls_rejected(self):
        for other in ({"cost": 0, "surface_z_cm": 1}, {"cost": 1}, {"surface_z_cm": 0}):
            with self.assertRaises(Invalid):
                contacts([{"id": "spawn", **other}])

    def test_invalid_scene_rejected(self):
        for change in (
            lambda doc: doc["nodes"][0].update(translation=[1, 0, 0]),
            lambda doc: doc["extras"].update(axes=["east", "south", "up"]),
            lambda doc: doc["materials"][0].update(doubleSided=True),
            lambda doc: doc["meshes"][0]["primitives"][0].update(mode=1),
            lambda doc: doc["accessors"][2].update(normalized=False),
        ):
            original, _ = triangle()
            change(original.doc)
            with self.assertRaises(Invalid):
                Source(original.bytes(), REGION).cell(CELL, [])

    def test_corrupt_layer_count_rejected(self):
        original, _ = triangle()
        with self.assertRaises(Invalid):
            Source(original.bytes(), REGION).cell(CELL | {"triangles": {"ground": 2}}, [])

    def test_private_export_rejected(self):
        for distribution in ("private-study", "unknown"):
            with self.assertRaisesRegex(ValueError, "región pública"):
                map_contract({"id": REGION.id, "distribution": distribution, "scope": "region"}, REGION)

    def test_cost_crop_uses_north_west_at_boundaries(self):
        costs = np.zeros((2000, 2000), dtype=np.uint8)
        costs[1000, 1000] = 2
        costs[1199, 1199] = 5
        points = [{"xy_m": p} for p in ([0, 0], [99.9, -99.9], [100, -50], [0, -100])]
        block = cell_mask(costs, CELL["bounds"], REGION, points)
        self.assertEqual((len(block), block[0], block[-1]), (40000, 2, 5))
        self.assertEqual([p.get("cost") for p in points], [2, 5, None, None])


class OutputSafetyTests(unittest.TestCase):
    def test_repeat_verifies_without_writes_or_cleanup(self):
        files = {"plan.json": b"{}", "m.bin": b"abc"}
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "temp"
            with self.assertRaises(Invalid):
                materialize(folder, files, verify_only=True)
            self.assertFalse(folder.exists())
            self.assertEqual(materialize(folder, files), "created")
            stamp = (folder / "m.bin").stat().st_mtime_ns
            self.assertEqual(materialize(folder, files), "verified")
            self.assertEqual((folder / "m.bin").stat().st_mtime_ns, stamp)
            with self.assertRaises(Invalid):
                materialize(folder, files | {"m.bin": b"tamper"})
            (folder / "artist.txt").write_text("intacto", encoding="utf-8")
            with self.assertRaises(Invalid):
                materialize(folder, files)
            self.assertEqual((folder / "artist.txt").read_text(encoding="utf-8"), "intacto")
            self.assertEqual((folder / "m.bin").read_bytes(), b"abc")

    def test_staging_refuses_parent_paths_and_links(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "out"
            with self.assertRaises(Invalid):
                materialize(folder, {"../outside": b"payload"})
            self.assertFalse(folder.exists())
            self.assertFalse((Path(work) / "outside").exists())
            folder.mkdir()
            source = Path(work) / "source"
            source.write_bytes(b"abc")
            (folder / "mask").symlink_to(source)
            with self.assertRaises(Invalid):
                materialize(folder, {"mask": b"abc"})
