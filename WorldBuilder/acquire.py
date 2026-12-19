"""Fuentes de red de lista cerrada. La escena no depende de la red."""

import datetime as dt
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .core import IGN_CREDIT, OSM_CREDIT, Invalid, canonical, digest, log, read, save, sha, write
from .height import Terrain

USER_AGENT = "GetafeWorldBuilder/0.1 (https://github.com/ridgarou/gta-getafe-v2)"
OVERPASS = "https://overpass-api.de/api/interpreter"
WCS = "https://servicios.idee.es/wcs-inspire/mdt"
WAY = "building|building:part|highway|landuse|leisure|natural|amenity|shop|tourism|historic|place|area:highway|railway|waterway|man_made|barrier"
NODE = "highway|natural|amenity|shop|tourism|historic|place|man_made|railway|leisure|barrier"
ALLOWED = set(WAY.split("|")) | {
    "name",
    "surface",
    "area",
    "building:levels",
    "building:min_level",
    "building:material",
    "building:colour",
    "roof:shape",
    "roof:height",
    "roof:colour",
    "height",
    "min_height",
    "type",
    "width",
    "lanes",
    "lanes:forward",
    "lanes:backward",
    "bicycle",
    "oneway",
    "foot",
    "access",
    "motor_vehicle",
    "vehicle",
    "motorcar",
    "maxspeed",
    "junction",
    "sidewalk",
    "crossing",
    "crossing:markings",
    "layer",
    "bridge",
    "tunnel",
    "service",
    "direction",
    "cycleway",
    "parking",
    "smoothness",
    "lit",
    "species",
}


def overpass(region):
    bbox = region.query_bbox
    return f"""[out:json][timeout:90][date:"{region.osm_date}"];
(
 way[~"^({WAY})$"~"."]({bbox});
 rel[type=multipolygon]({bbox});
 node[~"^({NODE})$"~"."]({bbox});
);
(._;>;);
out body qt;
"""


def sources(region):
    a, b, c, d = region.bounds
    return {
        "osm.json": OVERPASS + "?" + urllib.parse.urlencode({"data": overpass(region)}),
        "mdt.tif": f"{WCS}?service=WCS&version=2.0.1&request=GetCoverage&coverageId={region.dtm}"
        f"&subset=x({a - 20},{c + 20})&subset=y({b - 20},{d + 20})&format=image/tiff",
    }


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise Invalid("Se rechazó una redirección inesperada del proveedor")


def fetch(url, limit=50_000_000):
    """Un único reintento para puertas de enlace caídas. La consulta y el proveedor se conservan."""
    opener = urllib.request.build_opener(NoRedirect)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        response = opener.open(request, timeout=140)
    except urllib.error.HTTPError as error:
        if error.code not in (502, 503, 504) or error.headers.get("Retry-After"):
            raise
        error.close()
        if url.startswith(OVERPASS + "?"):
            request = urllib.request.Request(
                OVERPASS,
                data=urllib.parse.urlsplit(url).query.encode("ascii"),
                headers={"User-Agent": USER_AGENT, "Content-Type": "application/x-www-form-urlencoded"},
            )
        log(
            "provider-retry",
            host=urllib.parse.urlsplit(url).hostname,
            status=error.code,
            method=request.get_method(),
            delay=15,
        )
        time.sleep(15)
        response = opener.open(request, timeout=140)
    with response:
        data = response.read(limit + 1)
        if response.status != 200 or not data or len(data) > limit:
            raise Invalid("Respuesta vacía, parcial o demasiado grande")
        return data


def clean_osm(raw):
    obj = json.loads(raw)
    if not isinstance(obj, dict) or obj.get("remark") or not obj.get("elements"):
        raise Invalid("Respuesta Overpass vacía o parcial")
    elements = {}
    for e in obj["elements"]:
        kind, ident = e["type"], e["id"]
        if kind not in {"way", "node", "relation"} or type(ident) is not int or ident <= 0:
            raise Invalid("Tipo o identificador OSM inválido")
        row = {"id": ident, "type": kind}
        if kind == "node":
            lon, lat = e["lon"], e["lat"]
            if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                raise Invalid("Longitud o latitud fuera de rango")
            row.update(lon=lon, lat=lat)
        elif kind == "way":
            if not all(type(n) is int and n > 0 for n in e["nodes"]):
                raise Invalid("Referencias de vía no válidas")
            row["nodes"] = e["nodes"]
        else:
            row["members"] = [{k: m[k] for k in ("ref", "role", "type")} for m in e["members"]]
        tags = {
            k: v
            for k, v in e.get("tags", {}).items()
            if k in ALLOWED and isinstance(v, str) and len(v) < 256
        }
        if tags:
            row["tags"] = tags
        key = (kind, ident)
        if key in elements and elements[key] != row:
            raise Invalid(f"Versiones incompatibles del mismo objeto {key}")
        elements[key] = row
    return {"attribution": OSM_CREDIT, "elements": [elements[k] for k in sorted(elements)]}


def cache(region, work, offline=False, local: Path | None = None, refresh=False):
    """No se promueve ninguna descarga sin validar. Los cambios de proveedor exigen revisión."""
    folder = work / "sources" / region.id
    urls = sources(region)
    expected = read(region.lock) if region.lock.exists() else None
    if not expected and not refresh:
        raise Invalid("Falta el manifiesto. Use download --candidate y revíselo antes de promoverlo")
    if expected and not refresh and expected["urls"] != urls:
        raise Invalid("La consulta ha cambiado. Verifique la región y prepare un nuevo manifiesto")
    if refresh:
        folder = work / "candidates" / region.id
    obtained = {}
    hashes = {}
    for name, url in urls.items():
        path = folder / name
        if local:
            path = local / name
        if path.is_file() and (local or not refresh):
            if path.stat().st_size > 50_000_000:
                raise Invalid("Entrada demasiado grande")
            data = path.read_bytes()
        elif offline or local:
            raise Invalid(f"No se encontró {path}. Ejecute download o indique --sources")
        else:
            log("download", source=name)
            data = fetch(url)
        hashes[name] = digest(data)
        if name == "osm.json":
            data = canonical(clean_osm(data)) + b"\n"
        else:
            Terrain.load(region, data)
        obtained[name] = data
    actual = {k: digest(v) for k, v in obtained.items()}
    if not refresh and actual != expected["sha256"]:
        raise Invalid("SHA-256 incorrecto. Revise las fuentes, no sustituya la versión fijada sin cotejo")
    for name, data in obtained.items():
        write(folder / name, data)
    if refresh:
        save(
            folder / "candidate.json",
            {
                "region": region.id,
                "retrieved": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
                "osm_snapshot": region.osm_date,
                "urls": urls,
                "attribution": [OSM_CREDIT, IGN_CREDIT],
                "sha256": actual,
                "original_sha256": hashes,
            },
        )
    log("verified" if not refresh else "candidate", folder=str(folder), sha256=actual)
    return folder


def inputs(region, work):
    folder = work / "sources" / region.id
    lock = read(region.lock)
    if lock["region"] != region.id or lock["urls"] != sources(region):
        raise Invalid("Las fuentes y la configuración no coinciden")
    for name in sources(region):
        if sha(folder / name) != lock["sha256"][name]:
            raise Invalid(f"El archivo {name} no coincide con su SHA-256")
    return read(folder / "osm.json")["elements"], Terrain.load(region, (folder / "mdt.tif").read_bytes())
