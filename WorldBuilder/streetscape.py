"""Detalles de diseño de los espacios peatonales. Cotas y huellas compartidas con colisión."""

import math
import random
from itertools import pairwise

import numpy as np
import shapely as sh
from shapely.ops import substring

from .core import Invalid
from .mesh import WHITE, Frame, triangulate

FOUNTAIN_SIDE = 5.3
FOUNTAIN_ANGLE = -13
RUST = "88523b"


class Promenade:
    """Ejes derivados del nudo real, con desplazamientos longitudinal y lateral en metros."""

    def __init__(self, roads, plan):
        index = {r.id: r for r in roads}
        if not all(plan[key] in index for key in ("id", "start", "end", "across")):
            raise Invalid("Revisar el cruce del paseo")
        road = index[plan["id"]]
        self.line = sh.LineString(road.shape.coords[:2])
        self.start, end = self.line.coords
        self.length = self.line.length
        side = index[plan["end"]].shape
        if not (
            road.tags.get("highway") == "pedestrian"
            and road.tags.get("name") == "Calle Madrid"
            and 0 < plan["cadence_m"] < plan["stone_m"] < self.length
            and index[plan["start"]].shape.distance(sh.Point(self.start)) < 0.01
            and side.boundary.distance(sh.Point(end)) < 0.01
            and index[plan["across"]].shape.boundary.distance(sh.Point(end)) < 0.01
        ):
            raise Invalid("Los tramos ya no coinciden con la plaza y el cruce del paseo")
        self.access = side if math.dist(side.coords[0], end) < 0.01 else sh.reverse(side)
        u, v = (np.array(end) - self.start) / self.length
        self.right = (float(v), float(-u))
        self.matrix = np.array([self.right, [u, v]]).T
        self.angle = math.degrees(math.atan2(v, u))
        self.plan = plan

    def point(self, s, offset=0, *, access=False):
        line = self.access if access else self.line
        if not 0 <= s <= line.length:
            raise Invalid("Elemento fuera del tramo peatonal")
        p = line.interpolate(s)
        a, b = line.interpolate(max(0, s - 0.1)), line.interpolate(min(line.length, s + 0.1))
        d = a.distance(b)
        return sh.Point(p.x + (b.y - a.y) * offset / d, p.y - (b.x - a.x) * offset / d)

    def coordinates(self, triangles):
        # Una única base ortonormal para todas las celdas, incluso al cruzar el norte local.
        return (np.asarray(triangles) - self.start) @ self.matrix

    def strips(self):
        def panel(start, end):
            return sh.LineString([self.point(start), self.point(end)]).buffer(6.7, cap_style="flat")

        step = self.plan["cadence_m"]
        stone = self.plan["stone_m"]
        yield "channel", self.line.buffer(0.135, cap_style="flat")
        for s in np.arange(stone, self.length, step):
            yield "crossband", panel(s - 0.36, min(s + 0.36, self.length))
        yield "pavers", panel(0, stone)
        yield "terracotta", panel(stone, self.length)
        # Tras la esquina el centro se oscurece y los laterales llevan piedra clara.
        access = substring(self.access, 0, min(77, self.access.length))
        yield "service", access.buffer(2.42, cap_style="flat")
        yield "sides", access.buffer(6.28, cap_style="flat")


def footprint(p, angle, width, depth):
    frame = Frame(None, (p.x, p.y)).sub(0, 0, turn=angle)
    return sh.Polygon(
        [
            frame.p(x * width, y * depth, 0)[:2]
            for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
        ]
    )


def canopy(f, seed, r, h, z, *, cool=False, trim=False, purple=False):
    """Copa con anillos irregulares y variación gradual de luz entre base y brotes."""
    rng = random.Random(seed)
    colors = (
        ("244532", "305933", "426d36", "548338", "739844", "97ac5b")
        if cool
        else ("304629", "425a2e", "517034", "688d43", "8aab53", "a4b864")
    )
    if purple:
        colors = ("371a24", "462333", "502339", "6a2b3b", "803a47", "9b535e")
    density = 0.06 if trim else 0.15
    slices = 12 if trim else 9
    rings = []
    for i, t in enumerate((-0.92, -0.65, -0.23, 0.24, 0.67, 0.93)):
        ring = []
        for j in range(slices):
            a = (j + i % 2 * 0.5) * math.tau / slices
            span = r * math.sqrt(1 - t * t) * (1 + rng.uniform(-density, density))
            ring.append(
                f.p(
                    span * math.cos(a), span * math.sin(a), z + h * (t + rng.uniform(-density, density) / 2)
                )
            )
        rings.append(ring)
    for k in range(slices):
        j = (k + 1) % slices
        f.mesh.tri(rings[0][j], rings[0][k], f.p(0, 0, z - h), colors[0])
        f.mesh.tri(rings[-1][k], rings[-1][j], f.p(0, 0, z + h), colors[-1])
        for i, (low, high) in enumerate(pairwise(rings)):
            f.mesh.tri(low[k], low[j], high[k], colors[i + rng.randrange(2)])
            f.mesh.tri(high[k], low[j], high[j], colors[i + rng.randrange(2)])


