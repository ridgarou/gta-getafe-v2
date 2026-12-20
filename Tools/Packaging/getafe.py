"""Verificador e instalador sin dependencias externas de paquetes técnicos de Getafe."""

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

REPO = "ridgarou/gta-getafe-v2"
FORMAT = "getafe-technical-1"
DEFAULT_TAG = "v0.1.0-alpha.3"
PRIOR_TAG = "v0.1.0-alpha.2"
LIMIT = 2**31 - 1
HASH = re.compile(r"[a-f0-9]{64}")
TAG = re.compile(r"v\d+\.\d+\.\d+(?:-(?:alpha|beta|rc)\.\d+)?")
META = {"INSTRUCCIONES.md", "CHANGELOG.md", "THIRD_PARTY_NOTICES.md", "Calidad.json", "getafe.py"}
PACKAGES = {
    "visor": "Getafe-Centro.html",
    "mapa": "Getafe-Mapa.zip",
    "fuentes": "Getafe-Fuentes.zip",
    "vistas": "Getafe-Vistas.zip",
}
BASE = META | {PACKAGES[k] for k in ("visor", "mapa", "fuentes")}
LEGACY_TAG = "v0.1.0-alpha.1"
LEGACY_EXTRA = {"Getafe-Vistas.zip", "Getafe-Centro.png"}


def previews(frames):
    return {
        f"{landmark}-{label}.png": f"{folder}/{frame}.png"
        for landmark, frame in frames.items()
        for label, folder in (("antes", "Antes"), ("ahora", "Blender"))
    }


PRIOR_PREVIEWS = previews({"Hospitalillo": "portada", "Calle-Madrid": "eje", "Ayuntamiento": "soportales"})
PREVIEWS = PRIOR_PREVIEWS | previews({"Teatro": "acceso-teatro", "Getafe-Central": "estacion"})
PRIOR_EXTRA = LEGACY_EXTRA | set(PRIOR_PREVIEWS)
EXTRA = LEGACY_EXTRA | set(PREVIEWS)
NOTICE = {"THIRD_PARTY_NOTICES.md", "three-MIT.txt"}
REGION_FILES = {
    "graph.json",
    "landmarks.json",
    "map.json",
    "osm-derived.json",
    "quality.json",
    "scene.glb",
    "streets.json",
    "terrain.json",
    "walk.bin",
    "walk.json",
}
SCENES = {
    "overview",
    "centro",
    "plaza",
    "casa-consistorial",
    "magdalena",
    "hospitalillo",
    "garcia-lorca",
    "calle",
}
LEGACY_SHOTS = {"aerea", "plaza", "catedral", "ruta", "mapa", "pausa"}
PRIOR_SHOTS = LEGACY_SHOTS | {"madrid", "hospitalillo", "teatro"}
SHOTS = PRIOR_SHOTS | {"estacion"}
PRIOR_PAIRS = {"portada", "esquina", "lateral", "cruce", "eje", "hacia-plaza", "soportales", "jardines"}
PAIRS = PRIOR_PAIRS | {"acceso-teatro", "auditorio", "cultura", "estacion"}
VIEW_DOCS = NOTICE | {"VISTAS.md", "evidencia.json"}
LEGACY_VIEWS = (
    VIEW_DOCS
    | {"Antes/hospitalillo.png", "Antes/garcia-lorca.png"}
    | {"Blender/" + key + ".png" for key in SCENES}
    | {"Visor/" + prefix + key + ".png" for key in LEGACY_SHOTS for prefix in ("", "mobile-")}
)


def view_members(pairs, shots):
    return (
        VIEW_DOCS
        | {"Comparar.html"}
        | {f"{folder}/{key}.png" for key in pairs for folder in ("Antes", "Blender")}
        | {f"Visor/{prefix}{key}.png" for key in shots for prefix in ("", "mobile-")}
    )


