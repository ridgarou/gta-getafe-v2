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


def inspect_docs(root=ROOT):
    errors = []
    for name in REQUIRED:
        p = root / name
        if not p.is_file() or p.stat().st_size < 120:
            errors.append(f"{name} ausente o incompleto")
    if errors:
        return {}, errors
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
        if not manifest.is_file():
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
        if group == "model":
            result["glb_sha256"] = data[key].get("scene.glb")
            if not invalid and not missing and root == ROOT:
                result["export_check"] = json.loads(query(sys.executable, "-m", "WorldBuilder", "verify"))
    viewer = work / "viewer/Getafe-Centro.html"
    result["html_sha256"] = sha(viewer) if viewer.is_file() and not viewer.is_symlink() else None
    return result


def github_state():
    # gh se limita a lecturas del repositorio público, sin recibir argumentos de la rama.
    endpoints = {
        "branches": ("branches", "map({name,sha:.commit.sha})"),
        "pulls": ("pulls?state=open", "map({number,title,html_url,sha:.head.sha})"),
        "issues": (
            "issues?state=open&per_page=100",
            "map(select(.pull_request==null)|{number,title,html_url})",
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
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Solo comprobar los documentos y referencias")
    parser.add_argument("--github", action="store_true", help="Consultar GitHub por gh, solo lectura")
    parser.add_argument("--verify", action="store_true", help="Verificar entradas, GLB y HTML disponibles")
    args = parser.parse_args()
    state, errors = inspect_docs()
    if not args.check:
        state["git"] = local_state()
    if args.github:
        state["github"] = github_state()
        if any(isinstance(v, dict) and "unknown" in v for v in state["github"].values()):
            errors.append("Información remota incompleta. Contrastar con el complemento de GitHub.")
    if args.verify:
        state["cache"] = verify_cache()
        for key in ("sources", "model"):
            v = state["cache"][key]
            if isinstance(v, dict) and v["mismatches"]:
                errors.append("Hash no válido en " + key)
    state["errors"] = errors
    print(json.dumps(state, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
