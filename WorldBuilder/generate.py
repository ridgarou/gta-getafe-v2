"""Generación por celdas, caché verificable, catálogo de hitos y entrega GLB."""

import io
import time
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh

from . import VERSION, cadastre, ramon_y_cajal
from .buildings import Buildings
from .core import IGN_CREDIT, OSM_CREDIT, ROOT, Invalid, canonical, digest, log, read, save, sha, write
from .geo import pieces
from .glb import GLB, verify
from .ground import Ground
from .materials import SHOP_FILE, textures
from .mesh import Mesh
from .street import Decor
from .walk import STEP, raster

MODULES = [
    "buildings",
    "core",
    "geo",
    "glb",
    "ground",
    "height",
    "landmarks",
    "ramon_y_cajal",
    "materials",
    "mesh",
    "street",
    "streetscape",
    "walk",
    "generate",
]


def code_fingerprint(*, geometry_only=False):
    base = Path(__file__).parent
    sources = {name: sha(base / f"{name}.py") for name in MODULES}
    # El orden y los nombres de las superficies sí afectan a los lotes. La rotulación,
    # en cambio, se aplica al recrear las texturas en el empaquetado del GLB.
    if not geometry_only:
        sources["shops"] = sha(SHOP_FILE)
    return digest(canonical(sources))


def pack(layers):
    buf = io.BytesIO()
    data = {
        f"{layer}.{mat}.{attr}": arr
        for layer, batches in layers.items()
        for mat, props in batches.items()
        for attr, arr in props.items()
    }
    np.savez(buf, **data)
    return buf.getvalue()


def restore(blob):
    layers = {}
    with np.load(io.BytesIO(blob), allow_pickle=False) as data:
        for key in data.files:
            layer, mat, attr = key.split(".")
            layers.setdefault(layer, {}).setdefault(mat, {})[attr] = data[key]
    return layers


def variant(world, work, models):
    """Solo sala de estudio. Estima la volumetría, sin reemplazar huellas por parcelas."""
    path = cadastre.acquire(world.region, work, offline=True)
    stats, matches = cadastre.compare(world, list(cadastre.parts(world.region, path)))
    affected = 0
    for f in world.of("building"):
        match = matches.get(f.id)
        if f.id in models or not match or f.attrs["height_source"] != "typology" or f.attrs.get("parts"):
            continue
        if f.tags.get("amenity") == "place_of_worship" or f.tags.get("building") in (
            "church",
            "chapel",
            "industrial",
        ):
            continue
        levels = match["mode"]
        f.attrs.update(levels=levels, height_m=round(3.0 * levels + 0.65, 2), height_source="local:study")
        affected += 1
    stats["applied"] = affected
    return stats


def catalog(world, models):
    result = []
    r = world.region
    for f in world.of("building", "square"):
        model = models.get(f.id)
        if not model and not f.tags.get("name"):
            continue
        p = f.shape.representative_point()
        ll = r.lonlat(p.x, p.y)
        record = {
            "id": model["id"] if model else f.id,
            "name": f.tags.get("name", f.id),
            "source": f.id,
            "category": model["category"] if model else f.kind,
            "lonlat": [round(n, 7) for n in ll],
            "xy": [round(p.x, 2), round(p.y, 2)],
            "area_m2": round(f.shape.area, 2),
            "bounds": [round(n, 2) for n in f.shape.bounds],
            "recipe": model["recipe"] if model else "procedural",
            "quality": "B" if model else "C",
            "references": model["references"] if model else [],
            "state": "modelo estimado",
        }
        if model:
            if "name" in model:
                record["source_name"] = record["name"]
                record["name"] = model["name"]
            record["view"] = model["view"]
            record["base_height_m"] = model["height"]
        result.append(record)
    return result


def mapdata(world, manual):
    def xy(p):
        return [round(n, 2) for n in p]

    def loops(g):
        return [[xy(q) for q in ring.coords] for ring in [g.exterior, *g.interiors]]

    bld = [
        {
            "id": f.id,
            "rings": loops(poly),
            "height": manual.get(f.id, {}).get("height", f.attrs["height_m"]),
        }
        for f in world.of("building", "part")
        for poly in pieces(f.shape)
    ]
    roads = [
        {
            "id": f.id,
            "name": f.tags.get("name", ""),
            "class": f.tags["highway"],
            "width": f.attrs["width_m"],
            "walk": f.attrs["foot"],
            "points": [xy(p) for p in f.shape.coords],
        }
        for f in world.of("road")
    ]
    places = [
        {"name": f.tags.get("name", ""), "kind": f.kind, "rings": loops(g)}
        for kind in ("square", "green", "water")
        for f in world.of(kind)
        for g in pieces(f.shape)
    ]
    return {
        "buildings": bld,
        "roads": roads,
        "places": places,
        "bounds": world.region.extent.bounds,
        "credit": OSM_CREDIT,
    }


