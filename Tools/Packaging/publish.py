"""Promueve, sin sobrescribir, una entrega revisada de main mediante GitHub CLI."""

import argparse
import json
import subprocess
import sys
import zipfile
from pathlib import Path

from Tools.Packaging.getafe import DEFAULT_TAG, PAIRS, PREVIEWS, REPO, SHOTS, inspect_dir, require, sha

ROOT = Path(__file__).resolve().parents[2]
TAG = DEFAULT_TAG
TITLE = "Getafe Centro · World Builder y Postales del Centro · " + TAG


def run(*args, data=None):
    return subprocess.check_output(args, cwd=ROOT, input=data, text=True, timeout=240).strip()


def api(endpoint, method="GET", body=None):
    args = ["gh", "api", "--method", method, f"repos/{REPO}/{endpoint}"]
    if body is not None:
        return json.loads(run(*args, "--input", "-", data=json.dumps(body)))
    return json.loads(run(*args))


def require_checks(runs, commit, event, workflows):
    evidence = {}
    for item in runs:
        if item["head_sha"] != commit or item["event"] != event:
            continue
        path = item["path"]
        if path not in workflows or path in evidence:
            continue
        require(item["conclusion"] == "success", f"Falta CI aprobada en {path}")
        evidence[path] = item["html_url"]
    require(evidence.keys() == workflows, f"Faltan comprobaciones de {event}")
    return evidence


def main_checks(commit):
    require(run("git", "rev-parse", "HEAD") == commit, "La copia no corresponde al manifiesto")
    require(not run("git", "status", "--porcelain"), "Se requiere un checkout limpio")
    require(api("branches/main")["commit"]["sha"] == commit, "El SHA no es el actual de main")
    pushes = api(f"actions/runs?head_sha={commit}&event=push")["workflow_runs"]
    checks = require_checks(pushes, commit, "push", {".github/workflows/ci.yml"})
    prs = [
        p
        for p in api(f"commits/{commit}/pulls")
        if p["base"]["ref"] == "main" and p["merged_at"] and p["merge_commit_sha"] == commit
    ]
    require(len(prs) == 1, "No se puede identificar la PR de integración")
    pr = prs[0]
    head = pr["head"]["sha"]
    runs = api(f"actions/runs?head_sha={head}&event=pull_request")["workflow_runs"]
    result = require_checks(
        runs,
        head,
        "pull_request",
        {".github/workflows/ci.yml", ".github/workflows/world.yml", ".github/workflows/security.yml"},
    )
    return pr["html_url"], checks[".github/workflows/ci.yml"], result[".github/workflows/world.yml"]


def check_comparison(manifest, comparison):
    files = manifest["files"]
    pictures = files["Getafe-Vistas.zip"]["members"]
    png = {k: v for k, v in pictures.items() if k.endswith(".png")}
    require(
        len(png) == 2 * (len(PAIRS) + len(SHOTS))
        and comparison["images"] == png
        and comparison["version"] == manifest["version"] == TAG
        and comparison["glb"] == files["Getafe-Mapa.zip"]["members"]["scene.glb"]
        and comparison["html"] == files["Getafe-Centro.html"]["sha256"]
        and comparison["credits"] == manifest["credits"],
        "Las vistas deben corresponder al GLB y al HTML de esta entrega",
    )
    for asset, path in (PREVIEWS | {"Getafe-Centro.png": "Visor/hospitalillo.png"}).items():
        require(files[asset]["sha256"] == png[path], "La vista previa difiere de la galería")
    sessions = comparison["browser"]
    require(
        len(sessions) == 2 and sessions[0] == manifest["checks"]["browser"], "Falta la prueba de escritorio"
    )
    for mode, proof in enumerate(sessions):
        require(
            proof["direct_file"] is True
            and proof["offline"] is True
            and proof["mobile_emulation"] is bool(mode)
            and proof["full_test"] is True
            and proof["html"] == comparison["html"]
            and proof["network_requests"] == 0
            and proof["page_errors"] == 0,
            "Falta apertura directa sin conexión en ambas sesiones",
        )


