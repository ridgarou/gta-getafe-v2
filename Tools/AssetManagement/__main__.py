"""python -m Tools.AssetManagement check|fetch|verify|install|list"""

import argparse
import sys
from pathlib import Path

from Tools.AssetManagement import catalogue, install, verify
from WorldBuilder import acquire
from WorldBuilder.core import ROOT, Region, log


def main():
    parser = argparse.ArgumentParser(description="Asset Manager de Getafe")
    parser.add_argument("operation", choices=["check", "fetch", "verify", "install", "list"])
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--sources", type=Path)
    parser.add_argument("--work", type=Path, default=ROOT / ".world")
    args = parser.parse_args()
    try:
        assets = catalogue()
        if args.operation == "list":
            log("assets", assets=assets)
            return 0
        if args.operation == "fetch":
            acquire.cache(Region.load("getafe-centro"), args.work, args.offline, args.sources)
        result = (
            install(args.work)
            if args.operation == "install"
            else verify(args.work, local_only=args.operation == "check")
        )
        log("asset-" + args.operation, verified=list(result), catalogue=len(assets))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
