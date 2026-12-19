"""Contraste local opcional de partes edificadas INSPIRE BU. No exporta parcelas ni identificadores."""

import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh
from shapely import Polygon

from .acquire import fetch
from .core import DATA, Invalid, digest, log, read, sha, write
from .geo import pieces, polygonal


def source(region):
    params = read(DATA / "manifests" / f"{region.id}.cadastre.json")
    code, name = params["municipality"], params["slug"]
    if (
        not re.fullmatch(r"[0-9]{5}", code)
        or not re.fullmatch(r"[A-Z0-9_-]+", name)
        or params["region"] != region.id
    ):
        raise Invalid("Metadatos catastrales incorrectos")
    url = f"https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/{code[:2]}/{code}-{name}/A.ES.SDGC.BU.{code}.zip"
    return params, url


def acquire(region, work, local=None, offline=False):
    params, url = source(region)
    dest = work / "private" / f"{region.id}-bu.zip"
    if local or dest.is_file():
        f = Path(local) if local else dest
        if not f.is_file() or f.stat().st_size > 100_000_000 or sha(f) != params["sha256"]:
            raise Invalid("El ZIP catastral no corresponde a la edición fijada")
        if f != dest:
            write(dest, f.read_bytes())
    elif offline:
        raise Invalid("Falta la descarga opcional INSPIRE BU para la comprobación local")
    else:
        data = fetch(url, 100_000_000)
        if digest(data) != params["sha256"]:
            raise Invalid("Nueva edición catastral o descarga incompleta. Revisar la ficha y su licencia")
        write(dest, data)
    log("cadastre", edition=params["updated"], sha256=sha(dest), use="local")
    return dest


def ring(node, region):
    text = node.findtext(".//{*}posList", "")
    raw = [float(v) for v in text.split()]
    if len(raw) < 8 or len(raw) % 2 or len(raw) > 100_000 or not np.isfinite(raw).all():
        raise Invalid("Anillo GML inválido")
    return [(x - region.origin[0], y - region.origin[1]) for x, y in zip(raw[::2], raw[1::2], strict=True)]


def parts(region, path):
    params, _ = source(region)
    if sha(path) != params["sha256"]:
        raise Invalid("SHA-256 catastral no autorizado")
    name = f"A.ES.SDGC.BU.{params['municipality']}.buildingpart.gml"
    with zipfile.ZipFile(path) as archive:
        rec = archive.getinfo(name)
        if rec.file_size > 450_000_000 or rec.file_size > 200 * rec.compress_size:
            raise Invalid("GML catastral excede el presupuesto de lectura")
        with archive.open(rec) as stream:
            yield from parse_parts(region, stream)


def parse_parts(region, stream):
    """El punto de entrada público solo abre el miembro conocido de un ZIP con hash verificado."""
    a, b, c, d = region.extent.bounds
    stats = Counter()
    for _, feature in ET.iterparse(stream, events=("end",)):
        if not feature.tag.endswith("}featureMember"):
            continue
        levels = int(feature.findtext(".//{*}numberOfFloorsAboveGround", "0") or "0")
        if 1 <= levels <= 70:
            for surface in feature.findall(".//{*}Surface"):
                if surface.get("srsName") != "urn:ogc:def:crs:EPSG::25830":
                    raise Invalid("El GML de Catastro no está en ETRS89 / UTM 30N")
                for patch in surface.findall(".//{*}PolygonPatch"):
                    outer = ring(patch.find("{*}exterior"), region)
                    xs, ys = zip(*outer, strict=True)
                    if max(xs) < a or min(xs) > c or max(ys) < b or min(ys) > d:
                        continue
                    holes = [ring(h, region) for h in patch.findall("{*}interior")]
                    geom = polygonal(Polygon(outer, holes), stats)
                    for poly in pieces(geom.intersection(region.extent)):
                        if poly.area > 0.2:
                            yield poly, levels
        feature.clear()


def compare(world, parts_list):
    """Control de solape de áreas y plantas sin trasladar la base catastral a OSM."""
    if not parts_list:
        raise Invalid("No hay partes edificadas sobre rasante en la región")
    shapes, levels = zip(*parts_list, strict=True)
    tree = sh.STRtree(shapes)
    matches = {}
    overlaps = []
    errors = []
    for f in world.of("building"):
        hits = Counter()
        for i in tree.query(f.shape, predicate="intersects"):
            intersection = sh.intersection(f.shape, shapes[i])
            if intersection.area > 0.05:
                hits[levels[i]] += intersection.area
        ratio = min(1.0, sum(hits.values()) / f.shape.area)
        overlaps.append(ratio)
        if ratio < 0.7:
            continue
        dominant = max(hits, key=hits.get)
        if f.attrs["height_source"] == "osm:levels":
            errors.append(abs(f.attrs["levels"] - dominant))
        matches[f.id] = {
            "coverage": round(ratio, 3),
            "mode": dominant,
            "floors_by_area": {str(k): round(v, 1) for k, v in sorted(hits.items())},
        }
    report = {
        "buildings": len(overlaps),
        "above_ground_parts": len(shapes),
        "matched_70pct": len(matches),
        "median_coverage": round(float(np.median(overlaps)), 4) if overlaps else None,
        "level_sample": len(errors),
        "same_dominant_level": errors.count(0),
        "mae_floors": round(float(np.mean(errors)), 3) if errors else None,
        "mode_histogram": dict(Counter(v["mode"] for v in matches.values())),
    }
    return report, matches