def notes(manifest, files, evidence):
    pr, ci, pilot = evidence
    url = f"https://github.com/{REPO}"
    base = f"{url}/releases/download/{TAG}"
    revision = manifest["commit"]
    gallery = f" · [Comparador y 44 vistas]({base}/Getafe-Vistas.zip)"
    return f"""### Pasea por un kilómetro cuadrado del centro de Getafe

**Versión técnica** del generador geográfico y del visor 3D. La compilación de Unreal Engine para Windows x64 sigue pendiente.

[Descargar el visor HTML]({base}/Getafe-Centro.html) · [Mapa y GLB]({base}/Getafe-Mapa.zip) · [Fuentes para reconstruir]({base}/Getafe-Fuentes.zip){gallery}

Guarda el HTML y ábrelo en un navegador de escritorio actual con WebGL 2. Usa WASD para caminar, arrastra para mirar, V para cambiar de cámara y M para abrir el mapa. Pulsa R para iniciar la ruta por la plaza de la Constitución, calle Madrid, Hospitalillo, catedral y teatro. El documento funciona sin conexión. El guardado depende del almacenamiento del navegador.

**Del Ayuntamiento al Hospitalillo.** Desde la plaza, pulsa M en exploración libre, selecciona Hospitalillo y viaja al arco. Ahora se ve de frente al llegar desde calle Madrid. También se han revisado el mirador del cruce de Leganés, el paseo, la fuente y el acceso al Ayuntamiento. [Captura del visor]({base}/Getafe-Centro.png).

**Del teatro a Getafe Central.** Pulsa M, elige El teatro e Ir al lugar. Sube la escalinata hacia las cancelas del frente de ladrillo. El rótulo del auditorio queda en el cuerpo claro. El destino T lleva a la plaza de la Unesco, frente a la estación. Es una visita libre, separada de las cinco postales.

Extrae todo el ZIP de vistas y abre Comparar.html. Doce parejas de Blender mantienen la misma cámara y luz. Las otras 20 imágenes proceden del visor de escritorio y de emulación móvil.

| Lugar | Alpha.1 | Alpha.3 |
|---|---|---|
| Hospitalillo | [Antes]({base}/Hospitalillo-antes.png) | [Ahora]({base}/Hospitalillo-ahora.png) |
| Calle Madrid | [Antes]({base}/Calle-Madrid-antes.png) | [Ahora]({base}/Calle-Madrid-ahora.png) |
| Ayuntamiento | [Antes]({base}/Ayuntamiento-antes.png) | [Ahora]({base}/Ayuntamiento-ahora.png) |
| Teatro | [Antes]({base}/Teatro-antes.png) | [Ahora]({base}/Teatro-ahora.png) |
| Getafe Central | [Antes]({base}/Getafe-Central-antes.png) | [Ahora]({base}/Getafe-Central-ahora.png) |

- 1.511 huellas, 432 tramos y 124 puntos comerciales de OSM. Cinco exteriores específicos provisionales y escaparates ficticios. El recorrido es virtual. La mayoría de las alturas y anchuras están estimadas.
- [Instalación, requisitos y recuperación]({url}/blob/{revision}/Tools/Packaging/INSTRUCCIONES.md) · [Informe de fidelidad]({url}/blob/{revision}/Docs/Mapping/FidelityReports/PORTADA.md) · [Limitaciones]({url}/blob/{revision}/Docs/Development/KNOWN_ISSUES.md)
- [Commit]({url}/commit/{revision}) · [Integración]({pr}) · [Verificación]({ci}) · [Reproducción completa del piloto]({pilot}) · [Cambios]({url}/blob/{revision}/CHANGELOG.md)
- SHA-256 de manifest.json · `{files["manifest.json"][1]}`
- SHA-256 de Getafe-Centro.html · `{files["Getafe-Centro.html"][1]}`
- [Sumas de todos los archivos]({base}/SHA256SUMS.txt) · [Manifiesto y pruebas]({base}/manifest.json)

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0. Obra derivada de MDT05-cob1 2008-2015 CC-BY 4.0 [scne.es](https://www.scne.es/productos.html). Three.js bajo MIT. [Avisos, atribuciones y oferta de los datos derivados]({url}/blob/{revision}/THIRD_PARTY_NOTICES.md)."""


