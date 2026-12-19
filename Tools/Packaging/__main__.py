"""python -m Tools.Packaging build --output .world/release [--gallery]"""

import argparse
import json
import subprocess
import sys
import zipfile
from pathlib import Path

from Tools.Packaging.getafe import inspect_dir, sha
from Tools.Packaging.package import TAG, build
from WorldBuilder.core import ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "verify"))
    parser.add_argument("--work", type=Path, default=ROOT / ".world")
    parser.add_argument("--output", type=Path, default=ROOT / ".world/release")
    parser.add_argument("--gallery", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "build":
            result = build(args.work, args.output, args.gallery)
        else:
            result = inspect_dir(args.output, TAG)
        print(
            json.dumps(
                {
                    "tag": TAG,
                    "kind": result["type"],
                    "sha": result["commit"],
                    "manifest_sha256": sha(args.output / "manifest.json"),
                    "files": {k: v["bytes"] for k, v in result["files"].items()},
                }
            )
        )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        zipfile.BadZipFile,
        zipfile.LargeZipFile,
        subprocess.SubprocessError,
    ) as err:
        parser.exit(1, f"Paquete rechazado. {err}\n")


if __name__ == "__main__":
    sys.exit(main())
