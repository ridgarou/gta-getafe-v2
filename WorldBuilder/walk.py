"""Campo de paso local para prototipos. No es un itinerario para peatones reales."""

import numpy as np
import shapely as sh
from shapely import Polygon

from . import ramon_y_cajal
from .geo import FOOT, pieces
from .landmarks import HOSPITAL_WIDTH, THRESHOLD_DEPTH, planters
from .mesh import Frame
from .streetscape import FOUNTAIN_ANGLE, FOUNTAIN_SIDE, footprint

STEP = 0.5


def obstacles(world, decor, manual):
    for f in world.of("building", "part", "water"):
        yield f.shape
    for p, t, _, kind in decor.props:
        if kind == "garden":
            yield decor.gardens[t["garden"]]
        elif kind == "palm":
            yield p.buffer(1.47)
        elif kind == "lantern":
            yield p.buffer(0.33)
        elif kind == "terrace":
            yield footprint(p, t["turn"], 2.06, 0.82)
        elif kind == "basin":
            yield footprint(p, FOUNTAIN_ANGLE, FOUNTAIN_SIDE, FOUNTAIN_SIDE)
        elif t.get("amenity") == "fountain":
            yield p.buffer(2.5)
        elif t.get("amenity") == "bench":
            yield footprint(p, t.get("turn", 0), 2.0, 0.66)
        else:
            yield p.buffer(0.17)
    for model in manual.get("models", {}).values():
        if model["recipe"] in ("station", "theatre"):
            yield from ramon_y_cajal.obstacles(model)
            continue
        frame = Frame(None, model["anchor"], model["right"])
        ext = {
            "townhall": (0, -0.8, 40.95, 2.1),
            "cathedral": (0, -1.43, 24.8, 1),
            "hospital": (0, -THRESHOLD_DEPTH, HOSPITAL_WIDTH, 0.1),
        }
        x, y, u, v = ext[model["recipe"]]
        yield Polygon([frame.p(a, b, 0)[:2] for a, b in [(x, y), (u, y), (u, v), (x, v)]])
        if model["recipe"] == "townhall":
            for center in planters(frame):
                yield Polygon(
                    [
                        center.p(a, b, 0)[:2]
                        for a, b in ((-0.53, -0.53), (0.53, -0.53), (0.53, 0.53), (-0.53, 0.53))
                    ]
                )
            yield Polygon(
                [
                    frame.p(a, b, 0)[:2]
                    for a, b in ((40.65, -8.2), (52.95, -8.2), (52.95, -6.8), (40.65, -6.8))
                ]
            )


def raster(world, decor, manual):
    a, b, c, d = world.region.extent.bounds
    width = int((c - a) / STEP)
    height = int((d - b) / STEP)
    xs = a + (np.arange(width) + 0.5) * STEP
    ys = d - (np.arange(height) + 0.5) * STEP
    grid = np.full((height, width), 5, dtype="u1")

    def paint(g, value):
        for poly in pieces(g):
            x0, y0, x1, y1 = poly.bounds
            i, j = np.searchsorted(xs, [x0, x1 + 1e-6])
            k, m = np.searchsorted(-ys, [-y1, -y0 + 1e-6])
            if i >= j or k >= m:
                continue
            mask = sh.intersects_xy(poly, xs[None, i:j], ys[k:m, None])
            grid[k:m, i:j][mask] = value

    for f in world.of("green"):
        paint(f.shape, 3)
    for f in world.of("road"):
        if f.attrs["foot"]:
            paint(f.shape.buffer(f.attrs["width_m"] / 2 + 1.25, quad_segs=3), 2)
    for f in world.of("road"):
        if f.attrs["foot"] and f.tags["highway"] in FOOT:
            paint(f.shape.buffer(f.attrs["width_m"] / 2 + 0.4, quad_segs=3), 1)
    for f in world.of("square"):
        paint(f.shape, 1)
    for geom in obstacles(world, decor, manual):
        paint(geom.buffer(0.41, quad_segs=3), 0)
    grid[[0, -1], :] = 0
    grid[:, [0, -1]] = 0
    return grid
