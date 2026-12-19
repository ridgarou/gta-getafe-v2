"""Controles de la región real con geometría independiente de los servicios remotos."""

import json
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from shapely import LineString, Point

from Tests.centro import FIXTURE, canonical_input, encode, prepare
from WorldBuilder import landmarks
from WorldBuilder.buildings import Buildings
from WorldBuilder.core import ROOT, Invalid, Region, read
from WorldBuilder.geo import extract, pieces
from WorldBuilder.mesh import Frame, Mesh, linear
from WorldBuilder.network import build, connectivity
from WorldBuilder.walk import obstacles


class Centro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = Region.load("getafe-centro")
        cls.elements = json.loads(canonical_input(cls.r))["elements"]
        cls.world = extract(cls.r, cls.elements)
        cls.manual = read(ROOT / "Assets/Original/getafe-centro.json")
        cls.route = read(ROOT / "Viewer/route.json")
        cls.hospital = cls.manual["models"]["r13844099"]
        cls.ground = SimpleNamespace(at=lambda x, y: 0.0)

    def test_roundtrip(self):
        self.assertEqual(len(self.elements), 24997)
        self.assertEqual(b"".join(encode(self.elements)), FIXTURE.read_bytes())

    def test_buildings_courtyards_and_axes(self):
        houses = self.world.of("building")
        roads = self.world.of("road")
        self.assertEqual(len(houses), 1511)
        self.assertEqual(sum(len(p.interiors) for f in houses for p in pieces(f.shape)), 117)
        self.assertEqual(len(roads), 432)
        self.assertEqual(len({r.tags["name"] for r in roads if "name" in r.tags}), 159)
        self.assertAlmostEqual(sum(f.shape.length for f in roads) / 1000, 33.4555, places=4)
        self.assertEqual(connectivity(build(self.world), "walk")["largest_component"], 1200)

    def test_requested_views_are_on_the_documented_streets(self):
        # Distancia al eje de referencia. No presupone seguridad ni acceso real.
        for key, name, lon, lat in [
            ("w124281993", "Calle del Hospital de San José", -3.730617, 40.306278),
            ("w407180861", "Calle Madrid", -3.731471, 40.305831),
            ("w93651763", "Plaza de la Constitución", -3.731818, 40.305279),
        ]:
            f = next(f for f in self.world.features if f.id == key)
            self.assertEqual(f.tags["name"], name)
            self.assertLess(f.shape.distance(Point(*self.r.xy(lon, lat))), 0.5)

    def test_door_on_short_wall_facing_calle_madrid(self):
        # Los dos puntos proceden del anillo OSM, independientes del marco del modelo.
        west = LineString([(116.534, 1.751), (114.335, -3.204)])
        front = west.centroid
        building = next(b for b in self.world.of("building") if b.id == "r13844099")
        self.assertTrue(building.shape.boundary.buffer(0.01).covers(west))
        self.assertEqual(len(building.shape.interiors), 1)
        marker = next(p for p in self.route["stops"] if p["id"] == "hospital")
        self.assertLess(front.distance(Point(*marker["look"][:2])), 0.01)
        self.assertEqual(marker["xy"], self.hospital["view"][:2])
        self.assertEqual(marker["look"], self.hospital["view"][3:])
        eye = np.array(marker["xy"])
        target = np.array(front.coords[0])
        direction = (eye - target) / math.dist(eye, target)
        self.assertLess(direction[0], -0.8)
        sight = LineString([eye, target + direction * 0.4])
        self.assertFalse(any(f.shape.intersects(sight) for f in self.world.of("building")))
        # Comprobar la hoja en la malla, además del archivo de configuración.
        mesh = Mesh()
        landmarks.create(mesh, self.ground, self.hospital)
        batch = mesh.freeze()["solid"]
        mask = (batch["color"] == linear("73472e")).all(axis=1)
        self.assertGreater(mask.sum(), 15)
        door = batch["p"][mask][:, [0, 2]] * [1, -1]
        normal = batch["n"][mask][:, [0, 2]] * [1, -1]
        self.assertTrue(np.all(normal @ direction > 0.99))
        self.assertLess(max(west.distance(Point(*p)) for p in door), 0.14)
        self.assertLess(math.dist((door.max(axis=0) + door.min(axis=0)) / 2, target), 0.15)

    def test_portal_collision_and_outdated_anchor(self):
        frame = Frame(None, self.hospital["anchor"], self.hospital["right"])
        geom = list(
            obstacles(self.world, SimpleNamespace(props=[]), {"models": {"r13844099": self.hospital}})
        )
        self.assertTrue(geom[-1].covers(Point(*frame.p(2.71, -0.23, 0)[:2])))
        self.assertFalse(any(g.covers(Point(*frame.p(2.71, -1.2, 0)[:2])) for g in geom))
        self.assertFalse(any(g.covers(Point(120, 1.3)) for g in geom))
        Buildings(self.world, self.ground, self.manual["models"], self.manual["frontages"])
        for wrong in ({"right": [-34, 13]}, {"wing": [[156.666, -14.387], [121, 0]]}):
            with self.assertRaisesRegex(Invalid, "frente corto"):
                Buildings(self.world, self.ground, {"r13844099": self.hospital | wrong})
        with self.assertRaisesRegex(Invalid, "frente peatonal"):
            Buildings(
                self.world,
                self.ground,
                {},
                {"w405341898": {"style": "ochre", "start": [0, 0], "end": [0, 1]}},
            )

    def test_preserve_local_osm(self):
        with TemporaryDirectory() as d:
            dst = Path(d) / "sources" / self.r.id / "osm.json"
            dst.parent.mkdir(parents=True)
            dst.write_bytes(b"edited")
            with self.assertRaises(Invalid):
                prepare(Path(d), self.r)
            self.assertEqual(dst.read_bytes(), b"edited")
