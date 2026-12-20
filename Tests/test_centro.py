"""Controles de la región real con geometría independiente de los servicios remotos."""

import json
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
from shapely import LineString, Point, Polygon, box
from shapely.ops import substring

from Tests.centro import FIXTURE, canonical_input, encode, prepare
from WorldBuilder import landmarks, ramon_y_cajal
from WorldBuilder.buildings import Buildings
from WorldBuilder.core import ROOT, Invalid, Region, read
from WorldBuilder.generate import dependency_index
from WorldBuilder.geo import extract, pieces
from WorldBuilder.ground import Ground
from WorldBuilder.mesh import Frame, Mesh, linear
from WorldBuilder.network import build, connectivity
from WorldBuilder.street import Decor
from WorldBuilder.streetscape import Promenade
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

    def test_viewpoints_for_fronts_are_clear_of_building_footprints(self):
        # Posiciones laterales, fuera del eje viario. Solo una comprobación geométrica.
        for key, lon, lat, xy in [
            ("w124281993", -3.730711, 40.306259, (106, 6)),
            ("w28095295", -3.732280, 40.309871, (-24, 408)),
        ]:
            spot = Point(*self.r.xy(lon, lat))
            self.assertLess(spot.distance(Point(*xy)), 0.1)
            self.assertGreater(min(f.shape.distance(spot) for f in self.world.of("building")), 1.5)
            axis = next(f for f in self.world.of("road") if f.id == key)
            self.assertTrue(4 < axis.shape.distance(spot) < 8)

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

    def test_civic_gardens_and_dimensional_collision(self):
        plan = self.manual["plaza"]
        decor = Decor(self.world, self.ground, self.manual)
        blocks = list(obstacles(self.world, decor, self.manual))
        # La geometría de ambos jardines procede de la capa verde, sin rectángulos añadidos.
        gardens = [f for f in self.world.of("green") if f.id in plan["gardens"]]
        self.assertEqual(len(gardens), 2)
        for f in gardens:
            self.assertTrue(any(g.equals(f.shape) for g in blocks))
        basin = next(f for f in self.world.of("prop") if f.id == plan["fountain"])
        square = next(g for g in blocks if g.covers(basin.shape))
        self.assertAlmostEqual(square.area, 5.3**2, places=4)
        self.assertAlmostEqual(square.centroid.distance(basin.shape), 0, places=4)
        self.assertFalse(any(g.covers(Point(-5, -111.9)) for g in blocks))
        # No se debe cerrar el acceso bajo la marquesina con la primera jardinera.
        model = self.manual["models"]["w839255755"]
        frame = Frame(None, model["anchor"], model["right"])
        self.assertFalse(any(g.covers(Point(*frame.p(6.6, -1.45, 0)[:2])) for g in blocks))
        for pot in landmarks.planters(frame):
            self.assertTrue(any(g.covers(Point(pot.x, pot.y)) for g in blocks))
        for key in ["palm", "fountain", "gardens"]:
            with self.subTest(key=key), self.assertRaises(Invalid):
                wrong = plan | {key: ["w1"] if key == "gardens" else "n1"}
                Decor(self.world, self.ground, self.manual | {"plaza": wrong})

    def test_gardens_visible_in_ground_and_detail(self):
        terrain = SimpleNamespace(at=lambda x, y: 0.0, sample=lambda x, y: np.zeros_like(x))
        decor = Decor(self.world, terrain, self.manual)
        area = box(-15, -125, 10, -80)
        base = Ground(self.world, terrain, self.manual).cell(area)
        detail = Mesh()
        decor.cell(detail, area)
        expected = sum(g.area for g in decor.gardens.values())
        inner = sum(g.buffer(-0.19, join_style="mitre").area for g in decor.gardens.values())
        for mesh, rise, area in [(base, 0, expected), (detail, 0.38, inner)]:
            triangles = mesh.batches["grass"].triangles
            self.assertGreater(len(triangles), 0)
            self.assertTrue(all(abs(p[2] - rise) < 1e-5 for tri in triangles for p in tri))
            projected = sum(Polygon(tri).area for tri in triangles)
            self.assertAlmostEqual(projected, area, delta=0.12)

    def test_madrid_alignment_continues_across_tile_boundary(self):
        plan = self.manual["promenade"]
        roads = self.world.of("road")
        axis = Promenade(roads, plan)
        self.assertAlmostEqual(axis.length, 125.591, places=3)
        xy = np.array([axis.point(s, r).coords[0] for s, r in [(0, 0), (47.1, 2.4), (100, -1.7)]])
        np.testing.assert_allclose(axis.coordinates(xy), [[0, 0], [2.4, 47.1], [-1.7, 100]], atol=1e-6)
        ground = Ground(self.world, SimpleNamespace(sample=lambda x, y: np.zeros_like(x)), self.manual)
        seams = []
        for area in (box(60, -20, 90, 0), box(60, 0, 90, 20)):
            batch = ground.cell(area).batches["adoquin"]
            points = np.array(batch.triangles)
            uv = np.array(batch.uv)
            middle = np.array(batch.colors)[:, 0] == linear("9ea2a1")[0]
            seam = middle[:, None] & (np.abs(points[:, :, 1]) < 1e-5)
            self.assertTrue(seam.any())
            pos = points[seam][:, :2]
            coords = axis.coordinates(pos)
            self.assertLess(float(np.max(abs(coords[:, 0]))), 0.14)
            np.testing.assert_allclose(uv[seam], (coords + [0.135, 0]) / 2.16, atol=1e-5)
            seams.append(np.unique(np.round(pos, 3), axis=0))
        np.testing.assert_array_equal(*seams)
        with self.assertRaisesRegex(Invalid, "cruce"):
            Promenade(roads, plan | {"end": "w28072948"})

    def test_free_centre_line_and_leganes_corner(self):
        axis = Promenade(self.world.of("road"), self.manual["promenade"])
        decor = Decor(self.world, self.ground, self.manual)
        blocks = list(obstacles(self.world, decor, self.manual))
        # Banda de paso modelada de 3 m centrada en los ejes. Sin certificación de campo.
        for segment in (axis.line, substring(axis.access, 0, 38)):
            self.assertGreater(min(g.distance(segment) for g in blocks), 1.5)
        self.assertEqual(sum(kind == "terrace" for *_, kind in decor.props), 5)
        wrong = self.manual["promenade"] | {"prunus": [[32, -3.3]]}
        with self.assertRaisesRegex(Invalid, "retranqueo"):
            Decor(self.world, self.ground, self.manual | {"promenade": wrong})
        corner = self.manual["frontages"]["w405329924"]
        with self.assertRaisesRegex(Invalid, "frente peatonal"):
            Buildings(self.world, self.ground, {}, {"w405329924": corner | {"next": [10, 20]}})
        mesh = Mesh()
        landmarks.mirador(mesh, corner, 9.65, 3.55, 3)
        z = mesh.freeze()["solid"]["p"][:, 1]
        self.assertGreater(z.min(), 3.2)
        self.assertGreater(z.max(), 13)

    def test_storefront_base_follows_the_street_instead_of_the_rear_lot(self):
        axis = Promenade(self.world.of("road"), self.manual["promenade"])
        street = LineString([(53.675, -29.722), (45.684, -44.431)])
        terrain = SimpleNamespace(at=lambda x, y: min(2.4, street.distance(Point(x, y))))
        block = next(f for f in self.world.of("building") if f.id == "w405341893")
        self.assertGreater(terrain.at(*block.shape.representative_point().coords[0]), 2)
        mesh = Mesh()
        Buildings(self.world, terrain, {}, axis=axis).block(mesh, Mesh(), block, block.shape)
        faces = [
            t
            for t in mesh.batches["shops"].triangles
            if all(street.distance(Point(*p[:2])) < 0.01 for p in t)
        ]
        self.assertGreaterEqual(len(faces), 4)
        for tri in faces:
            self.assertAlmostEqual(min(p[2] for p in tri), -0.09, places=4)
            self.assertAlmostEqual(max(p[2] for p in tri), 3.56, places=4)

    def test_promenade_cache_and_silhouettes(self):
        terrain = SimpleNamespace(at=lambda x, y: 0.0, grid=np.zeros((3, 3)))
        plan = self.manual["promenade"]
        before = dependency_index(self.world, terrain, self.manual)
        after = dependency_index(self.world, terrain, self.manual | {"promenade": plan | {"stone_m": 41.2}})
        self.assertNotEqual(before(box(0, -100, 100, 0)), after(box(0, -100, 100, 0)))
        self.assertEqual(before(box(-500, 400, -400, 500)), after(box(-500, 400, -400, 500)))
        for key, height in [("r13844099", 10), ("w839255755", 30)]:
            detail, shell = Mesh(), Mesh()
            landmarks.create(detail, terrain, self.manual["models"][key], mass=shell)
            self.assertTrue(detail.freeze())
            self.assertGreater(max(row["p"][:, 1].max() for row in shell.freeze().values()), height)

    def test_culture_and_central_viewpoints(self):
        front = Point(*self.r.xy(-3.732527, 40.309914))
        square = Point(*self.r.xy(-3.733305, 40.309999))
        self.assertLess(front.distance(Point(-45, 413)), 0.1)
        self.assertLess(square.distance(Point(-111, 423)), 0.1)
        road = next(f for f in self.world.of("road") if f.id == "w28095295")
        plaza = next(f for f in self.world.of("square") if f.id == "w386161209")
        self.assertAlmostEqual(road.shape.distance(front), 6.16, delta=0.08)
        self.assertTrue(plaza.shape.contains(square))
        self.assertEqual(len(self.route["stops"]), 5)
        for id, key, view in (("lorca", "w413620446", front), ("central", "w118461531", square)):
            spot = next(s for s in self.route["stops"] + self.route["places"] if s["id"] == id)
            model = self.manual["models"][key]
            self.assertLess(view.distance(Point(*spot["xy"])), 0.1)
            self.assertEqual(spot["xy"], model["view"][:2])
            self.assertEqual(spot["look"], model["view"][3:])
            sight = LineString([spot["xy"], spot["look"][:2]])
            self.assertFalse(
                any(
                    f.shape.intersects(substring(sight, 0, sight.length - 0.1))
                    for f in self.world.of("building")
                )
            )

    def test_iron_gate_and_sign_are_on_different_walls(self):
        # Contornos independientes del alzado, procedentes de la instantánea OSM.
        brick = LineString([(-55.93, 433.554), (-31.499, 433.519)])
        cream = LineString([(-31.226, 422.305), (-1.727, 422.616)])
        model = self.manual["models"]["w413620446"]
        entry = self.route["stops"][-1]
        mesh = Mesh()
        landmarks.create(mesh, self.ground, model)
        batches = mesh.freeze()
        for mat, edge, offset in [("entrance", brick, 0.2), ("theatre", cream, 2.8)]:
            p = batches[mat]["p"][:, [0, 2]] * [1, -1]
            self.assertLess(max(edge.distance(Point(*a)) for a in p), offset)
            self.assertTrue(np.all(batches[mat]["n"][:, 2] > 0.95))
        face = batches["solid"]
        mask = (face["color"] == linear("292435")).all(axis=1)
        doors = face["p"][mask][:, [0, 2]] * [1, -1]
        gates = np.array([a for a in doors if brick.distance(Point(*a)) < 0.2])
        self.assertGreaterEqual(len(gates), 6 * 4)
        self.assertGreater(min(cream.distance(Point(*a)) for a in gates), 10)
        principal = gates[np.abs(gates[:, 0] - entry["look"][0]) < 1.38]
        self.assertGreater(np.ptp(principal[:, 0]), 2.2)
        self.assertLess(math.dist(principal.mean(axis=0), entry["look"][:2]), 0.16)
        # Peldaños visibles y transitables comparten su cota y su desarrollo.
        floor = SimpleNamespace(at=lambda x, y: 7.0 if y < 424 else 8.0)
        record = ramon_y_cajal.stair_record(floor, model)
        stairs = Mesh()
        ramon_y_cajal.stairs(Frame(stairs, model["anchor"], model["right"], 8.0), record)
        heights = stairs.freeze()["paving"]["p"][:, 1]
        self.assertEqual(record["count"], 7)
        for i in range(7):
            self.assertTrue(np.isclose(heights, record["top"] - record["rise"] * i).any())
        for wrong in (
            {"right": [29.499, 0.311]},
            {"anchor": [-31.226, 422.305]},
            {"wing": [[-86, 445], *model["wing"][1:]]},
        ):
            with self.assertRaises(Invalid):
                Buildings(self.world, self.ground, {"w413620446": model | wrong})

    def test_free_approach_to_theatre_and_station(self):
        blocked = list(obstacles(self.world, Decor(self.world, self.ground, self.manual), self.manual))
        sight = LineString([(-45, 413), (-41.7, 432.4)])
        self.assertGreater(min(g.distance(sight) for g in blocked), 0.41)
        for x, y in [(-41.7, 433.3), (-49.3, 425), (-37.93, 425), (-7, 421.4)]:
            self.assertTrue(any(g.distance(Point(x, y)) < 0.1 for g in blocked))
        model = self.manual["models"]["w118461531"]
        station = next(f for f in self.world.of("building") if f.id == "w118461531")
        self.assertEqual(station.tags["name"], "Getafe Centro")
        self.assertEqual(model["name"], "Getafe Central")
        self.assertEqual(station.attrs["height_m"], model["height"])
        f = Frame(None, model["anchor"], model["right"])
        for x in (44.6, 55.4):
            self.assertTrue(any(g.covers(Point(*f.p(x, -1.7, 0)[:2])) for g in blocked))
        self.assertGreater(min(g.distance(Point(*f.p(50, -1.7, 0)[:2])) for g in blocked), 0.41)
        mesh = Mesh()
        landmarks.create(mesh, self.ground, model)
        batch = mesh.freeze()["central"]
        self.assertTrue(np.all(batch["n"][:, 0] > 0.9))
        xy = batch["p"][:, [0, 2]] * [1, -1]
        self.assertLess(math.dist(xy.mean(axis=0), self.route["places"][0]["look"][:2]), 0.35)
        for wrong in ({"end": [-146.1, 444]}, {"height": 13}, {"right": [0, 58.49]}):
            with self.assertRaises(Invalid):
                Buildings(self.world, self.ground, {"w118461531": model | wrong})

    def test_culture_walk_uses_square_and_paving_stones(self):
        plan = self.manual["culture_walk"]
        strips = list(ramon_y_cajal.paving(self.world, plan))
        plaza = next(f for f in self.world.of("square") if f.id == plan["square"])
        rings = [g for n, g in strips if n.endswith("_ring")]
        self.assertEqual(len(rings), 5)
        self.assertTrue(all(plaza.shape.buffer(0.001).covers(g) for g in rings))
        self.assertAlmostEqual(sum(g.area for g in rings), math.pi * 13.7**2, delta=0.55)
        self.assertTrue(next(g for n, g in strips if n == "granite").covers(Point(-33.883, 417.565)))
        for key in ["road", "square"]:
            with self.assertRaises(Invalid):
                list(ramon_y_cajal.paving(self.world, plan | {key: "w1"}))
        terrain = SimpleNamespace(at=lambda x, y: 0.0, grid=np.zeros((3, 3)))
        orig = dependency_index(self.world, terrain, self.manual)
        new = dependency_index(self.world, terrain, self.manual | {"culture_walk": plan | {"trees": []}})
        self.assertEqual(orig(box(0, -100, 100, 0)), new(box(0, -100, 100, 0)))
        self.assertNotEqual(orig(box(-100, 400, 0, 500)), new(box(-100, 400, 0, 500)))

    def test_preserve_local_osm(self):
        with TemporaryDirectory() as d:
            dst = Path(d) / "sources" / self.r.id / "osm.json"
            dst.parent.mkdir(parents=True)
            dst.write_bytes(b"edited")
            with self.assertRaises(Invalid):
                prepare(Path(d), self.r)
            self.assertEqual(dst.read_bytes(), b"edited")
