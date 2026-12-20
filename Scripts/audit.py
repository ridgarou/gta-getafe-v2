"""Contrasta hashes y avisos de seguridad de las versiones exactas con la API de PyPI."""

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCKS = (
    "WorldBuilder/requirements.txt",
    "WorldBuilder/tools.txt",
    "Viewer/test/requirements.txt",
    "Tools/Blender/requirements.txt",
)


def canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def parse(source):
    result = {}
    for entry in source.replace("\\\n", " ").splitlines():
        if not entry.strip() or entry.lstrip().startswith("#"):
            continue
        spec, *hashes = entry.split()
        match = re.fullmatch(r"([a-zA-Z0-9][a-zA-Z0-9._-]*)==([0-9][0-9a-zA-Z.]*)", spec)
        if (
            not match
            or not hashes
            or not all(re.fullmatch(r"--hash=sha256:[a-f0-9]{64}", s) for s in hashes)
        ):
            raise ValueError("Se exige versión exacta con hashes de PyPI")
        key = canonical(match[1])
        if key in result:
            raise ValueError(f"Se repite {key}")
        result[key] = (match[2], {s.split(":")[1] for s in hashes})
    if not result:
        raise ValueError("Lista vacía")
    return result


def check(name, version, hashes, row):
    info = row["info"]
    if canonical(info["name"]) != name or info["version"] != version:
        raise ValueError(f"Metadatos incompatibles con {name}=={version}")
    approved = {f["digests"]["sha256"] for f in row["urls"] if not f["yanked"]}
    if not hashes <= approved:
        raise ValueError(f"Hash desconocido o retirado en {name}=={version}")
    issues = [i["id"] for i in row["vulnerabilities"] if not i.get("withdrawn")]
    if issues:
        raise ValueError(f"Avisos de PyPI para {name}=={version}: {issues}")


def main():
    for path in LOCKS:
        for name, (version, hashes) in parse((ROOT / path).read_text(encoding="utf-8")).items():
            url = f"https://pypi.org/pypi/{name}/{version}/json"
            with urllib.request.urlopen(url, timeout=24) as response:
                if response.status != 200 or response.geturl() != url:
                    raise ValueError("Respuesta de PyPI no válida")
                row = json.loads(response.read(4_000_000))
            check(name, version, hashes, row)
            print(f"{name}=={version} · {len(hashes)} hashes contrastados · sin avisos vigentes en PyPI")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError) as err:
        sys.exit(f"Auditoría de dependencias interrumpida. {err}")
