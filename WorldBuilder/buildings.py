"""Exterior por huella y partes. La receta específica tiene precedencia sobre la tipología."""

import math
from functools import partial
from itertools import pairwise

import shapely as sh
from shapely import LineString, Point

from . import landmarks, ramon_y_cajal
from .core import Invalid, digest
from .geo import FOOT, pieces
from .materials import SHOP_ROWS
from .mesh import WHITE, Frame, triangulate

PALETTE = ("f2e3cc", "ffe4c5", "ebccad", "fff9ed", "e8d0bb", "f8ecdf", "e6bca3", "f4e3c9")
AWNINGS = ("2c615b", "a74b36", "c9934b", "903f49", "f0e2b7")


def seed_for(seed, ident):
    return int(digest(f"{seed}/build/{ident}".encode())[:8], 16)


def shapes(f, parts):
    if not f.attrs.get("parts"):
        yield f, f.shape
        return
    used = []
    for p in f.attrs["parts"]:
        item = parts[p]
        used.append(item.shape)
        yield item, item.shape
    residual = sh.difference(f.shape, sh.union_all(used))
    for poly in pieces(residual):
        if poly.area > 1.0:
            yield f, poly


def draped_eave(mesh, poly, z, roof_mat, color, pitched):
    """Faldón perimetral de cubierta con retranqueo interior en polígonos sencillos."""
    inner = poly.buffer(-1.5, join_style="mitre") if pitched else None
    if inner is None or inner.is_empty or inner.geom_type != "Polygon" or inner.area < 4:
        mesh.plate(poly, z, color, roof_mat, 3.8)
        return
    band = poly.difference(inner)
    for tri in triangulate(band):
        vertices = [(x, y, z + (0.62 if inner.distance(Point(x, y)) < 1e-5 else 0)) for x, y in tri]
        mesh.tri(*vertices, color, roof_mat, tri / 3.8)
    mesh.plate(inner, z + 0.62, color, roof_mat, 3.8)


def frontage_segments(row):
    yield row["start"], row["end"]
    if "next" in row:
        yield row["end"], row["next"]


def on_segment(a, b, row):
    return any(math.dist(a, x) < 0.01 and math.dist(b, y) < 0.01 for x, y in frontage_segments(row))


