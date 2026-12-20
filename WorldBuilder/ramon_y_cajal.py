"""Exteriores de Ramón y Cajal. Huellas OSM y alzados de diseño estimados en metros."""

import math
from itertools import pairwise

import shapely as sh
from shapely import LineString, Point, Polygon

from .core import Invalid
from .mesh import WHITE, Frame
from .streetscape import canopy

IRON = "262e34"
BRASS = "b99761"
STONE = "d1c2a8"
REVEAL = "d3ba97"
ENTRY = "292435"
GLAZING = ("44617a", "567582", "405667", "374958")
STEP_COUNT = 7
TREAD = 0.44
RISE = 0.16
STAIR_START = -9.93
LEFT, RIGHT = 0.1, 24.30
RAILS = (0.53, 6.62, 18.0, 23.88)
PILLARS = (44.6, 55.4)


def between(mesh, a, b, z):
    return Frame(mesh, a, (b[0] - a[0], b[1] - a[1]), z)


def front(model):
    a = model["anchor"]
    u, v = model["right"]
    return a, (a[0] + u, a[1] + v)


def validate(model, feature):
    """El frente ha de seguir el contorno en el sentido de la calle hacia el edificio."""
    a, b = front(model)
    if model["recipe"] == "theatre":
        outline = [*model["wing"], a, b, *model["auditorium"]]
        expected = 24.431
        if len(model["wing"]) != 3 or len(model["auditorium"]) != 2 or b[1] - outline[-2][1] < 10:
            raise Invalid("Revisar el retranqueo de la entrada del teatro")
    else:
        outline = [a, b, model["end"]]
        expected = 58.49
        if feature.tags.get("building") != "train_station" or feature.attrs["height_m"] != model["height"]:
            raise Invalid("Revisar el tipo y la altura de la estación")
    surface = feature.shape
    if abs(math.dist(a, b) - expected) > 0.01 or not surface.boundary.buffer(0.01).covers(
        LineString(outline)
    ):
        raise Invalid("Revisar los paños de " + model["id"])
    for start, end in pairwise(outline):
        frame = between(None, start, end, 0)
        x = math.dist(start, end) / 2
        if not surface.contains(Point(*frame.p(x, 0.2, 0)[:2])) or surface.covers(
            Point(*frame.p(x, -0.2, 0)[:2])
        ):
            raise Invalid("Normal exterior incorrecta en " + model["id"])