def dependency_index(world, terrain, manual):
    fs = world.features
    index = sh.STRtree([f.shape for f in fs])
    frontages = manual.get("frontages", {})
    areas = {}
    if plaza := manual.get("plaza"):
        areas[plaza["id"]] = plaza
    if walk := manual.get("culture_walk"):
        for key in ("road", "square"):
            areas[walk[key]] = walk
    if axis := manual.get("promenade"):
        for key in ("id", "end", "across", "start"):
            areas[axis[key]] = axis
    ctx = [
        digest(
            canonical(
                [f.serial(), manual.get("models", {}).get(f.id), frontages.get(f.id), areas.get(f.id)]
            )
        )
        for f in fs
    ]
    recipes = {
        k: v
        for k, v in manual.items()
        if k not in ("models", "frontages", "plaza", "promenade", "culture_walk")
    }
    r = world.region
    key = digest(
        canonical(
            [
                VERSION,
                code_fingerprint(geometry_only=True),
                r.seed,
                r.origin,
                r.bounds,
                r.cell,
                recipes,
                digest(terrain.grid.astype("<f8").tobytes()),
            ]
        )
    )

    def dependencies(rect):
        indices = set(index.query(rect.buffer(36, join_style="mitre"), predicate="intersects"))
        # Los edificios completos se asignan por punto interior. Cubrir también la calle al otro lado.
        for i in list(indices):
            f = fs[i]
            if f.kind in ("building", "part") and rect.covers(f.shape.representative_point()):
                indices.update(index.query(f.shape, predicate="dwithin", distance=25))
        return digest(canonical([key, rect.bounds, [ctx[i] for i in sorted(indices)]]))

    return dependencies


def create_tile(rect, ground, buildings, decor):
    surface = ground.cell(rect)
    blocks = Mesh()
    detail = Mesh()
    buildings.cell(blocks, detail, rect)
    ground.marks(detail, rect)
    decor.cell(detail, rect)
    return {"ground": surface.freeze(), "buildings": blocks.freeze(), "details": detail.freeze()}


