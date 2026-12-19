"""Contratos geográficos, rutas y serialización determinista."""

import hashlib
import json
import math
import os
import re
import tempfile
from dataclasses import dataclass
from datetime import datetime
from functools import cached_property
from pathlib import Path

from pyproj import Transformer
from shapely import box

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "WorldData"
OSM_CREDIT = "© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright"
IGN_CREDIT = "Obra derivada de MDT05-cob1 2008-2015 CC-BY 4.0 scne.es"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class Invalid(ValueError):
    """Entrada rechazada. La última generación válida no se modifica."""


def canonical(obj):
    return json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, data: bytes):
    if path.exists() and path.is_file() and sha(path) == digest(data):
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as t:
        temp = Path(t.name)
        try:
            t.write(data)
            t.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)
    return True


def save(path, obj):
    return write(path, canonical(obj) + b"\n")


def log(event, **details):
    print(canonical(dict(event=event, **details)).decode(), flush=True)


@dataclass(frozen=True)
class Region:
    id: str
    title: str
    epsg: int
    origin: tuple
    bounds: tuple
    cell: int
    seed: int
    osm_date: str
    dtm: str
    overrides: str

    def __post_init__(self):
        if not SLUG.fullmatch(self.id) or not SLUG.fullmatch(self.overrides):
            raise Invalid("Identificador de región no válido")
        if self.epsg != 25830 or self.dtm != "Elevacion25830_5":
            raise Invalid("Se requiere ETRS89 / UTM 30N y MDT05")
        if len(self.bounds) != 4 or len(self.origin) != 3 or type(self.cell) is not int:
            raise Invalid("Dimensiones geográficas incorrectas")
        if not all(type(v) is int for v in [*self.bounds, *self.origin, self.seed]):
            raise Invalid("Especifique cotas y límites enteros, en metros")
        a, b, c, d = self.bounds
        if not (100000 < a < c < 900000 and 3_900_000 < b < d < 4_900_000):
            raise Invalid("Fuera del huso o límites invertidos")
        if self.cell not in (25, 50, 100, 200) or any(v % self.cell for v in (c - a, d - b)):
            raise Invalid("La región debe contener celdas completas de 25, 50, 100 o 200 m")
        if max(c - a, d - b) > 2000 or any(v % 5 for v in self.bounds):
            raise Invalid("Solicite hasta 2 km por eje, alineados a MDT05")
        if math.dist((a, b), self.origin[:2]) > 50000:
            raise Invalid("Origen demasiado alejado de la región")
        datetime.strptime(self.osm_date, "%Y-%m-%dT%H:%M:%SZ")

    @classmethod
    def load(cls, name):
        if not SLUG.fullmatch(name):
            raise Invalid("Nombre de región no válido")
        params = read(DATA / "regions" / f"{name}.json")
        if params["id"] != name:
            raise Invalid("El id no coincide con la región solicitada")
        return cls(**params)

    @cached_property
    def forward(self):
        return Transformer.from_crs(4326, self.epsg, always_xy=True)

    @cached_property
    def inverse(self):
        return Transformer.from_crs(self.epsg, 4326, always_xy=True)

    def xy(self, lon, lat):
        east, north = self.forward.transform(lon, lat, errcheck=True)
        return east - self.origin[0], north - self.origin[1]

    def lonlat(self, x, y):
        return self.inverse.transform(x + self.origin[0], y + self.origin[1], errcheck=True)

    def unreal(self, lon, lat, altitude):
        x, y = self.xy(lon, lat)
        return y * 100, x * 100, (altitude - self.origin[2]) * 100

    def from_unreal(self, x, y, z):
        return *self.lonlat(y / 100, x / 100), self.origin[2] + z / 100

    @cached_property
    def extent(self):
        return box(*(v - self.origin[i % 2] for i, v in enumerate(self.bounds)))

    @cached_property
    def query_bbox(self):
        a, b, c, d = self.bounds
        w, s, e, n = self.inverse.transform_bounds(a - 100, b - 100, c + 100, d + 100)
        return ",".join(f"{v:.7f}" for v in (s, w, n, e))

    def cells(self):
        a, b, c, d = map(int, self.extent.bounds)
        for y in range(b, d, self.cell):
            for x in range(a, c, self.cell):
                yield (
                    f"e{x + self.origin[0]}_n{y + self.origin[1]}",
                    box(x, y, x + self.cell, y + self.cell),
                )

    @property
    def lock(self):
        return DATA / "manifests" / f"{self.id}.lock.json"
