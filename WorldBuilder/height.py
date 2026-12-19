"""Lectura MDT05 sin GDAL de ejecución. Muestreo continuo con centros de píxel."""

import io

import numpy as np
import tifffile

from .core import Invalid


class Terrain:
    def __init__(self, region, samples, first_x, first_y, step):
        self.region = region
        self.x0, self.y0, self.step = first_x, first_y, step
        self.raw = np.asarray(samples, dtype=np.float64)
        if self.raw.ndim != 2 or min(self.raw.shape) < 3 or not np.isfinite(self.raw).all():
            raise Invalid("Matriz de elevación no válida")
        if self.raw.min() < -100 or self.raw.max() > 4000:
            raise Invalid("Cota no plausible o NoData en la región")
        h, w = self.raw.shape
        a, b, c, d = region.extent.bounds
        if first_x > a or first_y < d or first_x + (w - 1) * step < c or first_y - (h - 1) * step > b:
            raise Invalid("El MDT no cubre toda la región")
        self.grid = self.raw - region.origin[2]

    @classmethod
    def load(cls, region, data):
        with tifffile.TiffFile(io.BytesIO(data)) as tf:
            m = tf.geotiff_metadata or {}
            if m.get("ProjectedCSTypeGeoKey") != region.epsg or m.get("GTRasterTypeGeoKey") != 1:
                raise Invalid("GeoTIFF sin EPSG:25830 o registro PixelIsArea")
            if len(tf.pages) != 1 or tf.pages[0].samplesperpixel != 1 or max(tf.pages[0].shape) > 1024:
                raise Invalid("Se esperaba un GeoTIFF monobanda acotado")
            tie = m.get("ModelTiepoint", [])
            if m.get("ModelPixelScale") != [5, 5, 0] or len(tie) != 6 or tie[:3] != [0, 0, 0]:
                raise Invalid("Georreferenciación de MDT05 no reconocida")
            return cls(
                region, tf.asarray(), tie[3] + 2.5 - region.origin[0], tie[4] - 2.5 - region.origin[1], 5
            )

    def at(self, x, y):
        u = (x - self.x0) / self.step
        v = (self.y0 - y) / self.step
        h, w = self.grid.shape
        if not (0 <= u <= w - 1 and 0 <= v <= h - 1):
            raise Invalid(f"Coordenada fuera del MDT ({x:.2f}, {y:.2f})")
        i, j = min(int(u), w - 2), min(int(v), h - 2)
        u -= i
        v -= j
        a, b = self.grid[j, i : i + 2]
        c, d = self.grid[j + 1, i : i + 2]
        return float((1 - v) * (a * (1 - u) + b * u) + v * (c * (1 - u) + d * u))

    def sample(self, x, y):
        u = (x - self.x0) / self.step
        v = (self.y0 - y) / self.step
        h, w = self.grid.shape
        if np.any((u < 0) | (v < 0) | (u > w - 1) | (v > h - 1)):
            raise Invalid("Malla fuera de los límites del MDT")
        i = np.minimum(u.astype(int), w - 2)
        j = np.minimum(v.astype(int), h - 2)
        u, v = u - i, v - j
        t = self.grid
        return (1 - v) * ((1 - u) * t[j, i] + u * t[j, i + 1]) + v * (
            (1 - u) * t[j + 1, i] + u * t[j + 1, i + 1]
        )

    def heightmap(self):
        a, b, c, d = map(int, self.region.extent.bounds)
        xs = np.arange(a, c + 1, self.step)
        ys = np.arange(d, b - 1, -self.step)
        z = self.sample(*np.meshgrid(xs, ys))
        return {
            "northWest": [a, d],
            "step": self.step,
            "width": len(xs),
            "height": len(ys),
            "unit": "cm",
            "values": np.rint(z * 100).astype(int).tolist(),
        }
