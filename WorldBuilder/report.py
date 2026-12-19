"""Métricas con denominadores explícitos. No equivalen a precisión sobre el terreno."""

from collections import Counter

import shapely as sh

from .core import IGN_CREDIT, OSM_CREDIT, Invalid
from .geo import pieces
from .network import connectivity


def assess(world, terrain, graph):
    r = world.region
    buildings = world.of("building")
    roads = world.of("road")
    if not buildings or not roads:
        raise Invalid("Se requiere al menos una vía y un edificio")
    for f in world.features:
        if f.shape.is_empty or not f.shape.is_valid or not r.extent.buffer(0.001).covers(f.shape):
            raise Invalid(f"Geometría fuera del dominio o inválida en {f.id}")
    h = terrain.heightmap()
    z = [n / 100 + r.origin[2] for row in h["values"] for n in row]
    return {
        "region": r.id,
        "area_km2": r.extent.area / 1e6,
        "source_counts": dict(Counter(f.kind for f in world.features)),
        "street_segments": len(roads),
        "street_km": round(sum(f.shape.length for f in roads) / 1000, 4),
        "street_names": len({f.tags["name"] for f in roads if "name" in f.tags}),
        "road_width_source": dict(Counter(f.attrs["width_source"] for f in roads)),
        "footprints": len(buildings),
        "footprint_union_m2": round(sh.union_all([f.shape for f in buildings]).area, 1),
        "courtyards": sum(len(p.interiors) for f in buildings for p in pieces(f.shape)),
        "building_source": dict(Counter(f.attrs["height_source"] for f in buildings)),
        "clipped_buildings": sum(f.attrs["partial"] for f in buildings),
        "min_elevation_m": min(z),
        "max_elevation_m": max(z),
        "pois": dict(Counter(f.attrs["category"] for f in world.of("poi"))),
        "diagnostics": world.diagnostics,
        "network": {mode: connectivity(graph, mode) for mode in ("car", "walk")},
        "attribution": [OSM_CREDIT, IGN_CREDIT],
        "limits": [
            "Cobertura respecto al extracto, sin censo de exhaustividad.",
            "Las alturas por plantas y tipología son estimaciones, no mediciones.",
            "Grafo preliminar sin restricciones de giro ni comprobación de accesibilidad.",
        ],
    }