def envelope(mesh, terrain, poly, model):
    """Conservar la huella y dar cornisas distintas a las tres alas del centro cultural."""
    zmin = min(terrain.at(*xy) for xy in poly.exterior.coords) - 0.6
    base = terrain.at(*model["anchor"])
    high = base + model["height"]
    if model["recipe"] == "theatre":
        a, b = front(model)
        x0, y0, x1, y1 = poly.bounds
        # El plano lateral no es paralelo al meridiano. Pasar por las dos
        # esquinas reales evita tapar el hastial con el revestimiento del ala oeste.
        corner = model["wing"][-1]
        west = sh.box(x0, y0, corner[0], y1)
        middle = poly.intersection(sh.box(corner[0], y0, b[0], y1))
        east = poly.intersection(sh.box(b[0], y0, x1, y1))
        spans = (
            (poly.intersection(west), base + 8.38, "fae0bd", "stone"),
            (middle, base + 12.59, "d2bbaa", "ladrillo"),
            (east, high - 1, "f3e0c3", "stone"),
        )
        for i, (part, ztop, color, mat) in enumerate(spans):
            part = sh.orient_polygons(part)
            if part.geom_type != "Polygon" or part.is_empty:
                raise Invalid("Revisar el encuentro entre las alas del teatro")
            for p, q in pairwise(part.exterior.coords):
                mesh.quad(
                    (*p, zmin),
                    (*q, zmin),
                    (*q, ztop),
                    (*p, ztop),
                    color,
                    mat,
                    (math.dist(p, q) / 4.3, (ztop - zmin) / 4.3),
                )
            if i == 1:
                # Dos faldones de teja apoyan en el mismo triángulo que las albardillas.
                north = part.bounds[3]
                ridge = (*corner, ztop + 2.6)
                rear = max(y for x, y in part.exterior.coords if abs(x - corner[0]) < 0.01)
                back = (corner[0], rear, ztop)
                right = (b[0], north, ztop)
                peak = (b[0], corner[1], ridge[2])
                mesh.tri((*a, ztop), ridge, back, color, mat, ((0, 1), (2, 0), (4, 1)))
                mesh.tri((*b, ztop), right, peak, color, mat, ((0, 1), (4, 1), (2, 0)))
                mesh.quad((*a, ztop), (*b, ztop), peak, ridge, "fbe1c8", "roof", (6, 2.5))
                mesh.quad(ridge, peak, right, back, "fbe1c8", "roof", (6, 2.5))
                for end in (a, back):
                    # El punto de cumbrera se calcula a partir de la esquina de la huella.
                    trim = between(mesh, corner, end, ztop)
                    tube(trim, 0, 0, 2.6, math.dist(corner, end[:2]), 0, 0, 0.15, "984c30")
                collar = Frame(mesh, corner, (0, -1), ztop)
                collar.front(0.35, -0.07, 0.39, 2.37, 0.74, "b5754f")
                collar.front(0.35, -0.08, 0.48, 2.01, 0.55, "354857")
                collar.box(0.35, -0.093, 0.32, 2.37, 0.25, 0.13, STONE)
                for x in (-0.35, 0.1, 0.55, 1):
                    collar.front(x, -0.095, 0.48, 0.053, 0.56, IRON)
            else:
                mesh.plate(part, ztop, "dbb5a0" if i == 0 else "cac6c2", "roof" if i == 0 else "stone", 4.2)
        return
    # El paño recto de vidrio se prolonga en los tramos del arco de la estación.
    for p, q in pairwise(poly.exterior.coords):
        f = between(mesh, p, q, base)
        span = math.dist(p, q)
        along = min(p[1], q[1]) < model["anchor"][1] + 36 and span < 15
        f.front(span / 2, 0, zmin - base, span, model["height"] + base - zmin, "ba813d")
        if along:
            glass(f, 0, span)
        f.front(span / 2, -0.05, 9.21, span, 0.65, "30363b")
        f.box(span / 2, -0.05, 9.77, span + 0.02, 0.32, 0.23, "bfc6c9")
    mesh.plate(poly, high, "cad0d1", "stone", 5.5)


def stair_record(terrain, model):
    f = Frame(None, model["anchor"], model["right"])
    return {
        "anchor": model["anchor"],
        "axis": [f.dx, f.dy],
        "x": [LEFT, RIGHT],
        "y": [STAIR_START, 0],
        "top": round(terrain.at(f.x, f.y) + 0.13, 3),
        "count": STEP_COUNT,
        "rise": RISE,
        "tread": TREAD,
    }


def surfaces(terrain, models):
    return [stair_record(terrain, m) for m in models.values() if m["recipe"] == "theatre"]


def obstacles(model):
    f = Frame(None, model["anchor"], model["right"])

    def rect(g, x0, y0, x1, y1):
        return Polygon([g.p(x, y, 0)[:2] for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])

    if model["recipe"] == "station":
        yield rect(f, 0, -0.25, math.hypot(*model["right"]), 0.2)
        for x in PILLARS:
            yield Point(*f.p(x, -1.7, 0)[:2]).buffer(0.35)
        return
    # Los peldaños y el rellano son transitables. La barandilla protege el canto del desnivel.
    yield rect(f, 0, -0.33, RIGHT, 0.15)
    for x in RAILS:
        yield rect(f, x - 0.08, STAIR_START - 0.12, x + 0.08, STAIR_START + STEP_COUNT * TREAD + 0.45)
    for x in [LEFT, RIGHT]:
        yield rect(f, x - 0.07, STAIR_START + 3, x + 0.07, 0.11)
    auditorium = between(None, *model["auditorium"], 0)
    yield rect(auditorium, 0, -1.02, 29.52, 0.23)
    yield rect(auditorium, 13.55, -3.15, 29.52, 0.12)
    west = between(None, model["wing"][0], model["wing"][1], 0)
    yield rect(west, 0, -4.42, 12.41, 0.15)


