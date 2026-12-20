"""Subdivisión disjunta del suelo en celdas, con pavimentos drapeados sobre MDT05."""

import math
from collections import defaultdict

import numpy as np
import shapely as sh
from shapely import Point

from . import ramon_y_cajal
from .geo import FOOT, VEHICLES, pieces
from .mesh import WHITE, Mesh, triangulate
from .streetscape import Promenade

# El orden resuelve las intersecciones. Nunca se apilan superficies coplanares.
SURFACES = [
    ("water", "solid", "5c9ca3", 1),
    ("garden", "grass", "d7ebbb", 3),
    ("walkway", "paving", "daa498", 2),
    ("civic", "paving", "fffdf9", 4),
    ("rose_ring", "adoquin", "ecc4a7", 2.4),
    ("slate_ring", "adoquin", "9a9ca4", 2.4),
    ("square", "plaza", WHITE, 4),
    ("granite", "adoquin", "ccc9c5", 2.6),
    ("brick_edge", "adoquin", "dc9f8c", 2.6),
    ("kerb", "adoquin", "dedad5", 2.6),
    ("cultural_walk", "paving", "e5dacf", 2.7),
    ("channel", "adoquin", "9ea2a1", 2.16),
    ("crossband", "adoquin", "bdbeb8", 2.56),
    ("pavers", "adoquin", "eeedeb", 3.2),
    ("terracotta", "adoquin", "ffc2b3", 3.2),
    ("service", "adoquin", "b6b7b2", 2.56),
    ("sides", "adoquin", "fbf2df", 2.56),
    ("avenue", "madrid", WHITE, 4),
    ("asphalt", "asphalt", WHITE, 5),
    ("pedestrian", "plaza", "eddece", 4),
    ("cycleway", "asphalt", "ebafa1", 4),
    ("parking", "asphalt", "f9f5e6", 5),
    ("path", "paving", WHITE, 4),
    ("grass", "grass", WHITE, 6),
    ("sidewalk", "paving", "fffbf6", 3),
    ("base", "paving", "efe8da", 4),
]


def material(f):
    if f.kind == "road":
        h = f.tags["highway"]
        if f.tags.get("name") == "Calle Madrid" and h == "pedestrian":
            return "avenue"
        if h in FOOT:
            return "pedestrian" if h == "pedestrian" else "path"
        return "cycleway" if h == "cycleway" else "asphalt"
    if f.kind == "green":
        return "grass"
    if f.kind == "square" and f.tags.get("name") == "Calle Madrid":
        return "avenue"
    return f.kind