def compare_release(release, commit, files, *, draft=True, complete=True):
    require(
        release["tag_name"] == TAG
        and release["target_commitish"] == commit
        and release["prerelease"] is True
        and release["draft"] is draft
        and release["name"] == TITLE,
        "Publicación existente distinta, detenerse sin modificarla",
    )
    seen = set()
    for asset in release["assets"]:
        name = asset["name"]
        require(name in files and name not in seen, "Adjunto duplicado o inesperado")
        size, checksum = files[name]
        require(
            asset["state"] == "uploaded"
            and asset["size"] == size
            and asset.get("digest") == f"sha256:{checksum}",
            f"El adjunto difiere en GitHub: {name}",
        )
        seen.add(name)
    missing = set(files) - seen
    require(not complete or not missing, "Hay archivos sin publicar")
    return sorted(missing)


def promote(command, folder):
    m = inspect_dir(folder, TAG)
    require("Getafe-Vistas.zip" in m["files"], "Adjunta la galería revisada para publicar")
    with zipfile.ZipFile(folder / "Getafe-Vistas.zip") as views:
        require(views.getinfo("evidencia.json").file_size < 512000, "Registro de vistas demasiado grande")
        check_comparison(m, json.loads(views.read("evidencia.json")))
    files = {n: (row["bytes"], row["sha256"]) for n, row in m["files"].items()}
    for n in ("manifest.json", "SHA256SUMS.txt"):
        files[n] = ((folder / n).stat().st_size, sha(folder / n))
    commit = m["commit"]
    if command == "verify":
        release = api(f"releases/tags/{TAG}")
        compare_release(release, commit, files, draft=False)
        require(api(f"git/ref/tags/{TAG}")["object"]["sha"] == commit, "Etiqueta inesperada")
        return release["html_url"]
    evidence = main_checks(commit)
    body = notes(m, files, evidence)
    if command == "plan":
        return body
    tags = api(f"git/matching-refs/tags/{TAG}")
    require(not any(r["ref"] == f"refs/tags/{TAG}" for r in tags), "La etiqueta ya existe")
    found = [r for r in api("releases?per_page=100") if r["tag_name"] == TAG]
    if not found and command == "stage":
        found = [
            api(
                "releases",
                "POST",
                {
                    "tag_name": TAG,
                    "target_commitish": commit,
                    "name": TITLE,
                    "body": body,
                    "draft": True,
                    "prerelease": True,
                },
            )
        ]
    require(len(found) == 1, "Se requiere un único borrador coincidente")
    draft = found[0]
    require(draft["body"].replace("\r\n", "\n").strip() == body.strip(), "Revisar las notas del borrador")
    endpoint = f"releases/{int(draft['id'])}"
    missing = compare_release(draft, commit, files, complete=command == "publish")
    if command == "stage":
        for name in missing:
            print(f"Subiendo {name}", flush=True)
            run("gh", "release", "upload", TAG, str(folder / name), "--repo", REPO)
        draft = api(endpoint)
        compare_release(draft, commit, files)
        return draft["html_url"]
    require(command == "publish", "Operación no admitida")
    release = api(endpoint, "PATCH", {"draft": False, "prerelease": True, "make_latest": "false"})
    compare_release(release, commit, files, draft=False)
    return release["html_url"]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["plan", "stage", "publish", "verify"])
    cli.add_argument("--dir", type=Path, default=ROOT / ".world/release")
    args = cli.parse_args()
    try:
        print(promote(args.command, args.dir.resolve()))
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        zipfile.BadZipFile,
        subprocess.SubprocessError,
    ) as err:
        sys.exit(f"Publicación interrumpida. {err}")
