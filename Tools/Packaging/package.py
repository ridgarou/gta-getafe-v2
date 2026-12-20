"""Construye ZIP de fecha fija y contrasta datos, visor y pruebas antes de promoverlos."""

import base64
import gzip
import io
import json
import platform
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

from Tools.AssetManagement import safe_path, verify
from Tools.Packaging.gallery import comparison_gallery
from Tools.Packaging.getafe import (
    BASE,
    EXTRA,
    FORMAT,
    LEGACY_TAG,
    LEGACY_VIEWS,
    LIMIT,
    PREVIEWS,
    REGION_FILES,
    REPO,
    ZIP_MEMBERS,
    inspect_dir,
    require,
    sha,
)
from WorldBuilder import VERSION
from WorldBuilder.core import ROOT, canonical, digest, read, save, write
from WorldBuilder.generate import code_fingerprint, validate_export

TAG = "v" + VERSION
REGION = "getafe-centro"
EMBED = {"scene.glb", "map.json", "walk.bin", "walk.json", "terrain.json", "landmarks.json"}


def shell(*cmd):
    return subprocess.check_output(cmd, cwd=ROOT, text=True, timeout=120).strip()


def public_manifest(manifest):
    require(
        manifest["id"] == REGION
        and manifest["scope"] == "region"
        and manifest["distribution"] == "technical",
        "Se requiere una región pública completa",
    )
    require(
        manifest["generator"] == VERSION and manifest["code"] == code_fingerprint(),
        "La escena fue generada con una versión o receta distinta",
    )
    require(set(manifest["files"]) == REGION_FILES, "Faltan salidas o existen ficheros sin revisar")
    require(
        manifest["generation"] == "complete" and manifest["validation"] == "mesh-checked",
        "El modelo no pasó la revisión estructural",
    )
    lock = read(ROOT / "WorldData/manifests/getafe-centro.lock.json")
    require(
        manifest["sources"] == lock["sha256"] and manifest["credits"] == lock["attribution"],
        "Entradas o créditos diferentes a la versión revisada",
    )


def validate_html(path, model):
    source = path.read_bytes()
    require(
        b"default-src 'none'" in source
        and b"script-src 'unsafe-inline'" in source
        and b"unsafe-eval" not in source
        and b"<!--BUNDLE-->" not in source,
        "Falla la política local del visor",
    )
    license = (ROOT / "Assets/Licenses/three-MIT.txt").read_text(encoding="utf-8")
    require(
        license.replace("&", "&amp;").replace("<", "&lt;").encode() in source, "Falta aviso de Three.js"
    )
    found = set()
    pattern = rb'<script type="application/octet-stream" id="([^"]+)" data-sha="([a-f0-9]{64})">([A-Za-z0-9+/=]+)</script>'
    for match in re.finditer(pattern, source):
        name = match[1].decode()
        require(name in EMBED and name not in found, "Recurso incrustado no previsto")
        checksum = match[2].decode()
        with gzip.GzipFile(fileobj=io.BytesIO(base64.b64decode(match[3], validate=True))) as f:
            blob = f.read(130_000_001)
        require(
            len(blob) <= 130_000_000 and digest(blob) == checksum == model["files"][name],
            f"El HTML no corresponde al modelo en {name}",
        )
        found.add(name)
    require(found == EMBED, "Visor incompleto")


def make_zip(path, entries):
    require(set(entries) == ZIP_MEMBERS[path.name], "Lista de archivos no autorizada para " + path.name)
    hashes = {}
    with zipfile.ZipFile(
        path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=7, allowZip64=False
    ) as archive:
        for name, value in sorted(entries.items()):
            if isinstance(value, Path):
                require(
                    value.is_file() and not value.is_symlink() and value.stat().st_size <= LIMIT,
                    "Archivo de origen no válido",
                )
                value = value.read_bytes()
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            method = zipfile.ZIP_STORED if name.endswith(".png") else zipfile.ZIP_DEFLATED
            archive.writestr(info, value, compress_type=method, compresslevel=7)
            hashes[name] = digest(value)
    return hashes


def collect_gallery(model, viewer, notices):
    report = ROOT / "Docs/Mapping/FidelityReports"
    record = read(report / "v0.1.0-alpha.1.json")
    require(
        model["files"]["scene.glb"] == record["glb"] and sha(viewer) == record["html"],
        "La galería pertenece a otro modelo o visor",
    )
    data = {
        **notices,
        "VISTAS.md": ROOT / "Docs/Mapping/FidelityReports/CENTRO.md",
        "evidencia.json": canonical(record) + b"\n",
    }
    require(
        record["version"] == LEGACY_TAG and len(record["browser"]) == 2, "Falta el historial de capturas"
    )
    require(record["credits"] == model["credits"], "La galería requiere los mismos créditos")
    expected_views = LEGACY_VIEWS - data.keys()
    require(set(record["images"]) == expected_views, "Inventario de vistas diferente al revisado")
    for mobile, proof in enumerate(record["browser"]):
        require(
            proof["full_test"]
            and proof["offline"]
            and not proof["page_errors"]
            and not proof["network_requests"]
            and proof["html"] == record["html"]
            and proof["mobile_emulation"] is bool(mobile),
            "Falta evidencia del visor",
        )
    for name in sorted(expected_views):
        group, leaf = name.split("/")
        p = safe_path(report, "Centro/" + name)
        require(sha(p) == record["images"][name], "Cambio en vista revisada " + name)
        with Image.open(p) as picture:
            expected = (
                (390, 844)
                if leaf.startswith("mobile-")
                else (1366, 768)
                if group == "Visor"
                else (1600, 900)
            )
            require(picture.format == "PNG" and picture.size == expected, "Formato de vista distinto")
            picture.verify()
        data[name] = p
    return data