def tube(f, x0, y0, z0, x1, y1, z1, r, color=IRON):
    """Barra con sección cuadrada entre dos apoyos, también para los pasamanos."""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    run = math.hypot(dx, dy)
    g = f.sub(x0, y0, z0, math.degrees(math.atan2(dy, dx)))
    ang = math.atan2(dz, run)

    def ring(x, z):
        return [
            g.p(x - v * math.sin(ang), u, z + v * math.cos(ang))
            for u, v in [(-r, -r), (r, -r), (r, r), (-r, r)]
        ]

    near, far = ring(0, 0), ring(run, dz)
    for i in range(4):
        j = (i + 1) % 4
        g.mesh.quad(near[i], near[j], far[j], far[i], color)
    g.mesh.quad(*reversed(near), color)
    g.mesh.quad(*far, color)


def stairs(f, record):
    top = record["top"] - f.z
    width, mid = RIGHT - LEFT, (RIGHT + LEFT) / 2
    for i in range(STEP_COUNT):
        lo = STAIR_START + i * TREAD
        hi = lo + TREAD if i < STEP_COUNT - 1 else 0.1
        z = top - (STEP_COUNT - i - 1) * RISE
        f.box(mid, (lo + hi) / 2, -1.47, width, hi - lo, z + 1.47, "d3c4b8", "paving", 4)
        f.box(mid, lo + 0.034, z - 0.089, width, 0.078, 0.047, "9a644f")
        f.box(mid, lo + 0.017, z - 0.04, width, 0.066, 0.044, "e6d9cd")
    d = TREAD * (STEP_COUNT - 1)
    for x in RAILS:
        for i in (0, 3, 6):
            f.cylinder(
                x, STAIR_START + 0.12 + i * TREAD, top - (6 - i) * RISE - 0.06, 0.035, 1.05, IRON, n=8
            )
        for dz in [0.42, 0.97]:
            z = top + dz
            tube(f, x, STAIR_START - 0.12, z - 7 * RISE, x, STAIR_START + d + 0.12, z, 0.029)
            tube(f, x, STAIR_START + d + 0.12, z, x, STAIR_START + d + 0.85, z, 0.029)
        f.cylinder(x, STAIR_START + d + 0.85, top - 0.02, 0.036, 1.0, IRON, n=8)
    for x in [LEFT + 0.045, RIGHT - 0.045]:
        for i in range(6):
            f.cylinder(x, -6.8 + 1.28 * i, top, 0.027, 0.98, IRON, n=8)
        for h in [0.18, 0.94]:
            tube(f, x, -6.8, top + h, x, -0.4, top + h, 0.028)


def head(f, x, y, z, w, h, door=False):
    """Dintel curvo, dovelas de ladrillo, jambas, hoja y montantes de carpintería."""
    shade = ENTRY if door else GLAZING[int(x * 13) % 4]
    f.front(x, y, z, w, h, "241f20")
    f.front(x, y - 0.017, z + 0.065, w - 0.17, h - 0.10, shade)
    for side in (-1, 1):
        f.box(x + side * (w / 2 + 0.079), y - 0.012, z, 0.158, 0.15, h, REVEAL)
        f.box(x + side * (w / 2 + 0.085), y - 0.04, z + h - 0.14, 0.255, 0.22, 0.175, "968575")
        f.box(x + side * (w / 2 + 0.085), y - 0.054, z + h - 0.06, 0.31, 0.23, 0.085, STONE)

    # Arco rebajado y banda radial. Los cristales quedan retranqueados entre los machones.
    def pt(t, b, d):
        return f.p(x + (w / 2 + b) * t, y + d, z + h + 0.235 * (1 - t * t) + b)

    for j in range(17):
        a, b = 2 * j / 17 - 1, 2 * (j + 1) / 17 - 1
        f.mesh.tri(f.p(x, y, z + h - 0.085), pt(b, 0, 0), pt(a, 0, 0), "273139")
        f.mesh.quad(
            pt(a, 0, -0.058),
            pt(b, 0, -0.058),
            pt(b, 0.19, -0.058),
            pt(a, 0.19, -0.058),
            ("984932", "bd684c", "a85a40", "a45137")[j % 4],
        )
        f.mesh.quad(
            pt(a, 0.19, -0.072), pt(b, 0.19, -0.072), pt(b, 0.25, -0.072), pt(a, 0.25, -0.072), "76483b"
        )
    f.box(x, y - 0.065, z + h - 0.09, w, 0.084, 0.074, IRON)
    if not door:
        f.box(x, y - 0.08, z - 0.117, w + 0.47, 0.38, 0.13, STONE)
        for t in (0.32, 0.66):
            f.front(x, y - 0.042, z + h * t, w, 0.055, IRON)
        f.front(x, y - 0.05, z + 0.01, 0.064, h - 0.03, IRON)
        return
    f.box(x, y - 0.058, z + 0.01, 0.078, 0.094, h - 0.075, IRON)
    for s in (-1, 1):
        center = x + s * w / 4
        f.front(center, y - 0.052, z + 0.13, w / 2 - 0.13, h - 0.26, "37454a")
        for j in range(3):
            run = w / 2 - 0.14
            rise = (h - 0.24) / 3
            angle = math.atan2(rise, run)
            for sign in (-1, 1):
                f.bar(
                    center,
                    y - 0.078,
                    z + 0.11 + rise * (j + 0.5),
                    math.hypot(run, rise),
                    0.065,
                    sign * angle,
                    IRON,
                )
            f.disc(center, y - 0.089, z + 0.11 + rise * (j + 0.5), 0.063, "696464", 10)
        f.box(x + s * 0.126, y - 0.134, z + 0.93, 0.033, 0.065, 0.39, BRASS)
    f.box(x, y - 0.094, z + 0.035, w, 0.04, 0.105, IRON)


