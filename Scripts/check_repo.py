"""Límites de almacenamiento y detección básica de secretos sin mostrar los valores."""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = {
    ".pfx",
    ".pem",
    ".key",
    ".p12",
    ".pak",
    ".ucas",
    ".utoc",
    ".exe",
    ".dll",
    ".so",
    ".laz",
    ".las",
    ".pbf",
    ".tif",
    ".tiff",
    ".osm",
    ".gml",
    ".zip",
    ".tar",
    ".gpkg",
    ".7z",
    ".pyc",
}
RESERVED = {
    ".world",
    "private",
    "node_modules",
    "engine",
    "binaries",
    "intermediate",
    "saved",
    "deriveddatacache",
    "__pycache__",
    "generated",
    ".venv",
    "downloads",
    "cache",
    "output",
}
SECRETS = [
    rb"(?:gh[pousr]_|github_pat_)[a-zA-Z0-9_]{32,}",
    rb"AKIA[A-Z0-9]{16}",
    rb"-----BEGIN (?:OPENSSH |RSA |EC |DSA )?PRIVATE KEY-----",
    rb"(?i)(?:api[_-]?key|access_token|password)\s*[:=]\s*['\"][^'\"\n$]{16,}['\"]",
]


def check(relative: Path):
    path = ROOT / relative
    if path.is_symlink() or not path.is_file() or ROOT not in path.resolve().parents:
        return "ruta insegura"
    if relative.suffix.lower() in FORBIDDEN or relative.name.lower().startswith(".env"):
        return "extensión reservada"
    if RESERVED.intersection(part.lower() for part in relative.parts):
        return "directorio local"
    if path.stat().st_size > 5 * 1024**2:
        return "más de 5 MiB"
    data = path.read_bytes()
    if any(re.search(pat, data) for pat in SECRETS):
        return "revisar posible secreto"
    if relative.suffix == ".json":
        json.loads(data)
    if relative.parts[:2] == (".github", "workflows"):
        text = data.decode()
        for match in re.finditer(r"(?m)^\s*(?:-\s*)?uses:\s*([^\s]+)", text):
            if not re.fullmatch(r"[a-zA-Z0-9._/-]+@[0-9a-f]{40}", match[1]):
                return "action sin SHA inmutable"
        if re.search(r"pull_request_target|self-hosted|write-all", text):
            return "evento, permisos o runner prohibidos"
    return None


def main():
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    failures = [(name, error) for name in filter(None, files) if (error := check(Path(name)))]
    print(json.dumps({"files": len(files) - 1, "rejected": failures}, ensure_ascii=False))
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
