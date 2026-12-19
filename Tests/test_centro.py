"""Controles de la región real con geometría independiente de los servicios remotos."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely import Point

from Tests.centro import FIXTURE, canonical_input, encode, prepare
from WorldBuilder.core import Invalid, Region
from WorldBuilder.geo import extract, pieces
from WorldBuilder.network import build, connectivity


class Centro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = Region.load("getafe-centro")
        cls.elements = json.loads(canonical_input(cls.r))["elements"]
        cls.world = extract(cls.r, cls.elements)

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

    def test_preserve_local_osm(self):
        with TemporaryDirectory() as d:
            dst = Path(d) / "sources" / self.r.id / "osm.json"
            dst.parent.mkdir(parents=True)
            dst.write_bytes(b"edited")
            with self.assertRaises(Invalid):
                prepare(Path(d), self.r)
            self.assertEqual(dst.read_bytes(), b"edited")