PRIOR_VIEWS = view_members(PRIOR_PAIRS, PRIOR_SHOTS)
ZIP_MEMBERS = {
    "Getafe-Mapa.zip": NOTICE | {"PILOT.md", "manifest.json"} | REGION_FILES,
    "Getafe-Fuentes.zip": NOTICE | {"PILOT.md", "osm.json", "mdt.tif", "getafe-centro.lock.json"},
    "Getafe-Vistas.zip": view_members(PAIRS, SHOTS),
}
HOSTS = {
    "github.com",
    "api.github.com",
    "release-assets.githubusercontent.com",
    "objects.githubusercontent.com",
}
HEADERS = {"User-Agent": "Getafe-Tech-Installer/1", "Accept-Encoding": "identity"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def approved_members(name, tag):
    if name == PACKAGES["vistas"]:
        if tag == LEGACY_TAG:
            return LEGACY_VIEWS
        if tag == PRIOR_TAG:
            return PRIOR_VIEWS
    return ZIP_MEMBERS.get(name, set())


def validate_manifest(m, tag):
    require(TAG.fullmatch(tag) and m["version"] == tag, "Versión solicitada incompatible")
    require(
        m["repository"] == REPO
        and m["format"] == FORMAT
        and m["region"] == "getafe-centro"
        and m["type"] == "technical"
        and m["unreal"] is None,
        "Formato o plataforma no compatibles",
    )
    require(re.fullmatch(r"[a-f0-9]{40}", m["commit"]), "Falta SHA del commit")
    require(HASH.fullmatch(m["region_sha256"]), "Falta hash de región")
    assets = m["files"]
    extras = {LEGACY_TAG: LEGACY_EXTRA, PRIOR_TAG: PRIOR_EXTRA}.get(tag, EXTRA)
    require(
        isinstance(assets, dict) and set(assets) in (BASE, BASE | extras),
        "Inventario de distribución incorrecto",
    )
    for name, row in assets.items():
        require(
            type(row["bytes"]) is int and 0 < row["bytes"] <= LIMIT and HASH.fullmatch(row["sha256"]),
            f"Hash o tamaño inválido en {name}",
        )
        expected = approved_members(name, tag)
        require(set(row.get("members", {})) == expected, f"Contenido no autorizado en {name}")
        for checksum in row.get("members", {}).values():
            require(HASH.fullmatch(checksum), "Hash interno incorrecto")
    return assets


def verify_zip(path, row, out=None, *, tag=DEFAULT_TAG):
    approved = approved_members(path.name, tag)
    require(approved, "Archivo no admitido")
    digests = row["members"]
    require(set(digests) == approved, "Inventario interno inválido")
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(
            len(names) == len(approved) and set(names) == approved,
            "Entradas repetidas o inesperadas en ZIP",
        )
        require(sum(i.file_size for i in z.infolist()) <= LIMIT, "ZIP expandido mayor del límite")
        for i in z.infolist():
            require(
                not (i.flag_bits & 1) and not stat.S_ISLNK(i.external_attr >> 16), "Entrada ZIP insegura"
            )
            require(i.compress_type in (zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED), "Compresión no admitida")
            h = hashlib.sha256()
            with z.open(i) as source:
                target = None
                if out:
                    dest = out / i.filename
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    target = dest.open("xb")
                try:
                    for part in iter(lambda: source.read(1024**2), b""):
                        h.update(part)
                        if target:
                            target.write(part)
                finally:
                    if target:
                        target.close()
            require(h.hexdigest() == digests[i.filename], f"Fallo de integridad interna en {i.filename}")


def check_asset(path, row, *, tag=DEFAULT_TAG):
    require(
        not path.is_symlink()
        and path.is_file()
        and path.stat().st_size == row["bytes"]
        and sha(path) == row["sha256"],
        "Incompleto o alterado: " + path.name,
    )
    if path.name in ZIP_MEMBERS:
        verify_zip(path, row, tag=tag)


def inspect_dir(folder, tag=DEFAULT_TAG, expected=None, partial=None):
    path = folder / "manifest.json"
    require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= 512000, "Manifiesto no válido"
    )
    if expected:
        require(sha(path) == expected, "No coincide el hash externo del manifiesto")
    manifest = json.loads(path.read_bytes())
    assets = validate_manifest(manifest, tag)
    hashes = {k: row["sha256"] for k, row in assets.items()}
    hashes["manifest.json"] = sha(path)
    sums = folder / "SHA256SUMS.txt"
    require(not sums.is_symlink() and sums.is_file() and sums.stat().st_size < 16384, "Faltan sumas")
    required = "".join(f"{h}  {n}\n" for n, h in sorted(hashes.items()))
    require(sums.read_bytes() == required.encode(), "Manifiesto y SHA256SUMS no corresponden")
    chosen = set(assets) if partial is None else set(partial)
    require(chosen <= set(assets), "Selección no disponible")
    for key in chosen:
        check_asset(folder / key, assets[key], tag=tag)
    return manifest


def allowed(url):
    p = urllib.parse.urlsplit(url)
    return p.scheme == "https" and p.netloc in HOSTS


class GitHubOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        require(allowed(newurl), "Redirección fuera de los servidores oficiales")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(url):
    require(allowed(url), "Origen no permitido")
    return urllib.request.build_opener(GitHubOnly).open(
        urllib.request.Request(url, headers=HEADERS), timeout=90
    )


def acquire(url, path, size, checksum=None):
    require(not path.is_symlink() and not path.parent.is_symlink(), "Ruta de descarga insegura")
    if checksum and path.is_file() and path.stat().st_size == size and sha(path) == checksum:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as t:
        temp = Path(t.name)
        try:
            with request(url) as response:
                require(response.status == 200, "Respuesta incompleta")
                for block in iter(lambda: response.read(1024**2), b""):
                    require(t.tell() + len(block) <= size, "Respuesta demasiado grande")
                    t.write(block)
                require(t.tell() > 0, "Respuesta vacía")
            t.close()
            if checksum:
                require(temp.stat().st_size == size and sha(temp) == checksum, "Descarga corrupta")
            os.replace(temp, path)
        finally:
            t.close()
            temp.unlink(missing_ok=True)


