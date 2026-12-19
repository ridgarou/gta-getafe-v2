"""Validar obstáculos del mapa sintético sin descargar datos de producción."""

import unittest
from types import SimpleNamespace

import numpy as np
from shapely import Point

from WorldBuilder.tests.data import sample
from WorldBuilder.walk import STEP, raster


class Walkability(unittest.TestCase):
    def setUp(self):
        world, _ = sample()
        props = [
            (Point(-32, 32), {"amenity": "bench"}, 0, "osm"),
            (Point(-40, -41), {"amenity": "fountain"}, 0, "osm"),
        ]
        self.nav = raster(world, SimpleNamespace(props=props), {})
        self.bounds = world.region.extent.bounds

    def cost(self, x, y):
        return self.nav[int((self.bounds[3] - y) / STEP), int((x - self.bounds[0]) / STEP)]

    def test_metric_size_and_border(self):
        self.assertEqual(self.nav.shape, (200, 200))
        self.assertEqual(self.nav.dtype, np.uint8)
        self.assertFalse(self.nav[[0, -1], :].any())
        self.assertFalse(self.nav[:, [0, -1]].any())

    def test_building_courtyard_and_padding(self):
        self.assertEqual(self.cost(19, 13), 0)
        self.assertEqual(self.cost(20.1, 13), 0)
        self.assertGreater(self.cost(21, 13), 0)
        self.assertGreater(self.cost(1, 1), 0)
        self.assertEqual(self.cost(30, 30), 0)
        self.assertGreater(self.cost(30, -30), 0)

    def test_osm_obstacles_block_passage(self):
        self.assertEqual(self.cost(-32.8, 32), 0)
        self.assertEqual(self.cost(-42, -41), 0)
        self.assertGreater(self.cost(-44, -41), 0)

    def test_prefers_footways(self):
        self.assertEqual(self.cost(0, -42), 1)
        self.assertLess(self.cost(29, -30), self.cost(29, -43))
        self.assertLess(self.cost(0, -42), self.cost(29, -30))
