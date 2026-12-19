"""python -m Tools.AssetManagement check|fetch|verify|install|list"""

import argparse
import sys
import zipfile
from pathlib import Path

from Tools.AssetManagement import catalogue, install, verify
from Tools.AssetManagement.snapshot import metadata, restore
from WorldBuilder import acquire
from WorldBuilder.core import ROOT, Region, log


def main():
    parser = argparse.ArgumentParser(description="Asset Manager de Getafe")
    parser.add_argument("operation", choices=["check", "fetch", "verify", "install", "list"])
    parser.add_argument("--offline", action="store_true")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--sources", type=Path)
    inputs.add_argument(
        "--snapshot", action="store_true", help="Usar el paquete de fuentes fijado por SHA-256"
    )
    parser.add_argument("--work", type=Path, default=ROOT / ".world")
    args = parser.parse_args()
    if args.snapshot and args.operation != "fetch":
        parser.error("--snapshot solo se admite con fetch")
    try:
        assets = catalogue()
        metadata()
        if args.operation == "list":
            log("assets", assets=assets)
            return 0
        if args.operation == "fetch":
            if args.snapshot:
                restore(args.work, args.offline)
            else:
                acquire.cache(Region.load("getafe-centro"), args.work, args.offline, args.sources)
        result = (
            install(args.work)
            if args.operation == "install"
            else verify(args.work, local_only=args.operation == "check")
        )
        log("asset-" + args.operation, verified=list(result), catalogue=len(assets))
        return 0
    except (OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile) as e:
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