def select(assets, names):
    if "todo" in names:
        return set(assets)
    picked = {PACKAGES[n] for n in names}
    require(picked <= set(assets), "El paquete no se publicó en esta versión")
    return picked | {"THIRD_PARTY_NOTICES.md", "INSTRUCCIONES.md"}


def download(folder, tag, names, expected):
    require(TAG.fullmatch(tag), "Etiqueta no admitida")
    folder.mkdir(parents=True, exist_ok=True)
    require(not folder.is_symlink(), "Directorio de descargas no seguro")
    marker = folder / ".getafe-cache"
    require(not marker.is_symlink(), "Marcador no seguro")
    if marker.is_file():
        require(marker.read_text(encoding="utf-8") == tag, "Utiliza una caché distinta por versión")
    else:
        require(not any(folder.iterdir()), "Elige una carpeta vacía para la descarga")
        with marker.open("x", encoding="utf-8") as f:
            f.write(tag)
    base = f"https://github.com/{REPO}/releases/download/{tag}/"
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        meta = Path(temp)
        for filename, limit in (("manifest.json", 512000), ("SHA256SUMS.txt", 16384)):
            acquire(base + filename, meta / filename, limit)
        manifest = inspect_dir(meta, tag, expected, [])
        assets = manifest["files"]
        chosen = select(assets, names)
        for filename in ("manifest.json", "SHA256SUMS.txt"):
            dest = folder / filename
            require(not dest.is_symlink(), "Entrada de caché no válida")
            os.replace(meta / filename, dest)
    for name in sorted(chosen):
        acquire(base + name, folder / name, assets[name]["bytes"], assets[name]["sha256"])
    return inspect_dir(folder, tag, expected, chosen), chosen


def install(folder, target, manifest, chosen):
    version = manifest["version"]
    assets = validate_manifest(manifest, version)
    require(set(chosen) <= set(assets), "Contenido de instalación no permitido")
    destination = target / version
    require(not target.is_symlink() and not destination.is_symlink(), "Ruta de instalación insegura")
    destination.mkdir(parents=True, exist_ok=True)
    for name in sorted(chosen):
        row = assets[name]
        src = folder / name
        check_asset(src, row, tag=version)
        final = destination / (Path(name).stem if name in ZIP_MEMBERS else name)
        require(not final.is_symlink(), "Destino inseguro")
        if final.exists():
            if name in ZIP_MEMBERS:
                require(
                    final.is_dir()
                    and all(not item.is_symlink() for item in final.rglob("*"))
                    and {p.relative_to(final).as_posix() for p in final.rglob("*") if p.is_file()}
                    == set(row["members"])
                    and all(sha(final / k) == v for k, v in row["members"].items()),
                    f"Instalación alterada. Conservarla y usar un destino nuevo: {name}",
                )
            else:
                check_asset(final, row, tag=version)
            continue
        with tempfile.TemporaryDirectory(dir=destination) as tmp:
            stage = Path(tmp) / name
            if name in ZIP_MEMBERS:
                stage.mkdir()
                verify_zip(src, row, stage, tag=version)
            else:
                shutil.copyfile(src, stage)
                check_asset(stage, row, tag=version)
            require(
                not final.exists() and not final.is_symlink(), "El destino cambió mientras se instalaba"
            )
            stage.rename(final)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("list", "fetch", "verify", "install"))
    parser.add_argument("--version", default=DEFAULT_TAG)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--target", type=Path, default=Path("Getafe"))
    parser.add_argument("--packages", nargs="+", choices=[*PACKAGES, "todo"], default=["todo"])
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args()
    tag = args.version
    expected = args.manifest_sha256
    try:
        require(TAG.fullmatch(tag), "Versión inválida")
        if args.dir is None:
            args.dir = Path("Descargas-Getafe") / tag
        if expected:
            require(HASH.fullmatch(expected), "Hash de manifiesto inválido")
        if args.action == "list":
            with request(f"https://api.github.com/repos/{REPO}/releases?per_page=20") as response:
                for r in json.loads(response.read(2_000_000)):
                    if not r["draft"] and TAG.fullmatch(r["tag_name"]):
                        print(r["tag_name"], r["html_url"])
            return
        if args.action == "fetch":
            manifest, chosen = download(args.dir, tag, args.packages, expected)
        else:
            manifest = inspect_dir(args.dir, tag, expected, [])
            chosen = select(manifest["files"], args.packages)
            if args.action == "install":
                print(install(args.dir, args.target, manifest, chosen))
            else:
                inspect_dir(args.dir, tag, expected, chosen)
        print(json.dumps({"verified": sorted(chosen), "version": tag, "commit": manifest["commit"]}))
    except (OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Getafe: {exc}\n")


if __name__ == "__main__":
    main()
