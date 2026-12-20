"""Preparar y comprobar el lote de prueba para el editor sin instalar Unreal."""

import argparse
import json
from pathlib import Path

from WorldBuilder.core import ROOT, digest

from .prepare import assemble, materialize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "verify"))
    parser.add_argument("--map", type=Path, default=ROOT / ".world/output/getafe-centro")
    parser.add_argument("--output", type=Path, default=ROOT / ".world/interop/centro")
    args = parser.parse_args()
    try:
        if not args.output.resolve().is_relative_to((ROOT / ".world").resolve()):
            raise ValueError("El lote de intercambio debe permanecer dentro de .world")
        files, plan = assemble(args.map)
        result = materialize(args.output, files, verify_only=args.action == "verify")
    except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
        parser.exit(1, f"Intercambio interrumpido. {exc}\n")
    print(
        json.dumps(
            {
                "result": result,
                "sha256": digest(files["plan.json"]),
                "cells": len(plan["cells"]),
                "meshes": sum(len(c["meshes"]) for c in plan["cells"]),
                "triangles": sum(c["triangles"] for c in plan["cells"]),
                "max_error_cm": max(c["max_error_cm"] for c in plan["cells"]),
                "bytes": sum(len(data) for data in files.values()),
                "controls_cm": {c["id"]: c["feet_cm"] for c in plan["controls"]},
            }
        )
    )


if __name__ == "__main__":
    main()
