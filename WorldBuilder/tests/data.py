"""Pequeña manzana de ensayo sintética, ajena a la cartografía publicada."""

import numpy as np

from WorldBuilder.core import Region
from WorldBuilder.geo import extract
from WorldBuilder.height import Terrain


def fixture():
    r = Region(
        "test",
        "Ensayo",
        25830,
        [437800, 4462000, 625],
        [437750, 4461950, 437850, 4462050],
        50,
        9,
        "2026-01-01T00:00:00Z",
        "Elevacion25830_5",
        "test",
    )
    xy = [
        (-20, -20),
        (-20, 20),
        (20, 20),
        (20, -20),
        (-10, 10),
        (10, 10),
        (10, -10),
        (-10, -10),
        (-60, -30),
        (0, -30),
        (60, -30),
        (0, -60),
        (0, -25),
        (24, 24),
        (36, 24),
        (36, 32),
        (24, 32),
    ]
    d = []
    for i, (x, y) in enumerate(xy, 1):
        lon, lat = r.lonlat(x, y)
        d.append({"type": "node", "id": i, "lat": lat, "lon": lon})

    def way(i, ns, **t):
        d.append({"type": "way", "id": i, "nodes": ns, "tags": t})

    way(100, [1, 2, 3])
    way(101, [1, 4, 3])
    way(102, [5, 6, 7, 8, 5])
    way(103, [9, 10, 11], highway="residential", oneway="yes", lanes="1")
    way(104, [12, 10, 13], highway="footway")
    way(105, [14, 15, 16, 17, 14], building="yes", height="9.5 m")
    d.append(
        {
            "type": "relation",
            "id": 111,
            "members": [
                {"type": "way", "ref": i, "role": rol}
                for i, rol in [(100, "outer"), (101, "outer"), (102, "inner")]
            ],
            "tags": {"type": "multipolygon", "building": "yes", "building:levels": "4"},
        }
    )
    t = Terrain(r, 623 + np.arange(25 * 25).reshape((25, 25)) * 0.01, -60, 60, 5)
    return r, d, t


def sample():
    r, d, t = fixture()
    return extract(r, d), t
