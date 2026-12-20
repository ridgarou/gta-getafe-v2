"""Ensayar el lote de alpha.3 con el controlador del visor y la prueba C++ compilada localmente."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PILOT = "v0.1.0-alpha.3"
MANIFEST = "433b182fc75f83e7e5fe2c15b71c1877b948993fa15f8fbc8cbbc779d083be9f"
PLAN = "1bf9790cb8bf07b998637213e59d34c2f8c885d322da45c31439b95aec8448f3"
WORK = ROOT / ".world/interop"
BUNDLE = WORK / "centro"


def run(*args, **kwargs):
    return subprocess.run(args, cwd=ROOT, check=True, **kwargs)


def download():
    # Código del checkout revisado. La descarga solo aporta datos de la región.
    options = [
        "--version",
        PILOT,
        "--manifest-sha256",
        MANIFEST,
        "--dir",
        WORK / "downloads" / PILOT,
        "--packages",
        "mapa",
    ]
    install = WORK / "installed"
    run(sys.executable, "Tools/Packaging/getafe.py", "fetch", *options)
    run(sys.executable, "Tools/Packaging/getafe.py", "install", *options, "--target", install)
    return install / PILOT / "Getafe-Mapa"


def verify_native(probe, region):
    vectors = run(
        "node", "Tools/Unreal/check_walk.mjs", BUNDLE, region, "--vectors", stdout=subprocess.PIPE
    ).stdout
    run(probe, input=vectors)
    # Una consulta con coste erróneo, un último control ausente o datos sobrantes deben fallar.
    lines = vectors.splitlines()
    cell_count = int(lines[0].split()[0])
    first = 1 + 2 * cell_count
    point, cost = lines[first].rsplit(b" ", 1)
    lines[first] = point + (b" 2" if cost == b"1" else b" 1")
    for modified in (b"\n".join(lines), vectors.rstrip().rsplit(b"\n", 1)[0], vectors + b"unexpected"):
        failed = subprocess.run([probe], cwd=ROOT, input=modified, capture_output=True)
        if failed.returncode != 1:
            raise ValueError("La prueba C++ debe rechazar los vectores alterados con código 1")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--map", type=Path, default=ROOT / ".world/output/getafe-centro")
    source.add_argument("--download", action="store_true", help="Descargar el paquete público del mapa")
    parser.add_argument("--native", type=Path, required=True, help="WalkTest compilado desde el checkout")
    parser.add_argument(
        "--blender-python", type=Path, help="Python separado con bpy del fichero de versiones"
    )
    args = parser.parse_args()
    probe = args.native.absolute()
    if not probe.is_file():
        parser.error("Falta compilar Tests/Native/WalkTest.cpp")
    if args.blender_python and not args.blender_python.is_file():
        parser.error("No se encuentra el intérprete de Blender")
    region = download() if args.download else args.map.absolute()
    for action in ("prepare", "prepare", "verify"):
        run(sys.executable, "-m", "Tools.Unreal", action, "--map", region, "--output", BUNDLE)
    plan = (BUNDLE / "plan.json").read_bytes()
    if hashlib.sha256(plan).hexdigest() != PLAN:
        raise ValueError("El lote o sus hashes difieren del piloto de siete celdas revisado")
    for cell in json.loads(plan)["cells"]:
        asset = BUNDLE / (cell["id"] + ".glb")
        result = json.loads(run("node", "Viewer/validate.mjs", asset, stdout=subprocess.PIPE).stdout)
        if result["triangles"] != cell["triangles"]:
            raise ValueError(f"No coincide la triangulación de {asset.name}")
        print(asset.name, result["triangles"], "triángulos validados", flush=True)
    verify_native(probe, region)
    if args.blender_python:
        run(
            args.blender_python.absolute(),
            "-u",
            "Tools/Blender/check_cells.py",
            "--",
            region / "scene.glb",
            BUNDLE,
        )


if __name__ == "__main__":
    main()