def bed(mesh, footprint, terrain):
    """La chapa y la tapa siguen el mismo perímetro y el desnivel del MDT."""
    outline = sh.orient_polygons(footprint).segmentize(1.0)
    inside = footprint.buffer(-0.19, join_style="mitre").segmentize(1.0)

    def edge(poly, low, high, color, inner=False):
        for a, b in pairwise(poly.exterior.coords):
            if inner:
                a, b = b, a
            u, v = terrain.at(*a), terrain.at(*b)
            mesh.quad((*a, u + low), (*b, v + low), (*b, v + high), (*a, u + high), color)

    edge(outline, -0.19, 0.37, RUST)
    edge(outline, 0.37, 0.46, "b7a08a")
    inside = sh.orient_polygons(inside)
    edge(inside, 0.32, 0.46, "907155", True)
    for surface, rise, color, mat in (
        (outline.difference(inside), 0.46, "d4bf9e", "stone"),
        (inside, 0.38, "cde494", "grass"),
    ):
        for coords in triangulate(surface):
            mesh.tri(*[(x, y, terrain.at(x, y) + rise) for x, y in coords], color, mat, coords / 3)


def basin(f):
    """Fuente sobre el punto OSM. Proporciones aproximadas del vaso y monolito."""
    f = f.sub(0, 0, turn=FOUNTAIN_ANGLE)
    width = FOUNTAIN_SIDE
    f.box(0, 0, -0.74, width - 0.98, width - 0.98, 1.05, "686458")
    f.box(0, 0, 0.31, width - 0.45, width - 0.45, 0.12, "8e8978")
    f.box(0, 0, 0.43, width, width, 0.18, "dcdcd4", "stone")
    f.box(0, 0, 0.61, width - 0.38, width - 0.38, 0.05, "578989")
    f.box(0, 0, 0.66, 2.45, 2.45, 2.00, "c3a97a", "masonry", 1.24)
    f.box(0, 0, 2.66, 2.47, 2.47, 0.045, "a89a7b")
    for i in range(4):
        face = f.sub(0, 0, turn=90 * i)
        face.box(-0.13, -width / 2 + 0.13, 0.61, width - 0.26, 0.26, 0.22, "e5e3d9", "stone", 4)
        for k in range(1, 6):
            face.front(-width / 2 + k * width / 6, -width / 2 - 0.003, 0.431, 0.012, 0.398, "948e83")
        for j in range(7):
            x = (j - 3) * 0.353
            face.box(
                x,
                -1.23,
                0.69,
                0.335,
                0.042,
                1.95,
                ["a08d62", "b09f74", "baa371"][(i + j) % 3],
                "masonry",
                2,
            )
            face.front(x - 0.12, -1.253, 0.71, 0.026, 1.9, "a89976")


def cluster_light(f):
    """Mástil de acero y proyectores con reflectores independientes."""
    f.box(0, 0, -0.13, 0.22, 0.22, 7.61, RUST)
    f.box(0, 0, 7.48, 0.23, 0.23, 0.06, "513c30")
    for i in range(6):
        arm = f.sub(0, 0, 4.27 + 0.58 * i, i * 132)
        arm.box(0.39, 0, 0, 0.61, 0.075, 0.081, RUST)
        arm.cylinder(0.68, 0, -0.09, 0.064, 0.29, RUST, 0.19, n=8)
        arm.cylinder(0.68, 0, 0.2, 0.178, 0.061, "fff1cb", 0.125, n=8)
        # Disco ligeramente inclinado con cara inferior de reflexión.
        center = arm.p(0.59, 0, 0.49)
        edge = []
        for j in range(14):
            a = j * math.tau / 14
            edge.append(arm.p(0.59 + 0.47 * math.cos(a), 0.415 * math.sin(a), 0.46 + 0.18 * math.cos(a)))
        for j, b in enumerate(edge):
            a = edge[j - 1]
            arm.mesh.tri(center, a, b, "cfcac1")
            arm.mesh.tri(center, b, a, WHITE)
        arm.box(0.22, 0, 0.33, 0.29, 0.038, 0.044, RUST)


def topiary(f, seed):
    f.box(0, 0, -0.17, 1.03, 1.02, 1.23, RUST)
    f.box(0, 0, 1.06, 1.05, 1.04, 0.052, "a36549")
    f.box(0, 0, 1.112, 0.96, 0.95, 0.025, "503b2c")
    f.cylinder(0, 0, 1.13, 0.07, 0.86, "66523d", n=6)
    for k, (width, h, z) in enumerate(
        ((0.65, 0.44, 1.45), (0.56, 0.68, 2.04), (0.48, 0.69, 2.59), (0.34, 0.66, 3.11))
    ):
        canopy(f, seed + k, width, h, z, cool=True)


