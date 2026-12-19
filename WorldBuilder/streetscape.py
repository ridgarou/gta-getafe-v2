"""Detalles de diseño de los espacios peatonales. Cotas y huellas compartidas con colisión."""

import math
import random
from itertools import pairwise

import shapely as sh

from .mesh import WHITE, Frame, triangulate

FOUNTAIN_SIDE = 5.3
FOUNTAIN_ANGLE = -13
RUST = "88523b"


def footprint(p, angle, width, depth):
    frame = Frame(None, (p.x, p.y)).sub(0, 0, turn=angle)
    return sh.Polygon(
        [
            frame.p(x * width, y * depth, 0)[:2]
            for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
        ]
    )


def canopy(f, seed, r, h, z, *, cool=False, trim=False):
    """Copa con anillos irregulares y variación gradual de luz entre base y brotes."""
    rng = random.Random(seed)
    colors = (
        ("244532", "305933", "426d36", "548338", "739844", "97ac5b")
        if cool
        else ("304629", "425a2e", "517034", "688d43", "8aab53", "a4b864")
    )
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