class Buildings:
    def __init__(self, world, terrain, manual, frontages=None, axis=None):
        self.terrain = terrain
        self.region = world.region
        self.manual = manual
        self.frontages = frontages or {}
        self.focus = None
        self.axis = axis
        if axis:
            self.focus = sh.union_all([axis.line.buffer(8.5), axis.access.buffer(9.5)])
            sh.prepare(self.focus)
        if any(f["recipe"] not in landmarks.RECIPES for f in manual.values()):
            raise Invalid("Receta manual desconocida")
        self.base = world.of("building")
        self.parts = {part.id: part for part in world.of("part")}
        owned = {key for f in self.base for key in f.attrs.get("parts", [])}
        self.items = self.base + [p for p in self.parts.values() if p.id not in owned]
        self.hosts = sh.STRtree([p.shape.representative_point() for p in self.items])
        self.roads = world.of("road", "square")
        self.streets = sh.STRtree([r.shape for r in self.roads])
        self.hulls = sh.STRtree([b.shape for b in self.items])
        self.shops = sh.STRtree([p.shape for p in world.of("poi") if p.attrs["category"] == "shop"])
        self.seed = partial(seed_for, self.region.seed)
        for f in self.items:
            if (model := self.manual.get(f.id)) and f.shape.distance(Point(model["anchor"])) > 2:
                raise Invalid(f"Revisar el anclaje manual de {model['id']}. La geometría ha cambiado")

            if model and model["recipe"] in ("station", "theatre"):
                ramon_y_cajal.validate(model, f)
            if model and model["recipe"] == "hospital":
                # Una esquina próxima no basta. Puerta y muro han de seguir lados
                # distintos del contorno y la normal del portal debe mirar al exterior.
                x, y = model["anchor"]
                u, v = model["right"]
                frame = Frame(None, (x, y), (u, v))
                span = math.hypot(u, v)
                line = LineString([*model["wing"], (x, y), (x + u, y + v)])
                if (
                    abs(span - landmarks.HOSPITAL_WIDTH) > 0.01
                    or not f.shape.boundary.buffer(0.01).covers(line)
                    or not f.shape.contains(Point(*frame.p(span / 2, 0.2, 0)[:2]))
                    or f.shape.covers(Point(*frame.p(span / 2, -0.2, 0)[:2]))
                ):
                    raise Invalid("Revisar el frente corto y el lateral del Hospitalillo")
        for key, row in self.frontages.items():
            feature = next((f for f in self.base if f.id == key), None)
            if (
                not feature
                or row["style"] not in {"ochre", "brick", "ivory"}
                or row.get("corner") not in {None, "mirador"}
                or (row.get("corner") and "next" not in row)
                or not all(
                    any(
                        math.dist(a, x) < 0.01 and math.dist(b, y) < 0.01
                        for poly in pieces(feature.shape)
                        for a, b in pairwise(sh.orient_polygons(poly).exterior.coords)
                    )
                    for x, y in frontage_segments(row)
                )
            ):
                raise Invalid("Revisar el frente peatonal " + key)

    def street_side(self, a, b):
        ux, uy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(ux, uy)
        ux /= length
        uy /= length
        center = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        q = Point(center.x + uy * 0.8, center.y - ux * 0.8)
        if len(self.hulls.query(q, predicate="within")):
            return False, False
        near = self.streets.query(center, predicate="dwithin", distance=12.0)
        for k in near:
            f = self.roads[k]
            if f.kind == "square":
                if f.shape.intersects(q) or f.shape.distance(q) < 2:
                    return True, True
                continue
            projected = f.shape.interpolate(f.shape.project(center))
            dx, dy = projected.x - center.x, projected.y - center.y
            dist = math.hypot(dx, dy)
            if dx * uy - dy * ux > 0.5 * dist and dist < 6 + f.attrs["width_m"] / 2:
                high = (
                    f.tags.get("highway") in FOOT
                    and f.tags.get("name")
                    or f.tags.get("highway") == "living_street"
                )
                return True, bool(high)
        return False, False

    def cell(self, mesh, detail, rect):
        for i in sorted(self.hosts.query(rect, predicate="covers")):
            f = self.items[i]
            p = self.hosts.geometries[i]
            if p.x == rect.bounds[2] or p.y == rect.bounds[3]:
                continue
            model = self.manual.get(f.id)
            if model:
                for poly in pieces(f.shape):
                    self.block(mesh, detail, f, poly, model)
                # Los perfiles del reloj y la portada se conservan hasta el alcance de edificios.
                landmarks.create(detail, self.terrain, model, mass=mesh)
            else:
                for item, shape in shapes(f, self.parts):
                    for poly in pieces(shape):
                        if poly.area > 0.2:
                            self.block(mesh, detail, item, poly, None)

    def block(self, mesh, detail, f, poly, model=None):
        poly = sh.orient_polygons(poly)
        if model and model["recipe"] in ("station", "theatre"):
            ramon_y_cajal.envelope(mesh, self.terrain, poly, model)
            return
        rng = self.seed(f.id)
        zbase = self.terrain.at(*poly.representative_point().coords[0])
        coords = list(poly.exterior.coords)
        grades = [self.terrain.at(x, y) for x, y in coords]
        zmin = min(grades) - 0.58
        zmax = max(grades)
        levels = f.attrs["levels"]
        ztop = max(zmax + 1.5, zbase + f.attrs["height_m"])
        style = ("brick", "brick", "ochre", "ivory", "brick", "ochre", "ivory")[rng % 7]
        body = PALETTE[(rng // 31) % len(PALETTE)]
        tint = ("fff9f3", "e4e6d7", "ffedce", "fff3de", "f7e3de")[(rng // 59) % 5]
        industrial = f.tags.get("building") in {
            "warehouse",
            "industrial",
            "shed",
            "garage",
            "garages",
            "roof",
        }
        if model:
            zbase = self.terrain.at(*model["anchor"])
            ztop = zbase + model["height"]
            levels = model["levels"]
            style = "stone" if model["recipe"] == "townhall" else "masonry"
            body = "f6edde"
            tint = WHITE
        override = self.frontages.get(f.id)
        if override:
            style = override["style"]
        has_shops = bool(len(self.shops.query(poly, predicate="dwithin", distance=3.0)))
        ground = min(ztop - 0.55, zbase + 3.55)
        ground = max(ground, min(ztop - 0.3, zmax + 1.8))
        default_split = ground
        for ring in [poly.exterior, *poly.interiors]:
            for a, b in zip(ring.coords, ring.coords[1:], strict=False):
                length = math.dist(a, b)
                if length < 0.001:
                    continue

                def wall(low, high, color, mat="solid", rep=(1, 1), offset=(0, 0), a=a, b=b):
                    if high > low:
                        mesh.quad((*a, low), (*b, low), (*b, high), (*a, high), color, mat, rep, offset)

                if model or length < 1.6 or industrial:
                    wall(zmin, ztop, body, style if model else "stone", (length / 5, (ztop - zmin) / 5))
                    continue
                front, busy = self.street_side(a, b)
                ground = default_split
                if override and on_segment(a, b, override):
                    if override.get("corner") == "mirador":
                        wall(zmin, ztop, "f7f0e2", "ladrillo", (length / 4.0, (ztop - zmin) / 4))
                        facade = Frame(detail, a, (b[0] - a[0], b[1] - a[1]), zbase)
                        landmarks.gallery(
                            facade,
                            length,
                            ztop - zbase,
                            ground - zbase,
                            zmin - zbase,
                            levels,
                            math.dist(b, override["end"]) < 0.01,
                        )
                        continue
                    front, busy = True, True
                cafe = front and (busy or has_shops or rng % 9 == 0) and length > 3.1
                bays = max(1, round(length / 3.25))
                floors = max(1, levels - 1)
                if front or ring != poly.exterior:
                    street_level = (
                        cafe
                        and self.focus is not None
                        and self.focus.contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
                    )
                    if street_level:
                        # El solar puede subir varios metros detrás de la tienda.
                        # La imposta es horizontal. El umbral se ajusta por cada módulo.
                        ground = min(ztop - 0.42, max(self.terrain.at(*a), self.terrain.at(*b)) + 3.56)
                    if cafe:
                        # Los módulos contiguos alternan diseños ficticios. El ID real del
                        # comercio queda fuera de esta asignación visual aproximada.
                        count = max(1, round(length / 6))
                        for bay in range(count):
                            slot = (rng + bay * 3) % SHOP_ROWS
                            p, q = bay / count, (bay + 1) / count
                            left = (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p)
                            right = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
                            sill = zbase - 0.18
                            if street_level:
                                center = ((left[0] + right[0]) / 2, (left[1] + right[1]) / 2)
                                # Los locales opuestos del paseo alternan rótulos propios.
                                along = self.axis.line.project(Point(center))
                                if (
                                    0 < along < self.axis.length
                                    and self.axis.line.distance(Point(center)) < 8.5
                                ):
                                    side = self.axis.coordinates([center])[0, 0]
                                    slot = (math.floor(along / 5.9) + (4 if side > 0 else 0)) % SHOP_ROWS
                                sill = (
                                    min(self.terrain.at(*point) for point in (left, center, right)) - 0.09
                                )
                                wall(zmin, sill, "928374", a=left, b=right)
                                unit = Frame(detail, left, (b[0] - a[0], b[1] - a[1]), sill)
                                storefront(unit, length / count, ground - sill, slot)
                            wall(
                                sill,
                                ground,
                                WHITE,
                                "shops",
                                (1, 1 / SHOP_ROWS),
                                (0, slot / SHOP_ROWS),
                                left,
                                right,
                            )
                        if not street_level:
                            wall(zmin, zbase - 0.18, "998677")
                    else:
                        wall(zmin, ground, tint, "entry", (max(0.5, bays / 2), 1))
                    if levels > 1:
                        wall(
                            ground, ztop, tint, style, (bays / 2, floors / 2), (0, 0.5 if floors % 2 else 0)
                        )
                    else:
                        wall(ground, ztop, body)
                    if front and length > 3.15:
                        frame = Frame(detail, a, (b[0] - a[0], b[1] - a[1]), zbase)
                        architecture(
                            frame,
                            length,
                            ztop - zbase,
                            ground - zbase,
                            cafe and not street_level,
                            busy,
                            bays,
                            levels,
                            rng,
                        )
                else:
                    wall(
                        zmin,
                        ztop,
                        body,
                        "stone" if style != "brick" else "ladrillo",
                        (length / 5, (ztop - zmin) / 5),
                    )
        if (
            override
            and override.get("corner") == "mirador"
            and poly.distance(Point(override["end"])) < 0.01
        ):
            landmarks.mirador(mesh, override, ztop, default_split, levels)
        mesh.plate(poly, zmin, "aaa092", reverse=True)
        roof_tiles = not industrial and rng % 6 != 1 and levels < 6
        if model:
            roof_tiles = model["recipe"] in ("cathedral", "hospital")
        if override and override.get("corner"):
            roof_tiles = False
        if roof_tiles:
            roof_mat = "roof"
            top = ("f8d5c3", "f3f0e2", "f6be9e", "ece3cf", "ccc5c2", "ffecc7")[rng % 6]
        else:
            roof_mat = "paving"
            top = "eee4db"
        pitched = (
            roof_tiles and not model and not poly.interiors and 60 < poly.area < 420 and len(coords) < 16
        ) or bool(model and model["recipe"] == "hospital")
        draped_eave(mesh, poly, ztop, roof_mat, top, pitched)
        if not model and poly.area > 95 and rng % 3 != 0:
            q = poly.representative_point()
            if poly.boundary.distance(q) > 1.9:
                frame = Frame(detail, (q.x, q.y), z=ztop)
                frame.box(0, 0, 0, 1.9, 1.5, 1.46, body, bottom=False)
                frame.box(0, 0, 1.46, 2.1, 1.7, 0.14, "b9aaa0")
                if rng % 4 == 0:
                    frame.cylinder(0, 0, 1.56, 0.04, 1.86, "908479", n=5)
                    frame.box(0, 0, 3.17, 1.65, 0.05, 0.06, "8a8177")


def storefront(f, w, h, slot):
    """Marcos en relieve sobre el atlas propio. La lona queda debajo de la rotulación."""
    for x in (0.008, 0.37, 0.594, 0.992):
        f.box(x * w, -0.047, -0.08, 0.065, 0.112, h * 0.733 + 0.08, "43403c")
    f.box(w / 2, -0.063, h * 0.722, w - 0.041, 0.136, 0.064, "3b3c39")
    f.box(w / 2, -0.113, h * 0.949, w - 0.015, 0.23, 0.083, "e2d4bc")
    f.box(w * 0.406, -0.105, h * 0.28, 0.042, 0.093, 0.42, "dcbb86")
    if slot not in (0, 1, 3, 5) or w < 3.0:
        return
    z = h * 0.736
    color = ("95412e", "245746", "56524c", "ead9b9", "864f38", "78365b")[slot]
    for side in (-1, 1):
        x = w / 2 + side * (w / 2 - 0.21)
        f.box(x, -0.453, z - 0.212, 0.043, 0.88, 0.058, "545452")
    points = (
        f.p(0.13, -0.91, z - 0.174),
        f.p(w - 0.13, -0.91, z - 0.174),
        f.p(w - 0.13, 0, z),
        f.p(0.13, 0, z),
    )
    f.mesh.quad(*points, color)
    f.mesh.quad(*reversed(points), "b1a68b")
    f.box(w / 2, -0.91, z - 0.30, w - 0.26, 0.043, 0.133, color)
    for k in range(1, int((w - 0.18) / 0.42)):
        f.front(0.06 + k * 0.42, -0.935, z - 0.293, 0.12, 0.126, "e6d9bb")


def architecture(f, w, h, split, shop, busy, bays, levels, seed):
    """Los toldos y balcones son decorado inferido. Se evita repetirlos en medianeras."""
    f.box(w / 2, -0.09, h - 0.14, w, 0.29, 0.19, "dccab3", bottom=True)
    if levels > 1:
        f.box(w / 2, -0.092, split - 0.11, w, 0.26, 0.16, "ddc4af")
    if shop and seed % 5 != 0:
        color = AWNINGS[(seed // 7) % len(AWNINGS)]
        low = split - 0.82
        f.mesh.quad(
            f.p(0.12, -1.02, low),
            f.p(w - 0.12, -1.02, low),
            f.p(w - 0.12, 0, low + 0.39),
            f.p(0.12, 0, low + 0.39),
            color,
        )
        f.box(w / 2, -1.0, low - 0.18, w - 0.22, 0.058, 0.19, color)
        if busy:
            for i in range(1, int(w / 0.47)):
                f.front(i * 0.47, -1.036, low - 0.18, 0.11, 0.18, "e2d3b6")
    if not busy or levels < 2 or seed % 3 == 0:
        return
    for level in range(min(3, levels - 1)):
        floor = split + 0.28 + level * (h - split) / (levels - 1)
        if floor + 1.1 > h:
            break
        for i in range(min(bays, 8)):
            x = w * (i + 0.5) / bays
            width = min(2.12, w / bays - 0.2)
            f.box(x, -0.34, floor, width, 0.82, 0.123, "d6c5af")
            f.box(x, -0.73, floor + 1.03, width, 0.069, 0.059, "393a39")
            for j in range(7):
                f.box(x + width * (j / 6 - 0.5), -0.73, floor + 0.14, 0.033, 0.034, 0.89, "393a39")
