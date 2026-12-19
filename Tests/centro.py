"""Muestra de regresión urbana del Centro. ODbL 1.0, ver fixtures/centro/README.md."""

import argparse
import json
from pathlib import Path

from WorldBuilder.acquire import clean_osm
from WorldBuilder.core import ROOT, Invalid, Region, canonical, digest, read, sha, write

FIXTURE = ROOT / "Tests/fixtures/centro/red.jsonl"
ORIGIN = (-37_300_000, 403_000_000)
TYPES = {"n": "node", "w": "way", "r": "relation"}


def encode(elements):
    for e in elements:
        kind = e["type"][0]
        record = [kind, e["id"]]
        if kind == "n":
            record.extend([round(e["lon"] * 10**7) - ORIGIN[0], round(e["lat"] * 10**7) - ORIGIN[1]])
        elif kind == "w":
            record.append(e["nodes"])
        else:
            record.append([[v["type"][0], v["ref"], v["role"]] for v in e["members"]])
        if "tags" in e:
            record.append(e["tags"])
        yield canonical(record) + b"\n"


def decode(rows):
    for row in rows:
        kind, ident, *data = json.loads(row)
        e = {"type": TYPES[kind], "id": ident}
        if isinstance(data[-1], dict):
            e["tags"] = data.pop()
        if kind == "n":
            x, y = data
            e.update(lon=(x + ORIGIN[0]) / 10**7, lat=(y + ORIGIN[1]) / 10**7)
        elif kind == "w":
            (e["nodes"],) = data
        else:
            (items,) = data
            e["members"] = [{"type": TYPES[t], "ref": i, "role": r} for t, i, r in items]
        yield e


def canonical_input(region, fixture=FIXTURE):
    with fixture.open("rb") as f:
        data = canonical(clean_osm(canonical({"elements": list(decode(f))}))) + b"\n"
    if digest(data) != read(region.lock)["sha256"]["osm.json"]:
        raise Invalid("La muestra espacial difiere del extracto canónico fijado")
    return data


def prepare(work, region):
    path = work / "sources" / region.id / "osm.json"
    data = canonical_input(region)
    if path.is_symlink() or (path.exists() and sha(path) != digest(data)):
        raise Invalid("Conservar la entrada local y utilizar otra carpeta")
    write(path, data)
    print("OSM ·", digest(data))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--work", type=Path, default=ROOT / ".world")
    prepare(cli.parse_args().work, Region.load("getafe-centro"))