class Ground:
    def __init__(self, world, terrain, manual=None):
        self.terrain = terrain
        self.roads = world.of("road")
        self.network = sh.STRtree([r.shape for r in self.roads])
        shapes = []
        self.names = []

        def add(kind, g):
            self.names.append(kind)
            shapes.append(g)

        plaza = (manual or {}).get("plaza", {})
        for f in world.of("square", "green", "water", "parking"):
            if f.kind == "green" and f.id in plaza.get("gardens", []):
                add("garden", f.shape)
            elif f.kind == "square" and f.id == plaza.get("id"):
                # Los paseos de adoquín se recortan por la plaza sin cubrir la zona del pórtico.
                for path in self.roads:
                    if path.id in plaza["walks"]:
                        add("walkway", f.shape.intersection(path.shape.buffer(2.6)))
                add("civic", f.shape)
            else:
                add(material(f), f.shape)
        if plan := (manual or {}).get("culture_walk"):
            for name, g in ramon_y_cajal.paving(world, plan):
                add(name, g)
        self.axis = None
        if plan := (manual or {}).get("promenade"):
            self.axis = Promenade(self.roads, plan)
            for name, g in self.axis.strips():
                add(name, g)
        for f in self.roads:
            width = f.attrs["width_m"] / 2
            g = f.shape.buffer(width, quad_segs=3, join_style="round")
            add(material(f), g)
            if f.tags["highway"] in VEHICLES and f.tags.get("sidewalk") != "no":
                add("sidewalk", g.buffer(1.6, quad_segs=2))
        self.tree = sh.STRtree(shapes)
        self.places = sh.STRtree([f.shape for f in world.of("square")])
        self.props = world.of("prop")
        self.prop_tree = sh.STRtree([p.shape for p in self.props])

    def lines(self, p, attr="motor", dist=12):
        ids = self.network.query(p.buffer(dist))
        usable = [self.roads[i] for i in ids if self.roads[i].attrs[attr]]
        if not usable:
            return None
        return min(usable, key=lambda f: (f.shape.distance(p), f.id))

    def cell(self, rect):
        result = Mesh()
        buckets = defaultdict(list)
        for i in sorted(self.tree.query(rect, predicate="intersects")):
            buckets[self.names[i]].append(self.tree.geometries[i])
        available = rect
        a, b, c, d = rect.bounds
        x, y = np.meshgrid(np.arange(a, c, 5.0), np.arange(b, d, 5.0))
        grid = sh.box(x.ravel(), y.ravel(), x.ravel() + 5, y.ravel() + 5)
        for name, mat, color, scale in SURFACES:
            if available.is_empty:
                break
            if name == "base":
                surface = available
            elif name not in buckets:
                continue
            else:
                g = sh.union_all(buckets[name], grid_size=0.005)
                surface = sh.intersection(g, available)
                available = sh.difference(available, g)
            if surface.is_empty or surface.area <= 0.00001:
                continue
            sh.prepare(surface)
            cells = grid[sh.intersects(surface, grid)]
            clipped = sh.intersection(cells, sh.union_all(list(pieces(surface))))
            parts = sh.get_parts(clipped)
            parts = parts[sh.area(parts) > 1e-6]
            if not len(parts):
                continue
            tris = triangulate(parts)
            if not len(tris):
                continue
            z = self.terrain.sample(tris[:, :, 0], tris[:, :, 1])
            pts = np.concatenate((tris, z[:, :, None]), axis=2)
            if mat == "adoquin" and name in {
                "pavers",
                "channel",
                "crossband",
                "terracotta",
                "service",
                "sides",
            }:
                uv = self.axis.coordinates(tris)
                if name in {"sides", "service"}:
                    uv = uv[:, :, [1, 0]]
                elif name == "channel":
                    # Centrar una sola hilera a ambos lados del eje en cada celda.
                    uv[:, :, 0] += 0.135
                uv = uv / scale
            else:
                uv = tris / scale
            batch = result.batches[mat]
            for p, t in zip(pts, uv, strict=True):
                batch.add(p, t, color)
        return result

    def marks(self, m, rect):
        for i in self.prop_tree.query(rect, predicate="covers"):
            prop = self.props[i]
            p = prop.shape
            if prop.tags.get("highway") != "crossing" or prop.tags.get("crossing:markings") == "no":
                continue
            road = self.lines(p, dist=6)
            if not road or road.shape.distance(p) > 3:
                continue
            s = road.shape.project(p)
            a, b = road.shape.interpolate(max(0, s - 0.5)), road.shape.interpolate(s + 0.5)
            angle = math.atan2(b.y - a.y, b.x - a.x)
            ux, uy = math.cos(angle), math.sin(angle)
            width = road.attrs["width_m"]
            count = max(2, int(width / 0.8))
            for k in range(count):
                off = (k - (count - 1) / 2) * 0.8
                coords = []
                for along, across in [(-1.3, -0.21), (1.3, -0.21), (1.3, 0.21), (-1.3, 0.21)]:
                    x = p.x + along * ux - (off + across) * uy
                    y = p.y + along * uy + (off + across) * ux
                    coords.append((x, y, self.terrain.at(x, y) + 0.036))
                m.quad(*coords, "f5efdf")

    def street(self, xy):
        p = Point(xy)
        ids = self.network.query(p.buffer(20))
        streets = [self.roads[i] for i in ids if self.roads[i].tags.get("name")]
        near = min(streets, key=lambda f: (f.shape.distance(p), f.id), default=None)
        return near.tags["name"] if near else None
