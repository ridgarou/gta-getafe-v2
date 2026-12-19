"""python -m WorldBuilder --help"""

import argparse
import json
import sys
import zipfile
from pathlib import Path

from pyproj.exceptions import ProjError
from shapely.errors import GEOSException

from . import VERSION, acquire, cadastre
from .core import ROOT, Region, log, save
from .geo import extract
from .network import build
from .report import assess


def run(argv=None):
    cli = argparse.ArgumentParser(description="Getafe World Builder · datos abiertos para Unreal Engine")
    cli.add_argument("--version", action="version", version=VERSION)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--region", default="getafe-centro")
    common.add_argument("--work", type=Path, default=ROOT / ".world", help="Directorio de caché y salida")
    cmds = cli.add_subparsers(dest="step", required=True)
    download = cmds.add_parser(
        "download", parents=[common], help="Adquirir las versiones fijadas o importar dos ficheros"
    )
    download.add_argument("--offline", action="store_true")
    download.add_argument("--sources", type=Path, help="Carpeta con osm.json y mdt.tif")
    download.add_argument(
        "--candidate", action="store_true", help="Preparar para revisión sin cambiar la versión fijada"
    )
    for stage, desc in [
        ("validate", "Comprobar entradas, geometrías, grafo y cobertura"),
        ("process", "Normalizar las capas y el grafo en metros locales"),
        ("report", "Mostrar métricas de procedencia, relieve y cobertura"),
    ]:
        cmds.add_parser(stage, parents=[common], help=desc)
    cat = cmds.add_parser(
        "compare", parents=[common], help="Contraste local opcional con Catastro INSPIRE BU"
    )
    cat.add_argument("--zip", type=Path)
    cat.add_argument("--offline", action="store_true")
    args = cli.parse_args(argv)
    region = Region.load(args.region)
    work = args.work
    if args.step == "download":
        acquire.cache(region, work, args.offline, args.sources, args.candidate)
        return
    elements, terrain = acquire.inputs(region, work)
    world = extract(region, elements)
    graph = build(world)
    report = assess(world, terrain, graph)
    if args.step == "compare":
        z = cadastre.acquire(region, work, args.zip, args.offline)
        summary, details = cadastre.compare(world, list(cadastre.parts(region, z)))
        save(work / "private" / f"{region.id}.analysis.json", details)
        save(work / "private" / f"{region.id}.summary.json", summary)
        log("comparison", **summary)
        return
    if args.step == "report":
        print(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True))
        return
    if args.step == "process":
        dest = work / "normalized" / region.id
        save(dest / "osm.json", world.serial())
        save(dest / "graph.json", graph)
        save(dest / "terrain.json", terrain.heightmap())
        save(dest / "coverage.json", report)
    log(args.step, buildings=report["footprints"], km=report["street_km"], diagnostics=world.diagnostics)


def main():
    try:
        run()
    except (OSError, ValueError, TypeError, KeyError, GEOSException, ProjError, zipfile.BadZipFile) as exc:
        print(
            json.dumps({"error": type(exc).__name__, "detail": str(exc)}, ensure_ascii=False),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
