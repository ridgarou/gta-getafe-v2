"""Inventario de recuperación de solo lectura y comprobación de los documentos de sesión."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
DEVELOPMENT = Path("Docs/Development")
STATUS = DEVELOPMENT / "PROJECT_STATUS.md"
RELEASE = DEVELOPMENT / "LAST_TECHNICAL_RELEASE.json"
VIEWS = Path("Docs/Mapping/VISUAL_REFERENCE_REQUESTS.md")
REQUIRED = (
    "AGENTS.md",
    "PROJECT_SPEC.md",
    "GOALS.md",
    "ROADMAP.md",
    "CHANGELOG.md",
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "THIRD_PARTY_NOTICES.md",
    STATUS,
    RELEASE,
    VIEWS,
    DEVELOPMENT / "NEXT_STEPS.md",
    DEVELOPMENT / "KNOWN_ISSUES.md",
    "Docs/Architecture/README.md",
    "Docs/ADR/README.md",
    "Docs/Licensing/README.md",
    "Docs/Research/README.md",
    "Docs/Infrastructure/README.md",
)
STATES = {"Pending", "Active", "Paused", "Blocked", "Completed", "Cancelled"}
VR_STATES = {"Pending", "Requested", "Received", "Insufficient", "Validated", "Implemented", "Closed"}
REPO = "ridgarou/gta-getafe-v2"


def query(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, timeout=35, stderr=subprocess.PIPE).strip()


def read_release(root=ROOT):
    """Registro de confianza versionado después de la descarga pública."""
    release = json.loads((root / RELEASE).read_text(encoding="utf-8"))
    assets = release["assets"]
    if (
        not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+(?:-(?:alpha|beta|rc)\.[0-9]+)?", release["version"])
        or not re.fullmatch(r"[a-f0-9]{40}", release["commit"])
        or not isinstance(release["prerelease"], bool)
        or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", release["published_at"])
        or not isinstance(assets, dict)
        or not {
            "manifest.json",
            "SHA256SUMS.txt",
            "Getafe-Centro.html",
            "Getafe-Mapa.zip",
            "Getafe-Fuentes.zip",
            "THIRD_PARTY_NOTICES.md",
            "INSTRUCCIONES.md",
        }
        <= assets.keys()
    ):
        raise ValueError("Identidad o inventario de entrega incorrecto")
    for name, row in assets.items():
        if (
            not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name)
            or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"])
            or type(row["bytes"]) is not int
            or row["bytes"] <= 0
        ):
            raise ValueError(f"Tamaño, nombre o SHA no válido en {name}")
    return release


def check_published(release):
    # Consultar la etiqueta concreta aunque la publicación ya no esté entre las cinco recientes.
    version = release["version"]
    base = "repos/" + REPO
    ref = json.loads(query("gh", "api", base + "/git/ref/tags/" + version))
    if ref["object"]["type"] != "commit" or ref["object"]["sha"] != release["commit"]:
        raise ValueError("La etiqueta no apunta al commit publicado")
    remote = json.loads(query("gh", "api", base + "/releases/tags/" + version))
    if (
        remote["draft"]
        or remote["tag_name"] != version
        or remote["target_commitish"] != release["commit"]
        or remote["prerelease"] != release["prerelease"]
        or remote["published_at"] != release["published_at"]
    ):
        raise ValueError("La publicación no corresponde al registro de la entrega")
    assets = release["assets"]
    if len(remote["assets"]) != len(assets) or {a["name"] for a in remote["assets"]} != assets.keys():
        raise ValueError("Inventario de adjuntos distinto en GitHub")
    for item in remote["assets"]:
        row = assets[item["name"]]
        if (
            item["state"] != "uploaded"
            or item["size"] != row["bytes"]
            or item["digest"] != "sha256:" + row["sha256"]
        ):
            raise ValueError("Adjunto remoto distinto en GitHub: " + item["name"])


def check_download(root, release):
    """Validar la copia pública, si está presente, con el verificador del repositorio."""
    version = release["version"]
    path = root / ".world" / "downloads" / version
    if any(p.is_symlink() for p in (path, path.parent, path.parent.parent)):
        raise ValueError("Ruta de entrega con enlace simbólico")
    if not path.exists():
        return "ausente"
    assets = release["assets"]
    for name, row in assets.items():
        file = path / name
        if file.is_symlink() or not file.is_file() or file.stat().st_size != row["bytes"]:
            raise ValueError("Adjunto local incompleto o inseguro: " + name)
    # Solo se ejecuta el verificador del repositorio, nunca el de la descarga.
    try:
        receipt = json.loads(
            query(
                sys.executable,
                "Tools/Packaging/getafe.py",
                "verify",
                "--dir",
                str(path),
                "--version",
                version,
                "--manifest-sha256",
                assets["manifest.json"]["sha256"],
            )
        )
    except subprocess.CalledProcessError as err:
        raise ValueError(
            "Falló la verificación local de la entrega. Conservar la caché y revisar sus sumas."
        ) from err
    if (
        receipt["commit"] != release["commit"]
        or receipt["version"] != version
        or (set(receipt["verified"]) | {"manifest.json", "SHA256SUMS.txt"} != assets.keys())
    ):
        raise ValueError("Inventario local distinto a la entrega")
    manifest = json.loads((path / "manifest.json").read_bytes())
    for name, row in manifest["files"].items():
        if row["sha256"] != assets[name]["sha256"] or row["bytes"] != assets[name]["bytes"]:
            raise ValueError("El registro contradice el manifiesto en " + name)
    if (
        hashlib.sha256((path / "SHA256SUMS.txt").read_bytes()).hexdigest()
        != assets["SHA256SUMS.txt"]["sha256"]
    ):
        raise ValueError("Las sumas locales no coinciden con las publicadas")
    return "verificada"


def inspect_docs(root=ROOT):
    errors = []
    for name in REQUIRED:
        p = root / name
        if not p.is_file() or p.stat().st_size < 120:
            errors.append(f"{name} ausente o incompleto")
    if errors:
        return {}, errors
    try:
        read_release(root)
    except (OSError, ValueError, TypeError, KeyError) as err:
        errors.append(f"{RELEASE} incorrecto: {err}")
    goals = (root / "GOALS.md").read_text(encoding="utf-8")
    status = (root / STATUS).read_text(encoding="utf-8")
    rows = re.findall(r"^\| (G\d+(?:\.\d+)?) · [^|]+\| (\w+) \| (.+)$", goals, re.M)
    states = {}
    for name, state, data in rows:
        if name in states or state not in STATES or len([f for f in data.split("|") if f.strip()]) != 4:
            errors.append(f"Goal inválido o duplicado {name}")
        states[name] = state
    if not states:
        errors.append("Falta el catálogo de Goals")
    if list(states.values()).count("Active") > 1:
        errors.append("Solo puede haber un Goal activo en el catálogo")
    cps = re.findall(r"^## CP-(\d{3,}) · (.+)$", status, re.M)
    ids = [int(c[0]) for c in cps]
    if not ids or ids != sorted(set(ids), reverse=True):
        errors.append("Los checkpoints deben ser únicos, empezando por el más reciente")
    most_recent = status.split("## CP-")[1] if cps else ""
    if not any(re.search(rf"\b{re.escape(key)}\b", most_recent) for key in states):
        errors.append("Falta el Goal en el último checkpoint")
    refs = {}
    for key, state in re.findall(
        r"^\| (VR-\d{4,}) \| (\w+) \|", (root / VIEWS).read_text(encoding="utf-8"), re.M
    ):
        if key in refs or state not in VR_STATES:
            errors.append(f"Petición inválida o duplicada {key}")
        refs[key] = state
    if not refs:
        errors.append("El registro de vistas está vacío")
    for p in list(root.glob("*.md")) + list((root / "Docs").rglob("*.md")):
        for link in re.findall(r"\]\(([^\s)]+)\)", p.read_text(encoding="utf-8")):
            if link.startswith(("https://", "http://", "#", "mailto:")):
                continue
            target = (p.parent / unquote(link.split("#")[0])).resolve()
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f"{p.relative_to(root)} → {link}")
    return {"checkpoint": "CP-" + cps[0][0] if cps else None, "goals": states, "views": refs}, errors


def local_state():
    return {
        "commit": query("git", "rev-parse", "HEAD"),
        "branch": query("git", "branch", "--show-current") or "detached",
        "changes": query("git", "status", "--short", "--branch", "-uall").splitlines(),
        "worktrees": query("git", "worktree", "list", "--porcelain").splitlines(),
        "last_commits": query("git", "log", "-5", "--oneline").splitlines(),
    }


def verify_cache(root=ROOT):
    work = root / ".world"
    region = "getafe-centro"
    if work.is_symlink():
        raise ValueError("La caché no admite enlaces simbólicos en su raíz")

    def sha(p):
        with p.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest()

    result = {}
    for group, manifest, folder, key in (
        (
            "sources",
            root / "WorldData/manifests/getafe-centro.lock.json",
            work / "sources" / region,
            "sha256",
        ),
        ("model", work / "output" / region / "manifest.json", work / "output" / region, "files"),
    ):
        if (
            manifest.is_symlink()
            or not manifest.resolve().is_relative_to(root.resolve())
            or not folder.resolve().is_relative_to(work.resolve())
        ):
            raise ValueError(f"Ruta de caché no válida en {group}")
        if not manifest.is_file():
            if folder.exists() and (group == "sources" or (folder / "scene.glb").exists()):
                raise ValueError(f"Falta el manifiesto de {group}")
            result[group] = "ausente"
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        missing = []
        invalid = []
        for name, value in data[key].items():
            f = folder / name
            if Path(name).name != name or f.is_symlink() or not f.resolve().is_relative_to(work.resolve()):
                invalid.append(name)
            elif not f.is_file():
                missing.append(name)
            elif sha(f) != value:
                invalid.append(name)
        result[group] = {"missing": missing, "mismatches": invalid, "entries": len(data[key])}
        if missing and folder.exists():
            result[group]["incomplete"] = True
        if not missing and not invalid:
            result[group]["manifest_sha256"] = sha(manifest)
        if group == "model":
            if "scene.glb" not in missing + invalid:
                result["glb_sha256"] = data[key].get("scene.glb")
            if not invalid and not missing and root == ROOT:
                result["export_check"] = json.loads(query(sys.executable, "-m", "WorldBuilder", "verify"))
    viewer = work / "viewer/Getafe-Centro.html"
    if viewer.is_symlink() or not viewer.resolve().is_relative_to(work.resolve()):
        raise ValueError("Ruta de visor no válida")
    result["html_sha256"] = sha(viewer) if viewer.is_file() else None
    if (
        result["html_sha256"]
        and isinstance(result["model"], dict)
        and result["model"].get("manifest_sha256")
    ):
        try:
            result["viewer_check"] = json.loads(
                query(sys.executable, "-m", "Tools.Packaging", "check-viewer", "--work", str(work))
            )
        except subprocess.CalledProcessError as err:
            raise ValueError(
                "No se pudo validar el visor con el modelo local. "
                "Ejecuta python -m Tools.Packaging check-viewer para revisar los datos incrustados."
            ) from err
    return result


def compare_cache(cache, manifest):
    """Solo tras verificar la descarga. Una rama de desarrollo puede producir otros bytes."""
    files = manifest["files"]

    def compare(local, expected):
        if not local:
            return "sin verificar"
        return "coincide" if local == expected else "distinto"

    def local_manifest(group):
        row = cache.get(group)
        return row.get("manifest_sha256") if isinstance(row, dict) else None

    model = files["Getafe-Mapa.zip"]["members"]
    sources = files["Getafe-Fuentes.zip"]["members"]
    return {
        "sources": compare(local_manifest("sources"), sources["getafe-centro.lock.json"]),
        "model": compare(local_manifest("model"), model["manifest.json"]),
        "glb": compare(cache.get("glb_sha256"), model["scene.glb"]),
        "html": compare(cache.get("html_sha256"), files["Getafe-Centro.html"]["sha256"]),
    }


def github_state():
    # gh se limita a lecturas del repositorio público, sin recibir argumentos de la rama.
    endpoints = {
        "branches": ("branches", "map({name,sha:.commit.sha})"),
        "pulls": ("pulls?state=open", "map({number,title,html_url,sha:.head.sha})"),
        "issues": (
            "issues?state=open&per_page=100",
            'map({number,title,html_url,milestone:.milestone.number,pr:has("pull_request")})',
        ),
        "milestones": ("milestones?state=all", "map({number,title,state,open_issues})"),
        "runs": (
            "actions/runs?per_page=8",
            ".workflow_runs|map({id,name,head_sha,status,conclusion,html_url})",
        ),
        "releases": (
            "releases?per_page=5",
            "map({tag_name,html_url,draft,prerelease,assets:(.assets|length)})",
        ),
        "artifacts": (
            "actions/artifacts?per_page=5",
            "{total_count,artifacts:[.artifacts[]|{name,expired}]}",
        ),
    }
    out = {}
    for name, (endpoint, jq) in endpoints.items():
        try:
            out[name] = json.loads(query("gh", "api", "repos/" + REPO + "/" + endpoint, "--jq", jq))
        except (OSError, ValueError, subprocess.SubprocessError) as err:
            out[name] = {"unknown": type(err).__name__}
    # GitHub puede conservar un contador desactualizado al cerrar incidencias.
    # Contrastar con la lista de pendientes solo si la página viene completa.
    issues = out["issues"]
    if isinstance(issues, list):
        if len(issues) < 100 and isinstance(out["milestones"], list):
            for m in out["milestones"]:
                m["open_in_query"] = [i["number"] for i in issues if i["milestone"] == m["number"]]
        out["issues"] = [i for i in issues if not i["pr"]]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Solo comprobar los documentos y referencias")
    parser.add_argument("--github", action="store_true", help="Consultar GitHub por gh, solo lectura")
    parser.add_argument(
        "--verify", action="store_true", help="Verificar entradas, GLB, HTML y entrega técnica disponibles"
    )
    args = parser.parse_args()
    state, errors = inspect_docs()
    if not args.check:
        state["git"] = local_state()
    if args.github:
        state["github"] = github_state()
        if any(isinstance(v, dict) and "unknown" in v for v in state["github"].values()):
            errors.append("Información remota incompleta. Contrastar con el complemento de GitHub.")
    if args.verify:
        failures = (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError)
        try:
            state["cache"] = verify_cache()
            for key in ("sources", "model"):
                v = state["cache"][key]
                if isinstance(v, dict) and v["mismatches"]:
                    errors.append("Hash no válido en " + key)
                if isinstance(v, dict) and v.get("incomplete"):
                    errors.append("Caché incompleta en " + key)
        except failures as err:
            errors.append(f"Error al comprobar la caché: {err}")
        try:
            record = read_release()
        except failures as err:
            if not any(str(RELEASE) in e for e in errors):
                errors.append(f"Registro de entrega: {err}")
        else:
            state["release"] = info = {
                "version": record["version"],
                "commit": record["commit"],
                "manifest_sha256": record["assets"]["manifest.json"]["sha256"],
                "assets": len(record["assets"]),
                "bytes": sum(r["bytes"] for r in record["assets"].values()),
                "github": "sin consultar",
            }
            try:
                info["local"] = check_download(ROOT, record)
                if info["local"] == "verificada" and "cache" in state:
                    manifest = ROOT / ".world" / "downloads" / record["version"] / "manifest.json"
                    info["cache_comparison"] = compare_cache(
                        state["cache"], json.loads(manifest.read_bytes())
                    )
            except failures as err:
                info["local"] = "sin verificar"
                errors.append(f"Descarga local: {err}")
            if args.github:
                try:
                    check_published(record)
                    info["github"] = "etiqueta y adjuntos cotejados"
                except failures as err:
                    info["github"] = "sin verificar"
                    errors.append(f"Entrega en GitHub: {err}")
    state["errors"] = errors
    print(json.dumps(state, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
