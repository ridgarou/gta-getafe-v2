"""Plan de importación sin editor para las primeras manzanas de Getafe Centro."""

import math
import tempfile
from pathlib import Path

import numpy as np
from shapely import LineString

from Tools.Packaging.package import public_manifest
from WorldBuilder.core import ROOT, Invalid, Region, canonical, digest, read, sha
from WorldBuilder.generate import validate_export
from WorldBuilder.height import Terrain
from WorldBuilder.walk import STEP

from .cells import Source

# Manifiesto interior de Getafe-Mapa.zip. Fijar contenido además de versión y procedencia.
PILOT = "f6aec6b7eede5e7f176fbb0156457abb057e27786ae97a3d60e636c180ecb1e7"
REGION = "getafe-centro"
NOTICE = "THIRD_PARTY_NOTICES.md"


def map_contract(metadata, region):
    public_manifest(metadata)
    if (
        metadata["content_sha256"] != PILOT
        or metadata["epsg"] != region.epsg
        or metadata["origin"] != list(region.origin)
        or metadata["cell_m"] != region.cell
        or metadata["bounds"] != list(region.bounds)
    ):
        raise Invalid("Región distinta del piloto de importación revisado")
    cells = {entry["name"]: entry for entry in metadata["cells"]}
    layout = dict(region.cells())
    if set(cells) != set(layout) or len(cells) != len(metadata["cells"]):
        raise Invalid("Celdas duplicadas, desconocidas o ausentes")
    for name, rect in layout.items():
        cell = cells[name]
        if (
            cell["bounds"] != list(rect.bounds)
            or "ground" not in cell["triangles"]
            or set(cell["triangles"]) - {"buildings", "details", "ground"}
        ):
            raise Invalid(f"Extensión o capas incorrectas en {name}")
    return layout


def pilot_controls(route, heights):
    controls = [{"id": "spawn", "xy_m": route["spawn"][:2]}]
    for key in ("plaza", "madrid", "hospital"):
        stop = next(s for s in route["stops"] if s["id"] == key)
        controls.append({"id": key, "xy_m": stop["xy"]})
    for control in controls:
        control["terrain_z_cm"] = round(100 * heights.at(*control["xy_m"]), 4)
    controls[0]["yaw_deg"] = math.degrees(route["spawn"][2])
    return controls


def contacts(controls):
    for control in controls:
        if "surface_z_cm" not in control or "cost" not in control or not control["cost"]:
            raise Invalid(f"Falta suelo libre bajo el control {control['id']}")
        height = round(control.pop("surface_z_cm"), 4)
        control["delta_cm"] = round(height - control["terrain_z_cm"], 4)
        east, north = control["xy_m"]
        control["feet_cm"] = [round(north * 100, 4), round(east * 100, 4), height]


def cell_mask(costs, bounds, region, controls):
    west, south, east, north = bounds
    x0, _, _, y0 = region.extent.bounds
    row, column = int((y0 - north) / STEP), int((west - x0) / STEP)
    width = int(region.cell / STEP)
    block = costs[row : row + width, column : column + width]
    if block.shape != (width, width) or block.dtype != np.uint8:
        raise Invalid("Dimensiones o formato del campo de paso incorrectos")
    for p in controls:
        x, y = p["xy_m"]
        if west <= x < east and south < y <= north:
            p["cost"] = int(block[math.floor((north - y) / STEP), math.floor((x - west) / STEP)])
    return block.tobytes()


def assemble(folder):
    region = Region.load(REGION)
    metadata = read(folder / "manifest.json")
    layout = map_contract(metadata, region)
    if validate_export(folder) != metadata["content_sha256"]:
        raise Invalid("Se modificó el mapa durante la preparación")
    payload = (folder / "scene.glb").read_bytes()
    if digest(payload) != metadata["files"]["scene.glb"]:
        raise Invalid("La escena cambió tras la verificación")
    source = Source(payload, region)
    index = {entry["name"]: entry for entry in metadata["cells"]}
    if set(source.layers) != {f"{cell}_{layer}" for cell in index for layer in index[cell]["triangles"]}:
        raise Invalid("Las capas del GLB y el manifiesto difieren")
    grid = read(folder / "walk.json")
    if (
        grid["axes"] != ["east", "south"]
        or grid["unit"] != "m"
        or grid["step"] != STEP
        or grid["bounds"] != list(region.extent.bounds)
    ):
        raise Invalid("La rejilla de paso no coincide con la región")
    costs = np.fromfile(folder / "walk.bin", dtype=np.uint8).reshape((grid["height"], grid["width"]))
    height = read(folder / "terrain.json")
    if height["unit"] != "cm":
        raise Invalid("Alturas sin unidad compatible")
    terrain = Terrain(
        region, np.asarray(height["values"]) / 100 + region.origin[2], *height["northWest"], height["step"]
    )
    route = read(ROOT / "Viewer/route.json")
    controls = pilot_controls(route, terrain)
    area = LineString([c["xy_m"] for c in controls]).buffer(25)
    files = {NOTICE: (ROOT / NOTICE).read_bytes()}
    records = []
    for name, rect in layout.items():
        if not area.intersects(rect):
            continue
        glb, record = source.cell(index[name], controls)
        files[name + ".glb"] = glb
        files[name + ".bin"] = cell_mask(costs, rect.bounds, region, controls)
        records.append(record)
    contacts(controls)
    plan = {
        "schema": "getafe.editor-input.1",
        "region": region.id,
        "source_sha256": metadata["content_sha256"],
        "scene_sha256": metadata["files"]["scene.glb"],
        "route_sha256": digest(canonical(route)),
        "origin_m": region.origin,
        "epsg": region.epsg,
        "credits": metadata["credits"],
        "glTF": {"axes": ["east", "up", "-north"], "unit": "m"},
        "unreal": {
            "axes": ["north", "east", "up"],
            "unit": "cm",
            "content_root": "/Game/Generated/GetafeCentro",
        },
        "walk": {
            "rows": "south",
            "columns": "east",
            "step_cm": STEP * 100,
            "side": int(region.cell / STEP),
            "type": "uint8",
            "blocked": 0,
            "engine_collision": False,
        },
        "controls": controls,
        "cells": records,
        "files": {name: digest(data) for name, data in files.items()},
    }
    files["plan.json"] = canonical(plan)
    return files, plan


def compare(target, files):
    if target.is_symlink() or not target.is_dir() or {p.name for p in target.iterdir()} != set(files):
        raise Invalid("Inventario de salida distinto. Se conserva el contenido existente")
    for name, data in files.items():
        path = target / name
        if path.is_symlink() or not path.is_file() or sha(path) != digest(data):
            raise Invalid(f"Diferencia en {name}. No se sobrescribe el trabajo existente")


def materialize(target: Path, files, *, verify_only=False):
    """Generar en directorio nuevo. Un reintento verifica incluso los archivos no gestionados."""
    if verify_only or target.exists() or target.is_symlink():
        compare(target, files)
        return "verified"
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".getafe-") as tmp:
        stage = Path(tmp) / "bundle"
        stage.mkdir()
        for name, data in files.items():
            if Path(name).name != name or name in (".", ".."):
                raise Invalid("Nombre de recurso inseguro")
            (stage / name).write_bytes(data)
        compare(stage, files)
        stage.rename(target)
    return "created"
