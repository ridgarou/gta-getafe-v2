import io
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from shapely import Point, Polygon

from WorldBuilder.acquire import clean_osm, overpass
from WorldBuilder.cadastre import compare, parse_parts
from WorldBuilder.core import Invalid, Region, canonical, write
from WorldBuilder.geo import Feature, extract, height, measure, road
from WorldBuilder.height import Terrain
from WorldBuilder.network import build, connectivity, route
from WorldBuilder.report import assess
from WorldBuilder.tests.data import fixture, sample


class Coordinates(unittest.TestCase):
    def setUp(self):
        self.r = Region.load("getafe-centro")

    def test_control_known_etrs89(self):
        x, y = self.r.xy(-3.7326, 40.3054)
        self.assertAlmostEqual(x + 437800, 437744.685, places=2)
        self.assertAlmostEqual(y + 4462000, 4461911.991, places=2)
        self.assertEqual(self.r.extent.area, 1_000_000)
        self.assertEqual(len(list(self.r.cells())), 100)

    def test_axes_and_units(self):
        for east, north, z in [(0, 1, 1), (1, 0, 0), (-412, 333, -8)]:
            v = self.r.unreal(*self.r.lonlat(east, north), 625 + z)
            np.testing.assert_allclose(v, [100 * north, 100 * east, 100 * z], atol=1e-4)
            np.testing.assert_allclose(
                self.r.from_unreal(*v), [*self.r.lonlat(east, north), 625 + z], atol=1e-9, rtol=0
            )

    def test_reject_malformed_region(self):
        for changes in (
            {"bounds": [1, 2, 0, 3]},
            {"id": "../foo"},
            {"epsg": 4326},
            {"cell": 0},
            {"osm_date": "bad"},
        ):
            with self.assertRaises(ValueError):
                replace(self.r, **changes)
        with self.assertRaises(Invalid):
            Region.load("../private")

    def test_overpass_uses_fixed_time_and_padding(self):
        q = overpass(self.r)
        self.assertIn(self.r.osm_date, q)
        self.assertIn("40.3007469,-3.7390767,40.3116466,-3.7248398", q)

    def test_dtm_interpolates_north_up(self):
        _, _, t = fixture()
        self.assertAlmostEqual(t.at(-57.5, 57.5), -1.87)
        self.assertEqual(t.heightmap()["values"][0][0], -148)
        self.assertGreater(t.at(0, -10), t.at(0, 10))
        self.assertAlmostEqual(t.at(60, -60), 4.24)
        with self.assertRaises(Invalid):
            t.at(61, 1)

    def test_dtm_reject_no_data_and_short_coverage(self):
        with self.assertRaises(Invalid):
            Terrain(self.r, np.full((201, 201), np.nan), -500, 500, 5)
        with self.assertRaises(Invalid):
            Terrain(self.r, np.zeros((200, 200)), -500, 500, 5)


