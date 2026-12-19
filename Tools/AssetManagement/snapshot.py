"""Separar el suministro de cartografía de su reproducción en CI."""

import re
import tempfile
from pathlib import Path

from Tools.AssetManagement import HEX, safe_path, verify
from Tools.Packaging.getafe import REPO, ZIP_MEMBERS, acquire, check_asset, require, verify_zip
from WorldBuilder import acquire as geo
from WorldBuilder.core import ROOT, Region, log, read, sha

INPUT = "Getafe-Fuentes.zip"
LOCK = ROOT / "WorldData/manifests/getafe-centro.snapshot.json"


def metadata():
    spec = read(LOCK)
    region = Region.load("getafe-centro")
    require(re.fullmatch(r"fuentes-centro-v\d+\.\d+\.\d+", spec["tag"]), "Versión de fuente inválida")
    require(re.fullmatch(r"[a-f0-9]{40}", spec["build_commit"]), "Falta la revisión de origen")
    require(
        spec["filename"] == INPUT and type(spec["bytes"]) is int and 0 < spec["bytes"] < 10_000_000,
        "Tamaño o nombre de fuente inválido",
    )
    items = spec["members"]
    require(
        set(items) == ZIP_MEMBERS[INPUT]
        and all(HEX.fullmatch(h) for h in [spec["sha256"], *items.values()]),
        "Inventario de fuentes incompatible",
    )
    require(
        items[region.lock.name] == sha(region.lock)
        and all(items[name] == checksum for name, checksum in read(region.lock)["sha256"].items()),
        "La instantánea difiere del manifiesto geográfico",
    )
    return spec


def restore(work: Path, offline=False):
    """Descargar solo desde el proyecto. Comprobar el exterior antes de abrir el archivo."""
    m = metadata()
    archive = safe_path(work, f"archives/{m['tag']}/{INPUT}")
    if not offline:
        url = f"https://github.com/{REPO}/releases/download/{m['tag']}/{INPUT}"
        archive.parent.mkdir(parents=True, exist_ok=True)
        acquire(url, archive, m["bytes"], m["sha256"])
    check_asset(archive, m)
    region = Region.load("getafe-centro")
    for name in read(region.lock)["sha256"]:
        path = safe_path(work, f"sources/{region.id}/{name}")
        require(
            not path.exists() or (path.is_file() and sha(path) == m["members"][name]),
            "Hay otra instantánea o una modificación local. Use --work con una carpeta nueva.",
        )
    with tempfile.TemporaryDirectory(dir=archive.parent) as temp:
        verify_zip(archive, m, Path(temp))
        geo.cache(region, work, offline=True, local=Path(temp))
    log("source-snapshot", version=m["tag"], sha256=m["sha256"])


def build(work: Path):
    """Solo para la revisión de entradas autorizada. No acepta una salida del estudio."""
    from Tools.Packaging.package import make_zip

    m = metadata()
    files = verify(work)
    region = Region.load("getafe-centro")
    archive = safe_path(work, f"archives/{m['tag']}/{INPUT}")
    archive.parent.mkdir(parents=True, exist_ok=True)
    if not archive.exists():
        with tempfile.TemporaryDirectory(dir=archive.parent) as temp:
            path = Path(temp) / INPUT
            make_zip(
                path,
                {
                    "THIRD_PARTY_NOTICES.md": ROOT / "THIRD_PARTY_NOTICES.md",
                    "three-MIT.txt": files["three-notice"],
                    "PILOT.md": ROOT / "Docs/Mapping/PILOT.md",
                    "osm.json": files["osm-centro"],
                    "mdt.tif": files["mdt05-centro"],
                    region.lock.name: region.lock,
                },
            )
            check_asset(path, m)
            require(not archive.exists() and not archive.is_symlink(), "Destino modificado")
            path.rename(archive)
    check_asset(archive, m)
    log("source-archive", path=str(archive), sha256=sha(archive))


if __name__ == "__main__":
    build(ROOT / ".world")
