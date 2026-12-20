"""Mobiliario original. Puntos cartografiados y decoración inferida se mantienen identificados."""

import math
import random

import shapely as sh
from shapely import Point

from . import ramon_y_cajal, streetscape
from .core import Invalid, digest
from .mesh import Frame

METAL = "373f40"
WOOD = "a25d35"


def tree(f, seed, radius=1.81):
    rng = random.Random(seed)
    trunk = 2.6 + rng.random() * 1.34
    f.cylinder(0, 0, -0.17, 0.145, trunk + 0.27, "73563a", 0.09, n=6)
    colors = rng.choice(
        [["59713f", "72894a", "94aa5d"], ["446a42", "548148", "7a9856"], ["4e6538", "677f3c", "87a345"]]
    )
    for i in range(4):
        angle = i * math.tau / 3 + 0.31
        r = radius * (0.68 + rng.random() * 0.22)
        x, y = (0, 0) if i == 3 else (radius * 0.5 * math.cos(angle), radius * 0.5 * math.sin(angle))
        z = trunk + r * (0.9 if i == 3 else 0.05)
        n = 6
        rings = []
        for height, size in ((-0.64, 0.52), (-0.04, 1), (0.72, 0.76), (1.2, 0.23)):
            ring = []
            for j in range(n):
                theta = math.tau * j / n + i * 0.91
                length = r * size * (0.84 + 0.27 * rng.random())
                ring.append(
                    f.p(
                        x + math.cos(theta) * length,
                        y + math.sin(theta) * length,
                        z + r * (height + 0.16 * rng.random()),
                    )
                )
            rings.append(ring)
        for k in range(n):
            j = (k + 1) % n
            for q in range(3):
                f.mesh.quad(rings[q][k], rings[q][j], rings[q + 1][j], rings[q + 1][k], colors[q])
            f.mesh.tri(rings[0][j], rings[0][k], f.p(x, y, z - r * 0.79), colors[0])
            f.mesh.tri(rings[-1][k], rings[-1][j], f.p(x, y, z + r * 1.35), colors[-1])


def palm(f):
    f.cylinder(0, 0, -0.12, 0.24, 4.76, "816044", 0.35, n=9)
    for i in range(20):
        f.cylinder(0, 0, i * 0.23, 0.26 + i * 0.006, 0.09, "755237", 0.23 + i * 0.006, n=8)
    for i in range(18):
        branch = f.sub(0, 0, 4.52, i * 137.5)
        prev = None
        for j in range(7):
            t = j / 6
            h = (2.7 + i % 4 * 0.69) * t - 3.68 * t * t
            x = t * (3.25 - i % 4 * 0.38)
            span = 0.52 * math.sin(math.pi * t + 0.02)
            points = [branch.p(x, -span, h - 0.17), branch.p(x, 0, h), branch.p(x, span, h - 0.17)]
            if prev:
                for k in (0, 1):
                    face = [prev[k], points[k], points[k + 1], prev[k + 1]]
                    branch.mesh.quad(*face, ["608345", "719650", "83944d"][i % 3])
                    branch.mesh.quad(*reversed(face), "496332")
            prev = points


def bench(f):
    for x in (-0.68, 0.68):
        f.box(x, 0, -0.14, 0.085, 0.5, 0.56, METAL)
        f.box(x, 0.237, 0.29, 0.072, 0.077, 0.59, METAL)
    for i in range(4):
        f.box(0, i * 0.133 - 0.218, 0.425, 1.86, 0.12, 0.068, WOOD)
    for i in range(2):
        f.box(0, 0.177, 0.63 + i * 0.14, 1.86, 0.069, 0.118, "a56845")


def lamp(f, red=False):
    col = "95382a" if red else METAL
    f.cylinder(0, 0, -0.11, 0.195, 0.4, col, 0.16, n=8)
    f.cylinder(0, 0, 0.29, 0.156, 0.79, col, 0.113, n=8)
    f.cylinder(0, 0, 1.08, 0.089, 2.94, col, 0.049, n=8)
    f.cylinder(0, 0, 3.98, 0.084, 0.23, col, 0.16, n=8)
    f.cylinder(0, 0, 4.21, 0.135, 0.29, "ffe6af", 0.229, n=8)
    f.cylinder(0, 0, 4.5, 0.229, 0.24, "fff3cc", 0.071, n=8)
    f.cylinder(0, 0, 4.74, 0.116, 0.16, col, 0.0, n=8)


