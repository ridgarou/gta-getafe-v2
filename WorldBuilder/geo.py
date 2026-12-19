"""Extracción vectorial. Los objetos son locales en metros, nunca lon/lat disfrazados de metros."""

import re
from collections import Counter
from dataclasses import dataclass

import shapely as sh
from shapely import LineString, Point, Polygon

from .core import Invalid, digest

LINE_WIDTHS = {
    "living_street": 4.5,
    "service": 3.2,
    "residential": 5.2,
    "tertiary": 6.4,
    "primary": 7,
    "secondary": 6.5,
    "unclassified": 5,
    "motorway": 8,
    "trunk": 7,
    "motorway_link": 4.5,
    "footway": 1.8,
    "pedestrian": 6.0,
    "cycleway": 2.4,
    "path": 1.6,
    "steps": 2.0,
}
FOOT = {"pedestrian", "footway", "steps", "path"}
VEHICLES = set(LINE_WIDTHS) - FOOT - {"cycleway"}
GREEN = {"garden", "park", "playground", "pitch", "dog_park"}
BUSINESSES = {"bar", "cafe", "restaurant", "fast_food", "pharmacy", "ice_cream", "pub", "bank", "cinema"}
LANDMARKS = {
    "townhall",
    "theatre",
    "place_of_worship",
    "hospital",
    "library",
    "school",
    "university",
    "arts_centre",
}


def pieces(geom, kind="Polygon"):
    if geom.is_empty:
        return
    if geom.geom_type == kind:
        yield geom
    elif hasattr(geom, "geoms"):
        for g in geom.geoms:
            yield from pieces(g, kind)