class Topology(unittest.TestCase):
    def setUp(self):
        self.world, self.terrain = sample()

    def test_split_multipolygon_and_courtyard(self):
        b = next(f for f in self.world.of("building") if f.id == "r111")
        self.assertEqual(b.shape.area, 1200)
        self.assertFalse(b.shape.contains(Point(0, 0)))
        self.assertEqual(len(b.shape.interiors), 1)
        self.assertEqual(b.attrs["levels"], 4)
        self.assertEqual(b.attrs["height_m"], 12.65)
        self.assertTrue(b.shape.equals_exact(Feature.from_serial(b.serial()).shape, 1e-7))

    def test_invalid_is_repaired_and_deduplicated(self):
        r, d, _ = fixture()
        for i in [211, 212]:
            d.append({"type": "way", "id": i, "nodes": [14, 16, 15, 17, 14], "tags": {"building": "yes"}})
        w = extract(r, d)
        self.assertEqual(w.diagnostics.get("repaired"), 2)
        self.assertEqual(w.diagnostics.get("duplicate_areas"), 1)
        self.assertTrue(all(f.shape.is_valid for f in w.features))

    def test_missing_nodes_fail(self):
        r, d, _ = fixture()
        with self.assertRaises(Invalid):
            extract(r, d[1:])

    def test_graph_clipping_direction_and_reachability(self):
        g = build(self.world)
        a, b = g["edges"][:2]
        self.assertEqual(route(g, a["a"], b["b"], "car")[1], 100)
        self.assertEqual(route(g, b["b"], a["a"], "car"), ([], None))
        self.assertEqual(route(g, b["b"], a["a"], "walk")[1], 100)
        self.assertEqual(connectivity(g, "car")["nodes"], 3)
        self.assertEqual(connectivity(g, "walk")["weak_components"], 1)

    def test_crossings_without_a_shared_node_stay_separate(self):
        r, d, _ = fixture()
        next(e for e in d if e["id"] == 104)["nodes"] = [12, 13]
        self.assertEqual(connectivity(build(extract(r, d)))["weak_components"], 2)

    def test_attributes(self):
        self.assertAlmostEqual(measure("15 ft"), 4.572)
        self.assertIsNone(measure("15;20"))
        self.assertEqual(measure("3,5 m"), 3.5)
        self.assertEqual(height({"height": "9", "building:levels": "2"}, "w1", 0)["height_m"], 9)
        self.assertEqual(height({}, "x", 12), height({}, "x", 12))
        self.assertEqual(road({"highway": "residential", "junction": "roundabout"})["direction"], 1)
        self.assertEqual(road({"highway": "primary", "oneway": "-1"})["direction"], -1)
        self.assertFalse(road({"highway": "service", "access": "private"})["motor"])
        self.assertEqual(road({"highway": "residential", "width": "5.3", "lanes": "2"})["width_m"], 5.3)

    def test_metrics_and_order(self):
        s = assess(self.world, self.terrain, build(self.world))
        self.assertEqual(s["footprints"], 2)
        self.assertEqual(s["footprint_union_m2"], 1296)
        self.assertEqual(s["courtyards"], 1)
        r, d, _ = fixture()
        self.assertEqual(canonical(self.world.serial()), canonical(extract(r, list(reversed(d))).serial()))

    def test_cadastre_comparison(self):
        p = Polygon([(-20, -20), (-20, 20), (20, 20), (20, -20)])
        s, m = compare(self.world, [(p, 3)])
        self.assertEqual(s["level_sample"], 1)
        self.assertEqual(s["mae_floors"], 1)
        self.assertEqual(m["r111"]["mode"], 3)

    def test_cadastre_ignores_basements(self):
        source = b'<f xmlns="test"><featureMember><numberOfFloorsAboveGround>0</numberOfFloorsAboveGround></featureMember></f>'
        self.assertEqual(list(parse_parts(self.world.region, io.BytesIO(source))), [])


class Integrity(unittest.TestCase):
    def test_sanitized_and_conflict_checked(self):
        e = {
            "type": "node",
            "id": 4,
            "lat": 40,
            "lon": -3,
            "tags": {"phone": "123", "amenity": "bench"},
            "user": "sample",
        }
        safe = clean_osm(canonical({"elements": [e, e]}))
        self.assertEqual(len(safe["elements"]), 1)
        self.assertNotIn("user", safe["elements"][0])
        self.assertEqual(safe["elements"][0]["tags"], {"amenity": "bench"})
        for obj in (
            {"elements": []},
            {"elements": [e], "remark": "timeout"},
            {"elements": [e, dict(e, lat=41)]},
        ):
            with self.assertRaises(Invalid):
                clean_osm(canonical(obj))

    def test_unchanged_files_not_replaced(self):
        with TemporaryDirectory() as tmp:
            dst = Path(tmp) / "test"
            self.assertTrue(write(dst, b"a"))
            self.assertFalse(write(dst, b"a"))
            self.assertTrue(write(dst, b"b"))
            self.assertEqual(dst.read_bytes(), b"b")