def fountain(f):
    f.cylinder(0, 0, -0.18, 2.45, 0.49, "807c73", n=18)
    f.cylinder(0, 0, 0.31, 2.5, 0.23, "c0b9a6", n=18)
    f.cylinder(0, 0, 0.54, 2.22, 0.028, "4b8587", n=18)
    f.box(0, 0, 0.56, 1.83, 1.76, 1.83, "3a4640")
    for x, y in [(-0.39, 0.38), (0.39, 0.38), (0, -0.45)]:
        f.cylinder(x, y, 2.39, 0.044, 0.66, "b4dce0", 0.018, n=5)
        f.cylinder(x, y, 2.95, 0.099, 0.23, "c6dfe1", 0.034, n=6)


def street_prop(f, t, seed):
    h, a = t.get("highway"), t.get("amenity")
    if t.get("natural") == "tree":
        tree(f, seed)
    elif h == "street_lamp":
        lamp(f)
    elif a == "bench":
        bench(f)
    elif h == "traffic_signals":
        f.cylinder(0, 0, -0.11, 0.053, 2.84, "426049", n=6)
        f.box(0, 0, 2.35, 0.39, 0.39, 1.03, "283338")
        for i, col in enumerate(("465645", "716848", "fa593d")):
            f.disc(0, -0.205, 2.56 + i * 0.296, 0.12, col, n=10)
    elif h == "bus_stop":
        f.cylinder(0, 0, -0.1, 0.055, 2.71, "8d3833", n=6)
        f.box(0, 0, 2.22, 0.66, 0.08, 0.54, "c93e39")
        f.box(0, 0, 0.92, 0.44, 0.079, 0.88, "e6d9c0")
    elif a == "fountain":
        fountain(f)
    elif a == "drinking_water":
        f.cylinder(0, 0, 0, 0.135, 0.94, METAL, n=7)
        f.cylinder(0, 0, 0.89, 0.158, 0.17, "899793", 0.268, n=8)
    elif a in ("waste_basket", "recycling"):
        f.cylinder(0, 0, -0.09, 0.24, 0.99, "436254", n=8)
        f.cylinder(0, 0, 0.91, 0.26, 0.09, METAL, n=8)
    elif t.get("barrier") == "bollard":
        f.cylinder(0, 0, -0.08, 0.09, 0.83, METAL, n=8)
        f.cylinder(0, 0, 0.64, 0.094, 0.046, "dacf9d", n=8)