def prepare(work, stage, commit, with_gallery):
    files = verify(work)
    region = safe_path(work, "output/" + REGION)
    model = read(region / "manifest.json")
    public_manifest(model)
    region_hash = validate_export(region)
    quality = read(region / "quality.json")
    require(
        "cadastre" not in quality and "local:study" not in quality["model_height_sources"],
        "Los resultados del estudio son privados",
    )
    viewer = safe_path(work, "viewer/Getafe-Centro.html")
    validate_html(viewer, model)
    proof = read(safe_path(work, "shots-final/smoke.json"))
    require(
        proof["full_test"]
        and proof["offline"]
        and proof["network_requests"] == 0
        and proof["page_errors"] == 0
        and proof["html"] == sha(viewer)
        and not proof["mobile_emulation"],
        "Primero debe superarse la prueba del HTML generado",
    )
    metrics = json.loads(shell("node", "Viewer/validate.mjs", str(region / "scene.glb")))
    walk = json.loads(shell("node", "Viewer/test/walk.mjs", str(region)))
    north = json.loads(shell("node", "Viewer/test/north.mjs", str(region)))
    require(
        metrics["triangles"] == quality["mesh"]["triangles"]
        and len(walk["legs"]) == 5
        and north["steps"] == 7
        and north["stamps"] == 0,
        "Ruta o métricas incoherentes",
    )
    credits = ROOT / "THIRD_PARTY_NOTICES.md"
    common = {"THIRD_PARTY_NOTICES.md": credits, "three-MIT.txt": files["three-notice"]}
    pilot = ROOT / "Docs/Mapping/PILOT.md"
    archives = {
        "Getafe-Mapa.zip": {
            **common,
            "PILOT.md": pilot,
            **{n: region / n for n in REGION_FILES | {"manifest.json"}},
        },
        "Getafe-Fuentes.zip": {
            **common,
            "PILOT.md": pilot,
            "osm.json": files["osm-centro"],
            "mdt.tif": files["mdt05-centro"],
            "getafe-centro.lock.json": ROOT / "WorldData/manifests/getafe-centro.lock.json",
        },
    }
    flat = {
        "Getafe-Centro.html": viewer,
        "INSTRUCCIONES.md": ROOT / "Tools/Packaging/INSTRUCCIONES.md",
        "CHANGELOG.md": ROOT / "CHANGELOG.md",
        "THIRD_PARTY_NOTICES.md": credits,
        "Calidad.json": region / "quality.json",
        "getafe.py": ROOT / "Tools/Packaging/getafe.py",
    }
    if with_gallery:
        gallery = comparison_gallery(work, model, viewer, common)
        archives["Getafe-Vistas.zip"] = gallery
        flat["Getafe-Centro.png"] = gallery["Visor/hospitalillo.png"]
        flat.update({name: gallery[path] for name, path in PREVIEWS.items()})
    for name, src in flat.items():
        require(src.is_file() and not src.is_symlink(), "Adjunto ausente o inseguro")
        shutil.copyfile(src, stage / name)
    members = {n: make_zip(stage / n, entries) for n, entries in archives.items()}
    manifest = {
        "format": FORMAT,
        "type": "technical",
        "region": REGION,
        "repository": REPO,
        "version": TAG,
        "unreal": None,
        "commit": commit,
        "region_sha256": region_hash,
        "generator": VERSION,
        "credits": model["credits"],
        "build": {
            "python": platform.python_version(),
            "node": shell("node", "--version"),
            "three": read(ROOT / "Viewer/package.json")["dependencies"]["three"],
        },
        "checks": {"glb": metrics, "walk": walk, "north": north, "browser": proof},
        "files": {},
    }
    for path in sorted(stage.iterdir()):
        entry = {"bytes": path.stat().st_size, "sha256": sha(path)}
        if path.name in members:
            entry["members"] = members[path.name]
        manifest["files"][path.name] = entry
    save(stage / "manifest.json", manifest)
    sums = "".join(f"{sha(p)}  {p.name}\n" for p in sorted(stage.iterdir()))
    write(stage / "SHA256SUMS.txt", sums.encode())
    require(set(manifest["files"]) == (BASE | EXTRA if with_gallery else BASE), "Adjuntos imprevistos")
    inspect_dir(stage, TAG)
    return manifest


def build(work, output, with_gallery):
    # Cada directorio de distribución pertenece a una única revisión. Nunca reemplazar uno anterior.
    commit = shell("git", "rev-parse", "HEAD")
    require(not shell("git", "status", "--porcelain", "--untracked-files=normal"), "Usa un checkout limpio")
    require(not output.exists() and not output.is_symlink(), "Usa otra carpeta vacía de entrega")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp) / "release"
        stage.mkdir()
        result = prepare(work, stage, commit, with_gallery)
        require(
            not shell("git", "status", "--porcelain") and shell("git", "rev-parse", "HEAD") == commit,
            "La rama cambió durante el empaquetado",
        )
        require(not output.exists() and not output.is_symlink(), "El destino cambió")
        stage.rename(output)
    return result
