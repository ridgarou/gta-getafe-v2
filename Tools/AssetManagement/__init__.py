"""Validación de derechos, dependencias e integridad de recursos de la región."""

import re
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

from WorldBuilder import VERSION, acquire
from WorldBuilder.core import ROOT, Invalid, Region, digest, read, save, sha, write

MODES = {"original", "redistributable", "compiled-only", "individual", "account", "prohibited"}
ALLOWED = {"original", "redistributable"}
PUBLIC = {
    "comercios-centro": ("Assets/Original/comercios.json", "LicenseRef-Project"),
    "osm-centro": ("sources/getafe-centro/osm.json", "ODbL-1.0"),
    "mdt05-centro": ("sources/getafe-centro/mdt.tif", "CC-BY-4.0"),
    "hitos-centro": ("Assets/Original/getafe-centro.json", "LicenseRef-Project"),
    "postales-centro": ("Viewer/route.json", "LicenseRef-Project"),
    "three-notice": ("Assets/Licenses/three-MIT.txt", "MIT"),
}
CATALOG = ROOT / "Assets/Manifests/getafe-centro.json"
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
HEX = re.compile(r"[0-9a-f]{64}")
VERSION_ID = re.compile(r"[0-9]+(?:\.[0-9]+)+(?:-[a-z]+\.\d+)?")


def safe_path(root: Path, rel: str):
    if not isinstance(rel, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_./-]*", rel):
        raise Invalid("Ruta de recurso no admitida")
    key = PurePosixPath(rel)
    if ".." in key.parts or key.as_posix() != rel or any(p.endswith(".") for p in key.parts):
        raise Invalid("Ruta no canónica")
    p = root
    for part in key.parts:
        p = p / part
        if p.is_symlink():
            raise Invalid("Recurso con enlace simbólico")
    if not p.resolve().is_relative_to(root.resolve()):
        raise Invalid("Recurso fuera de la raíz")
    return p


def check_graph(rows):
    by_id = {}
    paths = set()
    for a in rows:
        key = a["id"]
        path = a["path"]
        if not ID.fullmatch(key) or key in by_id or path.casefold() in paths:
            raise Invalid("ID o ruta de recurso duplicados o inseguros")
        if not HEX.fullmatch(a["sha256"]) or not VERSION_ID.fullmatch(a["version"]):
            raise Invalid(f"Hash o versión inválidos en {key}")
        if a["mode"] not in MODES or not a["license"].strip() or not isinstance(a["requires"], list):
            raise Invalid(f"Falta política de uso en {key}")
        url = urlparse(a["origin"])
        if url.scheme != "https" or not url.hostname or url.username or url.password or url.port:
            raise Invalid("Procedencia no admisible")
        safe_path(ROOT, path)
        paths.add(path.casefold())
        by_id[key] = a
    ordered = {}
    stack = set()

    def visit(name):
        if name in ordered:
            return
        if name not in by_id or name in stack:
            raise Invalid(f"Dependencia ausente o cíclica en {name}")
        stack.add(name)
        for requirement in by_id[name]["requires"]:
            visit(requirement)
        stack.remove(name)
        ordered[name] = by_id[name]

    for name in by_id:
        visit(name)
    return list(ordered.values())


def require_public(row):
    contract = PUBLIC.get(row["id"])
    if row["mode"] not in ALLOWED or contract != (row["path"], row["license"]):
        raise Invalid(f"Recurso sin autorización de distribución independiente: {row['id']}")
    if (row["mode"] == "original") != (row["license"] == "LicenseRef-Project"):
        raise Invalid("La autoría y la licencia no coinciden")


def catalogue():
    data = read(CATALOG)
    if data["schema"] != 1 or data["generator"] != VERSION or data["region"] != "getafe-centro":
        raise Invalid("Versión de catálogo o generador incompatible")
    ordered = check_graph(data["assets"])
    if {a["id"] for a in ordered} != PUBLIC.keys():
        raise Invalid("Inventario público diferente del aprobado")
    region = Region.load(data["region"])
    lock = read(region.lock)
    for row in ordered:
        require_public(row)
        if row["path"].startswith("sources/"):
            name = PurePosixPath(row["path"]).name
            if row["sha256"] != lock["sha256"][name] or row["origin"] != acquire.sources(region)[name]:
                raise Invalid("No coincide el origen o la versión de la cartografía")
    return ordered


def verify(work, *, local_only=False):
    inventory = {}
    for row in catalogue():
        external = row["path"].startswith("sources/")
        if external and local_only:
            continue
        p = safe_path(work if external else ROOT, row["path"])
        if not p.is_file() or sha(p) != row["sha256"]:
            raise Invalid(f"Recurso ausente o modificado: {row['id']}")
        inventory[row["id"]] = p
    refs = read(ROOT / "WorldData/references/centro.json")
    ids = set()
    for ref in refs:
        if (
            not all(ref.get(k) for k in ("author", "license", "url", "use", "date", "checked", "notes"))
            or ref["id"] in ids
        ):
            raise Invalid("Procedencia visual incompleta o ID duplicado")
        if not ref["url"].startswith("https://commons.wikimedia.org/wiki/File:"):
            raise Invalid("Revisar el proveedor de referencias antes de incorporarlo")
        ids.add(ref["id"])
    area = read(inventory["hitos-centro"])
    models = area["models"]
    recipes = [*models.values(), *area.get("frontages", {}).values()]
    recipes.extend(area[k] for k in ("plaza", "promenade") if k in area)
    names = {f["id"] for f in models.values()}
    if len(names) != len(models) or any(
        not f.get("references") or not set(f["references"]) <= ids for f in recipes
    ):
        raise Invalid("Receta sin referencia o con identificador duplicado")
    return inventory


def install(work):
    files = verify(work)
    installed = {}
    for a in catalogue():
        source = files[a["id"]]
        relative = "/".join(["installed", a["id"], a["version"], source.name])
        destination = safe_path(work, relative)
        blob = source.read_bytes()
        if digest(blob) != a["sha256"]:
            raise Invalid("El recurso cambió durante la instalación")
        write(destination, blob)
        if sha(destination) != a["sha256"]:
            raise Invalid("La instalación no conserva el hash")
        installed[a["id"]] = {"path": relative, "sha256": a["sha256"], "license": a["license"]}
    save(safe_path(work, "installed/active.json"), {"generator": VERSION, "assets": installed})
    return installed