class Decor:
    def __init__(self, world, terrain, manual):
        self.terrain = terrain
        self.props = []
        self.hulls = sh.STRtree([b.shape for b in world.of("building")])
        plaza = manual.get("plaza", {})
        self.gardens = {}
        for f in world.of("prop"):
            if f.tags.get("highway") == "crossing":
                continue
            style = "osm"
            if f.id == plaza.get("fountain") and f.tags.get("amenity") == "fountain":
                style = "basin"
            elif f.id == plaza.get("palm") and f.tags.get("natural") == "tree":
                style = "palm"
            self.props.append((f.shape, f.tags, int(digest(f.id.encode())[:7], 16), style))
        roads = world.of("road")
        axis = None
        if plan := manual.get("promenade"):
            axis = streetscape.Promenade(roads, plan)
            self.place_promenade(axis)
        for f in roads:
            if f.tags.get("name") not in manual.get("avenues", []) or f.tags["highway"] != "pedestrian":
                continue
            for s in range(7, int(f.shape.length), 14):
                if axis and f.id == plan["id"] and s < axis.length + 9:
                    continue
                a = f.shape.interpolate(s)
                b = f.shape.interpolate(s + 1)
                angle = math.atan2(b.y - a.y, b.x - a.x)
                for side in (-1, 1):
                    q = Point(a.x + 2.55 * side * math.sin(angle), a.y - 2.55 * side * math.cos(angle))
                    if not world.region.extent.covers(q) or len(
                        self.hulls.query(q, predicate="dwithin", distance=1.1)
                    ):
                        continue
                    tags = (
                        {"highway": "street_lamp"}
                        if (s // 14 + side // 2) % 2 == 0
                        else {"natural": "tree"}
                    )
                    self.props.append((q, tags, s * 10 + side, "design"))
        if plaza:
            self.place_square(world, plaza)
        if plan := manual.get("culture_walk"):
            self.props.extend(ramon_y_cajal.furnishings(world, plan, self.hulls))
        self.tree = sh.STRtree([p[0] for p in self.props])

    def place_promenade(self, axis):
        slots = {
            "trees": ("trim", 2.0),
            "lamps": ("lantern", 1.14),
            "benches": ("benches", 1.06),
            "terraces": ("terrace", 1.55),
            "prunus": ("prunus", 1.82),
        }
        for key, (kind, gap) in slots.items():
            for i, (s, r) in enumerate(axis.plan[key]):
                p = axis.point(s, r, access=key == "prunus")
                if len(self.hulls.query(p, predicate="dwithin", distance=gap)):
                    raise Invalid(f"Revisar el retranqueo de {key} en el metro {s}")
                tags = {"turn": axis.angle + (180 if r > 0 else 0)}
                if key == "benches":
                    tags["amenity"] = "bench"
                self.props.append((p, tags, i, kind))

    def place_square(self, world, plan):
        square = next((f.shape for f in world.of("square") if f.id == plan["id"]), None)
        fixtures = {kind: p for p, _, _, kind in self.props if kind in {"basin", "palm"}}
        if square is None or len(fixtures) != 2 or not all(square.contains(p) for p in fixtures.values()):
            raise Invalid("Revisar el recinto, fuente y arbolado de la plaza")
        self.gardens = {f.id: f.shape for f in world.of("green") if f.id in plan["gardens"]}
        if len(self.gardens) != len(plan["gardens"]):
            raise Invalid("Han cambiado los jardines de la plaza")
        for key, g in self.gardens.items():
            if not square.covers(g) or g.geom_type != "Polygon" or g.buffer(-0.2).is_empty:
                raise Invalid("Revisar el borde del jardín " + key)
            self.props.append((g.representative_point(), {"garden": key}, 0, "garden"))
        for key in ["lamps", "trees", "benches", "shrubs"]:
            for index, (x, y, *angle) in enumerate(plan[key]):
                p = Point(x, y)
                inside = any(g.covers(p) for g in self.gardens.values())
                if not square.contains(p) or inside != (key == "shrubs"):
                    raise Invalid("Revisar mobiliario de la plaza " + key)
                tags = {"amenity": "bench", "turn": angle[0]} if key == "benches" else {}
                self.props.append((p, tags, index, key))

    def cell(self, m, rect):
        for i in sorted(self.tree.query(rect, predicate="covers")):
            p, t, seed, source = self.props[i]
            if p.x == rect.bounds[2] or p.y == rect.bounds[3]:
                continue
            f = Frame(m, (p.x, p.y), z=self.terrain.at(p.x, p.y))
            if source == "culture_seats":
                bench(f.sub(0, 0, turn=t["turn"]))
            elif source == "culture_signals":
                street_prop(f.sub(0, 0, turn=t["turn"]), {"highway": "traffic_signals"}, seed)
            elif source.startswith("culture_") and source != "culture_trees":
                ramon_y_cajal.outdoor(f.sub(0, 0, turn=t.get("turn", 0)), source, seed)
            elif source in ("trim", "prunus", "culture_trees"):
                streetscape.street_tree(f, seed, source == "prunus")
            elif source == "lantern":
                streetscape.lantern(f.sub(0, 0, turn=t["turn"]), seed % 3 != 1)
            elif source == "terrace":
                streetscape.terrace(f.sub(0, 0, turn=t["turn"]), seed)
            elif source == "garden":
                streetscape.bed(m, self.gardens[t["garden"]], self.terrain)
            elif source == "basin":
                streetscape.basin(f)
            elif source == "palm":
                palm(f)
                f.cylinder(0, 0, -0.15, 1.43, 0.42, "948878", n=18)
                f.cylinder(0, 0, 0.27, 1.47, 0.12, "d1c4aa", n=18)
                f.cylinder(0, 0, 0.39, 1.08, 0.02, "776545", n=18)
            elif source == "lamps":
                streetscape.cluster_light(f)
            elif source == "trees":
                tree(f, seed, 2.52)
            elif source == "shrubs":
                streetscape.canopy(f, seed, 0.91, 0.85, 1.04, cool=True, trim=True)
            elif source == "benches":
                bench(f.sub(0, 0, turn=t["turn"]))
            elif source == "design" and t.get("highway"):
                lamp(f, True)
            elif source == "design":
                tree(f, seed, 1.31)
            else:
                street_prop(f, t, seed)
