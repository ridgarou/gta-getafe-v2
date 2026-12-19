"""Mallas de triángulos. La geometría se modela en ENU y se empaqueta en glTF Y-up."""

import math
from collections import defaultdict
from functools import lru_cache

import numpy as np
import shapely as sh

from .core import Invalid

WHITE = "ffffff"


@lru_cache(maxsize=256)
def linear(hex_color):
    """COLOR_0 de glTF se expresa en luz lineal, no en sRGB."""
    c = [int(hex_color[i : i + 2], 16) / 255 for i in [0, 2, 4]]
    return tuple(round(255 * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)) for v in c) + (
        255,
    )


def triangulate(g):
    """Triangular sin invadir patios ni puentear concavidades."""
    triangles = sh.get_parts(sh.constrained_delaunay_triangles(g))
    if not len(triangles):
        return np.empty((0, 3, 2))
    triangles = sh.orient_polygons(triangles)
    return sh.get_coordinates(triangles).reshape(-1, 4, 2)[:, :3].copy()


class Primitive:
    """Lotes por material. Los normales planos permiten conservar aristas en el importador."""

    def __init__(self):
        self.triangles = []
        self.uv = []
        self.colors = []

    def add(self, p, uv, color):
        self.triangles.append(p)
        self.uv.append(uv)
        self.colors.append(linear(color))

    def freeze(self):
        if not self.triangles:
            return None
        p = np.asarray(self.triangles, dtype="<f4")
        # Este, norte, arriba -> este, arriba, sur (rotación, no reflexión).
        p = p[:, :, [0, 2, 1]]
        p[:, :, 2] *= -1
        uv = np.asarray(self.uv, dtype="<f4")
        rgb = np.asarray(self.colors, dtype="u1")
        if not np.isfinite(p).all() or not np.isfinite(uv).all():
            raise Invalid("Coordenadas o UV no finitas en la malla")
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        lens = np.linalg.norm(n, axis=1)
        keep = lens > 1e-6
        if not np.any(keep):
            return None
        n = n[keep] / lens[keep, None]
        # Clave binaria sobre todos los atributos. Soldar solo esquinas visualmente iguales.
        rows = np.empty(
            (len(n), 3), dtype=[("p", "<f4", 3), ("n", "<f4", 3), ("uv", "<f4", 2), ("color", "u1", 4)]
        )
        rows["p"] = p[keep]
        rows["n"] = n[:, None]
        rows["uv"] = uv[keep]
        rows["color"] = rgb[keep, None]
        _, idx, indices = np.unique(rows.view("V36").ravel(), return_index=True, return_inverse=True)
        v = rows.ravel()[idx]
        return {k: v[k].copy() for k in ("p", "n", "uv", "color")} | {
            "indices": indices.astype("<u4").reshape(-1)
        }


class Mesh:
    def __init__(self):
        self.batches = defaultdict(Primitive)

    def tri(self, a, b, c, color=WHITE, mat="solid", uv=((0, 1), (1, 1), (1, 0))):
        self.batches[mat].add((a, b, c), uv, color)

    def quad(self, a, b, c, d, color=WHITE, mat="solid", repeat=(1, 1), offset=(0, 0)):
        u, v = offset
        w, h = repeat
        p, q, r, s = (u, v + h), (u + w, v + h), (u + w, v), (u, v)
        batch = self.batches[mat]
        batch.add((a, b, c), (p, q, r), color)
        batch.add((a, c, d), (p, r, s), color)

    def plate(self, shape, z, color, mat="solid", size=4, reverse=False):
        for coords in triangulate(shape):
            if reverse:
                coords = coords[::-1]
            p = [(x, y, z) for x, y in coords]
            self.tri(*p, color, mat, coords / size)

    def freeze(self):
        frozen = {}
        for name, b in sorted(self.batches.items()):
            if (data := b.freeze()) is not None:
                frozen[name] = data
        return frozen