def measure(value, maximum=150):
    """Metros y pies explícitos. Evita interpretar rangos, semicolons y valores con unidades dudosas."""
    m = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*(m|meters?|ft|')?\s*", str(value))
    if m:
        result = float(m[1].replace(",", ".")) * (0.3048 if m[2] in ("ft", "'") else 1)
        if 0 < result <= maximum:
            return round(result, 3)
    return None


def count(value, maximum=50):
    s = str(value)
    return int(s) if re.fullmatch(r"\d{1,2}", s) and 0 < int(s) <= maximum else None


def height(tags, identifier, seed):
    explicit = measure(tags.get("height"))
    floors = count(tags.get("building:levels"))
    top = measure(tags.get("roof:height"), 20) or 0
    if explicit and explicit >= 1:
        return {
            "height_m": explicit,
            "height_source": "osm:height",
            "levels": floors or max(1, round(explicit / 3.1)),
        }
    if floors:
        return {
            "height_m": round(floors * 3.0 + 0.65 + top, 2),
            "height_source": "osm:levels",
            "levels": floors,
        }
    typ = tags.get("building")
    key = int(digest(f"{seed}/{identifier}".encode())[:8], 16)
    if typ in ("industrial", "warehouse", "retail"):
        return {"height_m": 6.5, "height_source": "typology", "levels": 1}
    if typ in ("garage", "garages", "shed", "roof", "service", "hut"):
        floors = 1
    elif typ == "apartments":
        floors = 4 + key % 2
    elif typ in ("house", "detached", "terrace"):
        floors = 2
    else:
        floors = (2, 2, 3, 3, 3, 4, 4, 5)[key % 8]
    return {"height_m": round(floors * 3.0 + 0.65 + top, 2), "height_source": "typology", "levels": floors}


def road(tags):
    kind = tags["highway"]
    lanes = count(tags.get("lanes"), 12)
    width = measure(tags.get("width"), 50)
    source = "osm:width"
    if not width:
        if lanes and kind in VEHICLES:
            width = round(
                lanes * (3.25 if kind in ("tertiary", "primary", "trunk", "motorway") else 2.85), 2
            )
            source = "osm:lanes"
        else:
            width = LINE_WIDTHS[kind]
            source = "typology"
    direction = tags.get(
        "oneway", "yes" if tags.get("junction") == "roundabout" or kind == "motorway" else "no"
    )
    restricted = tags.get("access") in ("private", "no")
    drive = (
        kind in VEHICLES
        and not restricted
        and all(tags.get(k) not in ("private", "no") for k in ("motor_vehicle", "motorcar", "vehicle"))
    )
    walk = (
        kind not in ("motorway", "motorway_link", "trunk", "cycleway")
        and not restricted
        and tags.get("foot") not in ("no", "private")
    )
    return {
        "width_m": width,
        "width_source": source,
        "lanes": lanes,
        "motor": drive,
        "foot": walk,
        "direction": -1 if direction == "-1" else int(direction in ("yes", "true", "1")),
        "speed_kmh": count(tags.get("maxspeed"), 99),
        "layer": tags.get("layer", "0"),
    }


def poi_kind(tags):
    if tags.get("shop") or tags.get("amenity") in BUSINESSES:
        return "shop"
    if (
        tags.get("amenity") in LANDMARKS
        or tags.get("historic")
        or tags.get("tourism")
        or tags.get("building") in ("church", "chapel", "cathedral")
    ):
        return "landmark"
    if tags.get("place") == "square" or (
        tags.get("name", "").startswith("Plaza") and tags.get("area") == "yes"
    ):
        return "square"


def area_kind(t):
    if t.get("building:part") not in (None, "no"):
        return "part"
    if t.get("building") not in (None, "no"):
        return "building"
    if t.get("place") == "square" or t.get("area") == "yes" and t.get("highway") in FOOT:
        return "square"
    if t.get("leisure") in GREEN or t.get("landuse") in ("grass", "flowerbed", "recreation_ground"):
        return "green"
    if t.get("natural") == "water" or t.get("amenity") == "fountain":
        return "water"
    if t.get("amenity") == "parking" and t.get("parking") not in ("underground", "multi-storey"):
        return "parking"


def polygonal(g, stats):
    if not g.is_valid:
        g = sh.make_valid(g)
        stats["repaired"] += 1
    parts = [p for p in pieces(g) if p.area > 0.005]
    if not parts:
        stats["degenerate"] += 1
        return Polygon()
    return sh.union_all(parts) if len(parts) > 1 else parts[0]


def relation_geometry(members, ways, stats):
    """Monta tanto anillos completos como contornos partidos entre varias vías."""
    rings = {"outer": [], "inner": []}
    for m in members:
        if m["type"] != "way":
            continue
        role = m["role"] or "outer"
        if role not in rings:
            continue
        line = ways.get(m["ref"])
        if line is None:
            stats["missing_members"] += 1
            return Polygon()
        rings[role].append(line)

    def assemble(lines):
        if not lines:
            return Polygon()
        polys, cuts, dangles, invalid = sh.polygonize_full(lines)
        if any(not c.is_empty for c in (cuts, dangles, invalid)):
            stats["incomplete_relations"] += 1
            return Polygon()
        return sh.union_all(list(polys.geoms))

    ext = assemble(rings["outer"])
    holes = assemble(rings["inner"])
    if rings["inner"] and (holes.is_empty or not ext.covers(holes)):
        stats["invalid_holes"] += 1
        return Polygon()
    return polygonal(ext.difference(holes), stats)


@dataclass
class Feature:
    id: str
    kind: str
    shape: object
    tags: dict
    attrs: dict

    def serial(self):
        return {
            "id": self.id,
            "kind": self.kind,
            "geometry": sh.geometry.mapping(self.shape),
            "tags": self.tags,
            "attrs": self.attrs,
        }

    @classmethod
    def from_serial(cls, f):
        return cls(f["id"], f["kind"], sh.geometry.shape(f["geometry"]), f["tags"], f["attrs"])


@dataclass
class World:
    region: object
    features: list
    diagnostics: dict

    def of(self, *kinds):
        return [f for f in self.features if f.kind in kinds]

    def serial(self):
        return {
            "schema": 1,
            "region": self.region.id,
            "epsg": self.region.epsg,
            "origin": self.region.origin,
            "axes": ["east_m", "north_m"],
            "diagnostics": self.diagnostics,
            "features": [f.serial() for f in self.features],
        }


def extract(region, elements):
    stats = Counter()
    extent = region.extent
    points = {}
    features = []
    consumed = set()
    lines = {}
    areas = []
    partlist = []
    base = []

    def add(id_, kind, g, t, attrs=None):
        features.append(Feature(id_, kind, g, t, attrs or {}))

    for e in elements:
        if e["type"] != "node":
            continue
        xy = tuple(round(v, 3) for v in region.xy(e["lon"], e["lat"]))
        points[e["id"]] = xy
        if not (t := e.get("tags")) or not extent.covers(p := Point(xy)):
            continue
        id_ = f"n{e['id']}"
        if category := poi_kind(t):
            add(id_, "poi", p, t, {"category": category})
        elif (
            t.get("natural") == "tree"
            or t.get("amenity") in ("bench", "fountain", "drinking_water", "waste_basket", "recycling")
            or t.get("highway") in ("crossing", "street_lamp", "traffic_signals", "bus_stop")
            or t.get("barrier") == "bollard"
        ):
            add(id_, "prop", p, t)

    for e in elements:
        if e["type"] != "way":
            continue
        if any(i not in points for i in e["nodes"]):
            stats["missing_nodes"] += 1
            continue
        coords = [points[i] for i in e["nodes"]]
        if len(set(coords)) < 2:
            stats["degenerate"] += 1
            continue
        lines[e["id"]] = sh.remove_repeated_points(LineString(coords))

    for e in elements:
        if e["type"] != "relation" or e["tags"].get("type") != "multipolygon":
            continue
        t = e["tags"]
        if not area_kind(t):
            continue
        g = relation_geometry(e["members"], lines, stats)
        if g.is_empty:
            continue
        consumed.update((m["ref"], area_kind(t)) for m in e["members"] if m["role"] in ("outer", ""))
        areas.append((f"r{e['id']}", t, g))
    for e in elements:
        if e["type"] != "way" or e["id"] not in lines:
            continue
        t = e.get("tags", {})
        line = lines[e["id"]]
        id_ = f"w{e['id']}"
        kind = area_kind(t)
        if kind and (e["id"], kind) not in consumed:
            if not line.is_closed or len(line.coords) < 4:
                stats["unclosed_areas"] += 1
            else:
                areas.append((id_, t, polygonal(Polygon(line.coords), stats)))
        if t.get("highway") not in LINE_WIDTHS or t.get("area") == "yes":
            continue
        if not line.intersects(extent):
            continue
        if t.get("tunnel") not in (None, "no", "building_passage") or t.get("bridge") not in (None, "no"):
            stats["separated_grade_omitted"] += 1
            continue
        # La intersección GEOS de una polilínea autocruzada crea nodos ficticios.
        # Conservar los segmentos contiguos originales para el grafo.
        attrs = road(t)
        runs = []
        current = []
        for n, m in zip(e["nodes"], e["nodes"][1:], strict=False):
            u, v = points[n], points[m]
            if u == v:
                continue
            seg = LineString((u, v))
            if not extent.covers(seg):
                seg = seg.intersection(extent)
                if seg.is_empty or seg.geom_type != "LineString" or seg.length < 0.001:
                    continue
            a, b = seg.coords
            pair = [
                (str(n) if a == u else f"{id_}-{n}-{m}a", a),
                (str(m) if b == v else f"{id_}-{n}-{m}b", b),
            ]
            if current and current[-1][0] == pair[0][0]:
                current.append(pair[1])
            else:
                current = pair
                runs.append(current)
        for i, run in enumerate(runs):
            add(
                id_ + (f".{i}" if i else ""),
                "road",
                LineString([q[1] for q in run]),
                t,
                dict(attrs, nodes=[q[0] for q in run]),
            )
    seen = set()
    for id_, t, g in areas:
        if g.is_empty or not extent.intersects(g):
            continue
        cut = g.intersection(extent)
        if cut.area < 0.2:
            stats["tiny_at_boundary"] += 1
            continue
        cut = polygonal(cut, stats)
        if cut.is_empty:
            continue
        kind = area_kind(t)
        fingerprint = (kind, sh.normalize(cut).wkb)
        if fingerprint in seen:
            stats["duplicate_areas"] += 1
            continue
        seen.add(fingerprint)
        if abs(g.area - cut.area) > 0.01:
            stats["clipped_areas"] += 1
        if kind in ("building", "part"):
            attrs = height(t, id_, region.seed)
            attrs["partial"] = abs(g.area - cut.area) > 0.01
            (base if kind == "building" else partlist).append(Feature(id_, kind, cut, t, attrs))
        else:
            add(id_, kind, cut, t)
        if category := poi_kind(t):
            add(id_ + "@poi", "poi", cut.representative_point(), t, {"category": category, "host": id_})
    # Sustituir solo la parte de la huella cubierta por piezas OSM con plantas.
    tree = sh.STRtree([p.shape for p in partlist])
    for f in base:
        owners = [
            partlist[i]
            for i in tree.query(f.shape, predicate="intersects")
            if f.shape.intersection(partlist[i].shape).area > partlist[i].shape.area * 0.8
        ]
        if owners:
            f.attrs["parts"] = [p.id for p in sorted(owners, key=lambda f: f.id)]
            stats["with_parts"] += 1
        features.append(f)
    features.extend(partlist)
    if stats["missing_nodes"] or stats["missing_members"]:
        raise Invalid("Extracto OSM incompleto. Faltan referencias")
    features.sort(key=lambda f: (f.kind, f.id))
    if len({(f.kind, f.id) for f in features}) != len(features):
        raise Invalid("Identificador de elemento duplicado")
    return World(region, features, dict(stats))