def culture(f, terrain, model, detail):
    rec = stair_record(terrain, model)
    stairs(f, rec)
    width = math.hypot(*model["right"])
    floor = rec["top"] - f.z
    g = f.sub(0, 0, floor)
    g.box(width / 2, 0.04, -0.12, width, 0.23, 0.87, "b4a296", "stone", 2.5)
    for x in [0.26, width - 0.26]:
        g.cylinder(x, -0.17, 0.03, 0.087, 12.5, "8b422c", n=9)
        for h in [0.3, 1.8, 5.2, 8.35, 11.9]:
            g.cylinder(x, -0.17, h, 0.107, 0.058, "5d3430", n=9)
    # Seis ejes. La cuarta cancela, más ancha, identifica la entrada de la visita.
    for i in range(6):
        x = width / 2 + (i - 2.5) * 4.03
        head(g, x, -0.127, 0, 2.52 if i == 3 else 1.53, 3.04, True)
        for h in [4.67, 8.75]:
            head(g, x, -0.113, h, 1.51, 2.22)
            g.front(x, -0.018, h - 0.38, 2.19, 2.69, "d2b798", "stone", (0.68, 0.81))
        if i in (1, 2, 3):
            q = x + 2.015 + (0.22 if i == 3 else -0.22 if i == 2 else 0)
            g.box(q, -0.086, 1.15, 1.04, 0.177, 1.58, IRON)
            g.front(q, -0.182, 1.21, 0.93, 1.46, "e9dfcc")
            g.front(
                q,
                -0.191,
                1.28,
                0.81,
                1.316,
                WHITE,
                "playbill",
                (0.245, 0.773),
                ((i - 1) / 4 + 0.0025, 0.005),
            )
            g.box(q, -0.169, 2.74, 0.63, 0.26, 0.064, IRON)
            g.box(q, -0.19, 2.719, 0.53, 0.21, 0.022, "f6d69d")
        if i == 0:
            # Lona de temporada con arte original, sin programas ni carteles de terceros.
            q = x + 2.015
            g.box(q, -0.15, 2.76, 1.84, 0.18, 0.08, IRON)
            g.box(q, -0.15, 6.97, 1.84, 0.18, 0.08, IRON)
            g.front(q, -0.177, 2.84, 1.7, 4.13, WHITE, "playbill", (0.245, 0.984), (0.7525, 0.008))
            g.box(q, -0.103, 1.89, 1.31, 0.21, 0.44, "4c4143")
            g.box(q, -0.227, 2.01, 0.78, 0.04, 0.065, BRASS)
    g.box(width / 2, -0.04, 12.26, width + 0.32, 0.54, 0.216, "834029")
    g.box(width / 2, -0.22, 12.1, width, 0.19, 0.13, "ad694a")
    main = width / 2 + 2.015
    g.box(main, -0.1, 3.66, 2.23, 0.17, 0.47, "4b3932")
    g.front(main, -0.19, 3.692, 2.1, 0.407, WHITE, "entrance")
    # Retorno del auditorio hasta el desembarco. Ventanas verticales del cuerpo claro.
    end = front(model)[1]
    wall = between(f.mesh, end, model["auditorium"][0], rec["top"])
    span = math.dist(model["auditorium"][0], end)
    wall.box(span / 2, -0.035, -1.6, span, 0.15, 2.71, "baa99c", "stone", 3.2)
    for h in (1.13, 1.24, 13.77, 13.99):
        wall.box(span / 2, -0.12, h, span, 0.29, 0.115, "cfb99d")
    for x in (2.64, 6.28, 9.28):
        wall.box(x, -0.019, 1.34, 2.74, 0.11, 12.22, "c4ae93")
        wall.front(x, -0.087, 1.43, 2.54, 12, "eedab9")
        wall.front(x, -0.094, 1.51, 2.31, 11.86, "e0c8ab")
        if x == 6.28:
            continue
        for z in (2.6, 6.55, 10.37):
            wall.front(x, -0.116, z, 1.19, 2.01, "414f5d")
            for dz in (0.63, 1.31):
                wall.front(x, -0.14, z + dz, 1.2, 0.059, IRON)
            wall.front(x, -0.14, z, 0.05, 2.01, IRON)
            wall.box(x, -0.17, z - 0.09, 1.43, 0.28, 0.14, STONE)
    # Retorno hasta el ala oeste y hastial de ladrillo.
    side = between(detail, model["wing"][-1], model["anchor"], rec["top"])
    for x in [2.41, 6.91]:
        for h in [4.67, 8.75]:
            head(side, x, -0.1, h, 1.51, 2.22)
    head(side, 7.23, -0.136, 0.5, 1.5, 2.36)
    center = between(f.mesh, *model["wing"][1:], rec["top"])
    for x in (2.1, 5.59, 9.12, 12.75, 16.15):
        head(center, x, -0.1, 5.08, 1.38, 1.59)
        head(center, x, -0.116, 1.09 if x != 16.15 else 0, 1.42, 1.71 if x != 16.15 else 2.8, x == 16.15)
    center.box(9.2, -0.12, 8.0, 18.75, 0.35, 0.21, "96563f")
    west = between(f.mesh, *model["wing"][:2], rec["top"])
    west.box(1.74, 0.04, -0.42, 3.42, 2.01, 13.2, "d2bca8", "stone", 5.2)
    for h in (1, 5.07, 9.47):
        head(west, 1.7, -1.02, h, 0.81, 1.48)
    west.box(1.75, 0.03, 12.33, 3.85, 2.38, 0.43, "beaa94")
    west.box(1.75, 0.01, 12.9, 3.67, 2.26, 0.17, "ad9c8c")
    for x in (5, 8.11, 11):
        head(west, x, -0.15, 5.13, 1.21, 1.43)

    # Galería cubierta con arcos sucesivos, sin interiores.
    def shell(x, a, offset=0):
        r = 1.99 + offset
        return west.p(x, -2.14 + r * math.cos(a), max(1.46, 6.99 - 0.61 * x) + r * math.sin(a))

    for k in range(9):
        x0 = 2.84 + k
        x1 = x0 + 1
        for j in range(12):
            a = math.pi * j / 12
            b = math.pi * (j + 1) / 12
            west.mesh.quad(shell(x0, a), shell(x0, b), shell(x1, b), shell(x1, a), GLAZING[(j // 3) % 4])
            west.mesh.quad(
                shell(x0, a, 0.03),
                shell(x0, b, 0.03),
                shell(x0 + 0.068, b, 0.03),
                shell(x0 + 0.068, a, 0.03),
                IRON,
            )
            if k == 8:
                west.mesh.tri(shell(x1, a), shell(x1, b), west.p(x1, -2.14, 1.46), "395166")
        for a in (0, math.pi):
            west.mesh.quad(
                shell(x0, a),
                shell(x1, a),
                west.p(x1, -2.14 + 1.99 * math.cos(a), -0.14),
                west.p(x0, -2.14 + 1.99 * math.cos(a), -0.14),
                "435964",
            )
    west.box(11.82, -2.14, -0.12, 0.098, 4.0, 1.6, "566368")


def paving(world, plan):
    """Bandas de diseño en las dos huellas. Conservar el tráfico y sentido declarados en OSM."""
    index = {f.id: f for f in world.features}
    road = index.get(plan["road"])
    square = index.get(plan["square"])
    if (
        road is None
        or road.kind != "road"
        or road.tags.get("surface") != "paving_stones"
        or square is None
        or square.kind != "square"
        or square.tags.get("name") != "Plaza de la Unesco"
    ):
        raise Invalid("Revisar el pavimento de Ramón y Cajal y la plaza de la Unesco")
    lane = road.attrs["width_m"] / 2
    for key, width in [
        ("granite", lane - 0.26),
        ("brick_edge", lane + 0.12),
        ("kerb", lane + 0.34),
        ("cultural_walk", lane + 2.61),
    ]:
        yield key, road.shape.buffer(width, quad_segs=3)
    # Anillos concéntricos diseñados en el centroide, recortados por el perímetro real.
    ring = square.shape.centroid
    for j in range(5):
        a = 0 if j == 0 else j * 2.74
        b = (j + 1) * 2.74
        zone = ring.buffer(b, quad_segs=24)
        if a:
            zone = zone.difference(ring.buffer(a, quad_segs=24))
        yield "rose_ring" if j % 2 == 0 else "slate_ring", zone.intersection(square.shape)


def furnishings(world, plan, hulls):
    for group in ("trees", "forks", "lamps", "seats", "cypress", "signals"):
        for i, coords in enumerate(plan[group]):
            x, y = coords[:2]
            p = Point(x, y)
            if not world.region.extent.covers(p) or len(hulls.query(p, predicate="dwithin", distance=0.55)):
                raise Invalid("Emplazamiento de mobiliario cultural fuera de la calle")
            tag = {"turn": coords[2] if len(coords) > 2 else 0}
            if group == "seats":
                tag["amenity"] = "bench"
            yield p, tag, 91 + i, "culture_" + group
    # Dejar abierto el paso de peatones y la conexión peatonal por el extremo norte.
    crossings = [
        f.shape
        for f in world.of("prop")
        if f.id in plan["crossings"] and f.tags.get("highway") == "crossing"
    ]
    if len(crossings) != 2:
        raise Invalid("Revisar los dos cruces de Ferrocarril")
    plaza = next(f for f in world.of("square") if f.id == plan["square"])
    edge = sorted(plaza.shape.exterior.coords[:-1], key=lambda p: p[0])[:3]
    curb = LineString(edge)
    if not 35 < curb.length < 41 or not plaza.shape.boundary.buffer(0.01).covers(curb):
        raise Invalid("Ha cambiado el borde oeste de la plaza de la Unesco")
    for j in range(1, 17):
        q = curb.interpolate(j / 17, normalized=True)
        p = Point(q.x + 0.89, q.y - 0.31)
        if min(c.distance(p) for c in crossings) < 6.65 or not plaza.shape.contains(p):
            continue
        yield p, {}, j, "culture_post"


def outdoor(f, kind, seed):
    if kind == "culture_post":
        f.cylinder(0, 0, -0.17, 0.107, 0.95, "3b4749", 0.087, n=9)
        f.cylinder(0, 0, 0.65, 0.09, 0.045, "dedcca", n=9)
        f.cylinder(0, 0, 0.78, 0.089, 0.036, "5b6568", 0.062, n=9)
    elif kind == "culture_forks":
        # Farola en Y y luz lineal de elaboración propia.
        f.box(0, 0, -0.2, 0.29, 0.33, 2.77, "1a2028")
        for a, b, h in ((0, 0.24, 5.63), (-1.04, -0.11, 4.76), (1.17, 0, 4.59)):
            tube(f, 0, 0, 2.24, a, b, h, 0.133, "1e2229")
            f.box(a * 0.9, b - 0.13, h - 0.32, 0.121, 0.052, 0.203, "ffefc1")
    elif kind == "culture_lamps":
        f.cylinder(0, 0, -0.23, 0.098, 6.1, "383b3c", 0.066, n=9)
        tube(f, 0, 0, 5.42, 0.89, 0, 5.58, 0.041)
        f.cylinder(0.76, 0, 5.49, 0.28, 0.12, "d9d3bb", 0.33, n=12)
        f.cylinder(0.76, 0, 5.61, 0.33, 0.13, "4c575c", 0.16, n=12)
    elif kind == "culture_cypress":
        f.cylinder(0, 0, -0.14, 0.48, 0.17, "72664a", n=9)
        f.cylinder(0, 0, 0, 0.14, 1.76, "634339", 0.103, n=9)
        for k, r in enumerate((0.71, 0.8, 0.71, 0.6, 0.42, 0.24)):
            canopy(f, seed * 69 + k, r, 1.17 if k < 5 else 0.96, 1.48 + 0.8 * k, cool=True)
    else:
        raise Invalid("Tipo de mobiliario cultural desconocido")


def glass(f, start, span):
    # Reflejos esquemáticos del cielo y de la calle en bandas de vidrio originales.
    count = max(1, round(span / 2.95))
    w = span / count
    f.front(start + span / 2, -0.069, 1.04, span, 8.29, "212e35")
    for i in range(count):
        x = start + w * (i + 0.5)
        for j, c in enumerate(("36494b", "385556", "466674", "52788e", "64829c", "7595ae")):
            f.front(
                x,
                -0.083,
                1.09 + j * 1.35,
                w - 0.052,
                1.32,
                c if i % 4 else ("2a4147", "305353", "44616c", "4b708b", "5d7b91", "678ba6")[j],
            )
        f.box(x + w / 2 - 0.02, -0.104, 1.04, 0.038, 0.055, 8.21, "28353b")
    f.box(start + span / 2, -0.09, 1.02, span, 0.13, 0.12, "27343e")


def panels(f, lo, hi):
    length = hi - lo
    n = max(1, round(length / 3.3))
    w = length / n
    colors = ("c17e35", "d3913f", "cc8438", "d79744", "cd8035", "d18f39")
    f.front(lo + length / 2, -0.012, -0.49, length, 9.78, "86572d")
    for i in range(n):
        for j in range(7):
            f.front(lo + (i + 0.5) * w, -0.029, -0.22 + 1.36 * j, w - 0.023, 1.343, colors[(i + 2 * j) % 6])
    f.box(lo + length / 2, -0.064, 9.3, length, 0.16, 0.39, "38434a")


def station(f, model):
    span = math.hypot(*model["right"])
    panels(f, 0, span)
    glass(f, 0, 27.15)
    for z in [9.47, 9.57, 9.67]:
        f.front(span / 2, -0.152, z, span, 0.038, "222b31")
    joint = front(model)[1]
    extension = between(f.mesh, joint, model["end"], f.z)
    panels(extension, 0, math.dist(joint, model["end"]))
    # Visera ligera, junta de sombra y dos soportes sobre el frente oriental.
    f.box(42.85, -1.7, 4.89, 31.25, 3.8, 0.35, "d7ddd8", "stone", 5.5)
    f.box(42.85, -3.61, 4.96, 31.36, 0.13, 0.18, "afbec0")
    f.box(42.85, -3.7, 4.88, 31.31, 0.055, 0.073, "293f48")
    for x in PILLARS:
        f.cylinder(x, -1.7, -0.34, 0.347, 5.25, "c7c7c1", n=18)
        f.cylinder(x, -1.7, -0.36, 0.41, 0.68, "696d67", n=18)
        f.cylinder(x, -1.7, 4.67, 0.46, 0.237, "9aa3a1", n=18)
    for i in range(12):
        f.box(28.42 + i * 2.56, -3.1, 4.858, 0.39, 0.41, 0.043, "fff6ce")
    f.box(50, -0.13, -0.29, 9.45, 0.27, 5.07, "283636")
    for j in range(6):
        x = 46.27 + 1.49 * j
        f.front(x, -0.276, 0.03, 1.43, 3.25, ("334b55", "496574", "2c3b3e")[j % 3])
        f.front(x, -0.284, 3.43, 1.43, 1.03, "485655")
        f.box(x, -0.336, 0.36, 1.45, 0.067, 0.117, "bac5c5")
        f.front(x, -0.315, 1.46, 1.43, 0.064, "d4be98")
        f.box(x + 0.72, -0.3, -0.24, 0.067, 0.092, 4.9, "8a9b9e")
    f.box(50, -0.32, 3.19, 9.45, 0.24, 0.22, "a5afac")
    f.box(50, -0.168, 7.15, 10.66, 0.281, 1.65, "414c4b")
    f.front(50, -0.322, 7.218, 10.52, 1.514, WHITE, "central")
    f.box(50, -0.287, 8.78, 10.83, 0.41, 0.072, "d8dddd")