def street_tree(f, seed, purple=False):
    """Alcorque y tronco hasta la cruz bajo una copa podada o un ciruelo ornamental."""
    rng = random.Random(seed)
    height = 2.45 + rng.uniform(-0.2, 0.27)
    f.cylinder(0, 0, -0.072, 0.52, 0.099, "514e43", n=12)
    f.cylinder(0, 0, 0.027, 0.475, 0.009, "514233", n=12)
    f.cylinder(0, 0, 0.034, 0.156, height, "70523b", 0.109, n=10)
    for k in range(4):
        arm = f.sub(0, 0, height - 0.7, k * 91 + seed)
        for i in range(7):
            a, b = i * math.tau / 7, (i + 1) * math.tau / 7

            def limb(theta, t, arm=arm):
                return arm.p(
                    0.61 * t + (0.091 - 0.05 * t) * math.cos(theta), (0.091 - 0.05 * t) * math.sin(theta), t
                )

            f.mesh.quad(limb(a, 0), limb(b, 0), limb(b, 1), limb(a, 1), "73523e")
    if purple:
        for i in range(4):
            center = f.sub(0, 0, turn=i * 120)
            canopy(
                center.sub(0.69 if i < 3 else 0, 0),
                seed + i,
                1.08,
                1.32,
                height + (1.45 if i == 3 else 0.74),
                purple=True,
            )
    else:
        canopy(f, seed, rng.uniform(1.38, 1.55), 1.44, height + 1.00, cool=True, trim=True)


def lantern(f, double):
    """Fuste de fundición, collarines y luminaria de vidrio opal."""
    iron = "383639"
    for z, r, h, r2 in [
        (-0.09, 0.33, 0.21, 0.32),
        (0.12, 0.32, 0.08, 0.27),
        (0.2, 0.25, 0.33, 0.16),
        (0.53, 0.165, 0.49, 0.148),
        (1.02, 0.185, 0.09, 0.12),
        (1.11, 0.087, 3.54, 0.064),
    ]:
        f.cylinder(0, 0, z, r, h, iron, r2, n=10)
    for z, r in [(0.235, 0.27), (0.53, 0.19), (0.91, 0.17), (1.12, 0.12), (3.67, 0.095), (4.5, 0.095)]:
        f.cylinder(0, 0, z, r, 0.048, "534d45", n=10)
    if double:
        f.cylinder(0, 0, 4.65, 0.09, 0.24, iron, 0.0, n=8)
        f.box(0, 0, 4.4, 1.42, 0.077, 0.085, iron)
        for side in (-1, 1):
            f.box(0.68 * side, 0, 4.105, 0.053, 0.053, 0.34, iron)
            for i in range(8):
                t = (i + 0.5) * math.pi / 8
                for y, a in [(-0.023, t + math.pi / 2), (0.023, t + math.pi / 2)]:
                    offset = side * (0.37 + 0.304 * math.cos(t))
                    f.bar(offset, y, 4.447 + 0.31 * math.sin(t), 0.139, 0.055, a if side > 0 else -a, iron)
        heads = [(-0.68, 4.16), (0.68, 4.16)]
    else:
        heads = [(0, 5.04)]
    for x, z in heads:
        f.cylinder(x, 0, z - 0.024, 0.257, 0.155, iron, 0.064, n=10)
        f.cylinder(x, 0, z - 0.22, 0.201, 0.195, "f7ebce", 0.241, n=10)
        f.cylinder(x, 0, z - 0.36, 0.067, 0.14, "f2d89e", 0.201, n=10)
        f.cylinder(x, 0, z - 0.42, 0.034, 0.062, iron, 0.099, n=8)


def terrace(f, seed):
    """Un único módulo de terraza, dimensionado para dejar paso central."""
    metal = "454546"
    fabric = ("e5d7b6", "eee5d9", "ebe2ca")[seed % 3]
    f.cylinder(0, 0, -0.09, 0.27, 0.16, metal, n=10)
    f.cylinder(0, 0, 0.07, 0.042, 2.77, "655746", n=8)
    f.box(0, 0, 0.723, 0.86, 0.73, 0.068, "ad7b4e")
    # Tablero y dos sillas a lo largo de la acera.
    for sign in (-1, 1):
        chair = f.sub(0.774 * sign, 0, 0, 90 * sign)
        for u in (-0.177, 0.177):
            for v in (-0.177, 0.177):
                chair.box(u, v, -0.045, 0.034, 0.035, 0.51 if v > 0 else 0.91, metal)
        chair.box(0, 0, 0.436, 0.437, 0.42, 0.047, "96603c")
        chair.box(0, -0.19, 0.652, 0.43, 0.041, 0.16, "9e6142")
    for i in range(8):

        def rim(j, h, r=1.48):
            a = (j + 0.5) * math.tau / 8
            return f.p(r * math.cos(a), r * math.sin(a), h)

        a, b = rim(i, 2.31), rim(i + 1, 2.31)
        f.mesh.tri(a, b, f.p(0, 0, 2.74), fabric)
        f.mesh.tri(b, a, f.p(0, 0, 2.73), "c6ba9d")
        f.mesh.quad(rim(i, 2.18), rim(i + 1, 2.18), b, a, fabric)
        f.mesh.quad(a, b, rim(i + 1, 2.18), rim(i, 2.18), "c6ba9d")