def generate(world, terrain, graph, report, work, study=False, cell=None, rebuild=False):
    started = time.monotonic()
    r = world.region
    source_path = ROOT / "Assets" / "Original" / f"{r.overrides}.json"
    manual = read(source_path) if source_path.is_file() else {"models": {}}
    models = manual["models"]
    if manual.get("region", r.id) != r.id:
        raise Invalid("Recetas de otra región")
    missing = set(models) - {f.id for f in world.of("building")}
    if missing:
        raise Invalid(f"Anclajes manuales sin geometría fuente {sorted(missing)}")
    choices = [(n, g) for n, g in r.cells() if not cell or n == cell]
    if not choices:
        raise Invalid("Celda fuera del ámbito de la región")
    if study:
        report["cadastre"] = variant(world, work, models)
    report["model_height_sources"] = dict(
        Counter("specific" if f.id in models else f.attrs["height_source"] for f in world.of("building"))
    )
    public = not study
    base = (work / "output" if public else work / "private" / "models") / r.id
    out = base if not cell else base / "cells" / cell
    cache = work / "cells" / r.id / ("study" if study else "osm")
    dependencies = dependency_index(world, terrain, manual)
    ground = Ground(world, terrain, manual)
    buildings = Buildings(world, terrain, models, manual.get("frontages"), ground.axis)
    decor = Decor(world, terrain, manual)
    images = textures()
    glb = GLB(r)
    cells = []
    skipped = 0
    total = Counter()
    for name, rect in choices:
        key = dependencies(rect)
        file = cache / f"{name}.npz"
        stamp = file.with_suffix(".json")
        layers = None
        if not rebuild and stamp.is_file() and file.is_file():
            try:
                entry = read(stamp)
                if entry["dependencies"] == key and sha(file) == entry["sha256"]:
                    layers = restore(file.read_bytes())
                    skipped += 1
            except (OSError, ValueError, KeyError, zipfile.BadZipFile):
                log("recompute", cell=name)
        if layers is None:
            layers = create_tile(rect, ground, buildings, decor)
            data = pack(layers)
            write(file, data)
            entry = {"dependencies": key, "sha256": digest(data)}
            save(stamp, entry)
        counts = {
            layer: glb.add(f"{name}_{layer}", layers[layer], images)
            for layer in sorted(layers)
            if layers[layer]
        }
        cells.append({"name": name, "bounds": rect.bounds, "inputs": key, "triangles": counts})
        total.update(counts)
    if study:
        glb.doc["asset"]["copyright"] += " | " + cadastre.source(r)[0]["attribution"] + " · estudio local"
    payload = glb.bytes()
    checked = verify(payload)
    if checked["triangles"] != sum(total.values()):
        raise Invalid("Diferencia entre triángulos generados y verificados")
    report.update(
        mesh=checked,
        triangles_per_layer=dict(total),
        glb_bytes=len(payload),
        cell=cell,
        modelled_landmarks=len(models),
        manual_recipes=sorted(models),
        prop_types=dict(Counter(p[3] for p in decor.props)),
    )
    if ground.axis:
        report["pedestrian_review"] = {
            "axis": ground.axis.plan["id"],
            "length_m": round(ground.axis.length, 3),
            "junction": [ground.axis.plan[key] for key in ("across", "end")],
            "frontages": sorted(manual.get("frontages", {})),
            "garden_shapes": sorted(decor.gardens),
            "source_views": sorted(
                set(ground.axis.plan["references"] + manual.get("plaza", {}).get("references", []))
            ),
            "field_verified_facades": 0,
            "state": "Exterior estimado. Arbolado, sección urbana, comercio y mobiliario de diseño.",
        }
    files = {
        "scene.glb": payload,
        "quality.json": canonical(report),
        "landmarks.json": canonical(catalog(world, models)),
    }
    if not cell:
        files.update(
            {
                "map.json": canonical(mapdata(world, models)),
                "terrain.json": canonical(
                    terrain.heightmap() | {"stairs": ramon_y_cajal.surfaces(terrain, models)}
                ),
                "graph.json": canonical(graph),
                "streets.json": canonical([f.serial() for f in world.of("road")]),
            }
        )
    if not cell:
        nav = raster(world, decor, manual)
        files["walk.bin"] = nav.tobytes()
        files["walk.json"] = canonical(
            {
                "step": STEP,
                "width": nav.shape[1],
                "height": nav.shape[0],
                "bounds": r.extent.bounds,
                "axes": ["east", "south"],
                "unit": "m",
                "credit": OSM_CREDIT,
            }
        )
    if public and not cell:
        files["osm-derived.json"] = canonical(world.serial())
    source_lock = read(r.lock) if r.lock.exists() else {}
    manifest = {
        "schema": 1,
        "id": r.id,
        "generator": VERSION,
        "code": code_fingerprint(),
        "epsg": r.epsg,
        "origin": r.origin,
        "bounds": r.bounds,
        "cell_m": r.cell,
        "seed": r.seed,
        "cells": cells,
        "scope": "cell" if cell else "region",
        "updated": source_lock.get("retrieved"),
        "sources": source_lock.get("sha256", {}),
        "snapshot": r.osm_date,
        "distribution": "technical" if public else "private-study",
        "generation": "complete",
        "validation": "mesh-checked",
        "files": {k: digest(v) for k, v in files.items()},
        "credits": [OSM_CREDIT, IGN_CREDIT] + ([] if public else [cadastre.source(r)[0]["attribution"]]),
    }
    manifest["content_sha256"] = digest(canonical(manifest))
    for name, content in files.items():
        write(out / name, content)
    save(out / "manifest.json", manifest)
    log(
        "generated",
        output=str(out),
        cached=skipped,
        cells=len(choices),
        duration=round(time.monotonic() - started, 2),
        bytes=len(payload),
        sha256=manifest["files"]["scene.glb"],
        **checked,
    )
    return manifest


def validate_export(folder):
    manifest = read(folder / "manifest.json")
    key = manifest.pop("content_sha256")
    if digest(canonical(manifest)) != key:
        raise Invalid("Manifiesto alterado")
    for filename, checksum in manifest["files"].items():
        if (
            Path(filename).name != filename
            or (folder / filename).is_symlink()
            or sha(folder / filename) != checksum
        ):
            raise Invalid(f"Recurso no verificado {filename}")
    metrics = verify((folder / "scene.glb").read_bytes())
    if metrics != read(folder / "quality.json")["mesh"]:
        raise Invalid("El informe no corresponde a esta malla")
    log("verified-export", digest=key, **metrics)
    return key