class Frame:
    """Marco para fachadas. X hacia la derecha del observador, Y hacia el interior, Z hacia arriba."""

    def __init__(self, mesh, point, unit=(1, 0), z=0):
        self.mesh = mesh
        self.x, self.y = point
        norm = math.hypot(*unit)
        if norm < 1e-6:
            raise Invalid("Orientación nula")
        self.dx, self.dy = unit[0] / norm, unit[1] / norm
        self.z = z

    def p(self, x, y, z):
        return (self.x + x * self.dx - y * self.dy, self.y + x * self.dy + y * self.dx, self.z + z)

    def sub(self, x, y, z=0, turn=0):
        a, b, h = self.p(x, y, z)
        theta = math.radians(turn)
        return Frame(
            self.mesh,
            (a, b),
            (
                self.dx * math.cos(theta) - self.dy * math.sin(theta),
                self.dy * math.cos(theta) + self.dx * math.sin(theta),
            ),
            h,
        )

    def front(self, x, y, z, w, h, color, mat="solid", repeat=(1, 1), offset=(0, 0)):
        p = self.p
        self.mesh.quad(
            p(x - w / 2, y, z),
            p(x + w / 2, y, z),
            p(x + w / 2, y, z + h),
            p(x - w / 2, y, z + h),
            color,
            mat,
            repeat,
            offset,
        )

    def box(self, x, y, z, w, d, h, color, mat="solid", size=3, bottom=True):
        """Centro en planta, cota de base. Caras exteriores CCW."""
        p = self.p
        ring = [
            (x - w / 2, y - d / 2),
            (x + w / 2, y - d / 2),
            (x + w / 2, y + d / 2),
            (x - w / 2, y + d / 2),
        ]
        base = [p(a, b, z) for a, b in ring]
        top = [p(a, b, z + h) for a, b in ring]
        for i in range(4):
            j = (i + 1) % 4
            self.mesh.quad(
                base[i], base[j], top[j], top[i], color, mat, ((d if i % 2 else w) / size, h / size)
            )
        self.mesh.quad(*top, color, mat, (w / size, d / size))
        if bottom:
            self.mesh.quad(*reversed(base), color, mat, (w / size, d / size))

    def cylinder(self, x, y, z, r, h, color, r2=None, n=10, caps=True, phase=0):
        if r2 is None:
            r2 = r
        angles = [math.tau * i / n + phase for i in range(n)]
        base = [self.p(x + math.cos(a) * r, y + math.sin(a) * r, z) for a in angles]
        top = [self.p(x + math.cos(a) * r2, y + math.sin(a) * r2, z + h) for a in angles]
        for i in range(n):
            j = (i + 1) % n
            if r2:
                self.mesh.quad(base[i], base[j], top[j], top[i], color)
            else:
                self.mesh.tri(base[i], base[j], top[j], color)
            if caps and i >= 2:
                self.mesh.tri(base[0], base[i], base[i - 1], color)
                if r2:
                    self.mesh.tri(top[0], top[i - 1], top[i], color)

    def arch(self, x, y, z, w, h, color, n=18):
        r = w / 2
        self.front(x, y, z, w, h - r, color)
        center = self.p(x, y, z + h - r)
        for k in range(n):
            a, b = k * math.pi / n, (k + 1) * math.pi / n
            self.mesh.tri(
                center,
                self.p(x + r * math.cos(a), y, h + z - r + r * math.sin(a)),
                self.p(x + r * math.cos(b), y, h + z - r + r * math.sin(b)),
                color,
            )

    def disc(self, x, y, z, r, color, n=24):
        center = self.p(x, y, z)
        for k in range(n):
            a, b = k * math.tau / n, (k + 1) * math.tau / n
            self.mesh.tri(
                center,
                self.p(x + r * math.cos(a), y, z + r * math.sin(a)),
                self.p(x + r * math.cos(b), y, z + r * math.sin(b)),
                color,
            )

    def bar(self, x, y, z, w, h, radians, color):
        c, s = math.cos(radians), math.sin(radians)
        self.mesh.quad(
            *(
                self.p(x + u * c - v * s, y, z + u * s + v * c)
                for u, v in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
            ),
            color,
        )
