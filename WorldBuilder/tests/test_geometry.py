import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from shapely import Point, Polygon

from WorldBuilder.core import ROOT, Invalid, canonical, digest
from WorldBuilder.generate import dependency_index, generate, validate_export
from WorldBuilder.glb import GLB, unpack, verify
from WorldBuilder.ground import Ground
from WorldBuilder.landmarks import RECIPES, create
from WorldBuilder.materials import textures
from WorldBuilder.mesh import Frame, Mesh, triangulate
from WorldBuilder.network import build
from WorldBuilder.report import assess
from WorldBuilder.tests.data import sample


class Geometry(unittest.TestCase):
    def setUp(self):
        self.world, self.terrain = sample()

    def test_triangulates_without_closing_holes(self):
        for f in self.world.of("building"):
            tris = triangulate(f.shape)
            self.assertAlmostEqual(sum(Polygon(t).area for t in tris), f.shape.area, places=5)
            self.assertTrue(all(f.shape.covers(Polygon(t)) for t in tris))
            self.assertFalse(any(Polygon(t).contains(Point(0, 0)) for t in tris))

    def test_ground_partition(self):
        g = Ground(self.world, self.terrain)
        for _, cell in self.world.region.cells():
            groups = g.cell(cell).freeze()
            projected = 0
            for b in groups.values():
                a, c, d = b["p"][b["indices"]].reshape(-1, 3, 3).transpose(1, 0, 2)
                cross = np.cross(c - a, d - a)
                self.assertTrue(np.all(cross[:, 1] > 0))
                projected += cross[:, 1].astype(float).sum() / 2
            self.assertAlmostEqual(projected, cell.area, delta=0.005)

    def test_glb_right_handed_y_up(self):
        mesh = Mesh()
        Frame(mesh, (1, 2), z=5).box(0, 0, 0, 6, 2, 4, "abc123")
        data = mesh.freeze()
        group = data["solid"]
        np.testing.assert_array_equal(group["p"].min(axis=0), [-2, 5, -3])
        np.testing.assert_array_equal(group["p"].max(axis=0), [4, 9, -1])
        glb = GLB(self.world.region)
        glb.add("shape", data, {})
        raw = glb.bytes()
        self.assertEqual(verify(raw)["triangles"], 12)
        self.assertEqual(unpack(raw)[0]["extras"]["axes"], ["E", "up", "-N"])
        for bad in (b"", raw[:-8], b"BAD!" + raw[4:]):
            with self.assertRaises(Invalid):
                verify(bad)

    def test_degenerate_triangles_filtered(self):
        m = Mesh()
        m.tri((1, 1, 1), (1, 1, 1), (2, 2, 2))
        self.assertEqual(m.freeze(), {})
        m.tri((1, 1, 1), (0, 0, 0), (2, 3, np.inf))
        with self.assertRaises(Invalid):
            m.freeze()

    def test_landmark_recipes_have_sources(self):
        data = json.loads((ROOT / "Assets/Original/getafe-centro.json").read_text())
        refs = json.loads((ROOT / "WorldData/references/centro.json").read_text())
        index = {v["id"]: v for v in refs}
        self.assertEqual(len(refs), len(index))
        for spec in data["models"].values():
            self.assertIn(spec["recipe"], RECIPES)
            self.assertTrue(spec["references"])
            for rid in spec["references"]:
                record = index[rid]
                self.assertTrue(record["url"].startswith("https://commons.wikimedia.org/wiki/File:"))
                for key in ["author", "date", "license", "confidence", "use", "notes"]:
                    self.assertTrue(record[key])
            m = Mesh()
            create(m, SimpleNamespace(at=lambda x, y: 0.0), spec)
            self.assertGreater(sum(len(batch["indices"]) for batch in m.freeze().values()), 100)

    def test_model_invalidation(self):
        r = self.world.region
        m = {"models": {}}
        stamp = dependency_index(self.world, self.terrain, m)(r.extent)
        m["models"]["r111"] = {"recipe": "townhall"}
        self.assertNotEqual(dependency_index(self.world, self.terrain, m)(r.extent), stamp)

    def test_deterministic_generation_repair_and_locality(self):
        w, t = self.world, self.terrain
        graph = build(w)

        def run(work):
            return generate(w, t, graph, assess(w, t, graph), work)

        with TemporaryDirectory() as tmp, patch("WorldBuilder.generate.textures", return_value=textures()):
            work = Path(tmp)
            first = run(work)
            folder = work / "output" / w.region.id
            key = validate_export(folder)
            self.assertEqual(key, first["content_sha256"])
            with patch("WorldBuilder.generate.create_tile", side_effect=AssertionError("Falló la caché")):
                second = run(work)
            self.assertEqual(canonical(first), canonical(second))
            tile = next((work / "cells").rglob("*.npz"))
            tile.write_bytes(b"bad")
            self.assertEqual(run(work), first)
            output = folder / "scene.glb"
            self.assertEqual(digest(output.read_bytes()), first["files"]["scene.glb"])
            output.write_bytes(b"corrupt")
            with self.assertRaises(Invalid):
                validate_export(folder)
