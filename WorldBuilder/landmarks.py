"""Modelos específicos propios. Dimensiones de alzado inferidas por proporción, no levantamientos."""

import math

from . import ramon_y_cajal as cultural
from .mesh import WHITE, Frame
from .streetscape import topiary

IVORY = "ede7d8"
DARK = "33383a"
GLASS = "3b6580"
IRON = "404341"
GOLD = "bc9960"


def clock(f, x, y, z, r, light=True):
    if light:
        f.disc(x, y, z, r, "fff9e6", 40)
    for k in range(12):
        angle = k * math.pi / 6
        f.bar(
            x + r * 0.79 * math.cos(angle),
            y - 0.02,
            z + r * 0.79 * math.sin(angle),
            r * 0.24,
            0.054,
            angle,
            DARK,
        )
    for length, ang in [(0.5, 0.8), (0.74, 1.52)]:
        f.bar(
            x + r * length * 0.45 * math.cos(ang),
            y - 0.05,
            z + r * length * 0.45 * math.sin(ang),
            length * r,
            0.081,
            ang,
            DARK,
        )
    f.disc(x, y - 0.07, z, r * 0.085, DARK, 10)


def flags(f, x, y, z, count):
    for i in range(count):
        u = x + i * 1.03
        f.cylinder(u, y, z, 0.035, 3.8, IRON, n=6)
        f.cylinder(u, y, z + 3.8, 0.076, 0.12, GOLD, n=6)
        color = ["a62327", "af222d", "b42d38", "244581"][i]
        f.box(u - 0.32, y, z + 2.35, 0.61, 0.025, 1.32, color)
        if i == 1:
            f.front(u - 0.32, y - 0.022, z + 2.68, 0.61, 0.66, "e7ba32")


def planters(f):
    for j in range(5):
        yield f.sub(12.4 + j * 6.04, -1.34)


def townhall(f):
    # Frente de piedra con dos hileras de ocho huecos y volumen superior retranqueado.
    f.box(20.4, 1.15, -0.85, 40.5, 2.4, 6.12, "d9cebb", "stone", 5)
    f.box(20.4, 0.95, 5.2, 40.8, 3.05, 9.52, "f1efea", "stone", 4.2)
    f.box(20.4, -0.31, 4.77, 41.05, 1.03, 0.51, "3a3b3e")
    f.box(20.4, -0.65, 5.28, 41.05, 0.4, 0.06, "81807b")
    for j in range(1, 38):
        f.front(0.03 + j * 1.07, -0.583, 5.34, 0.017, 9.34, "b6b5b1")
    for j in range(1, 10):
        f.front(20.4, -0.588, 5.32 + j * 0.94, 40.8, 0.018, "aaa9a4")
    f.box(20.4, -0.06, 14.68, 40.87, 1.05, 0.14, "bdb5a8")
    f.box(20, 5, 14.72, 34.4, 10.8, 1.69, GLASS)
    f.box(20, 5, 16.42, 35.6, 11.63, 0.18, "444b52")
    f.box(20, 5, 16.59, 35.8, 11.9, 0.12, "c3c4b8")
    for x in range(3, 38, 2):
        f.box(x, -0.42, 14.75, 0.046, 0.054, 1.68, "354950")
    for row in range(2):
        for i in range(8):
            x = 15.0 + 3.04 * i
            h = 7.15 + 3.75 * row
            f.front(x, -0.59, h, 2.16, 2.05, "d1cebd")
            f.front(x, -0.621, h + 0.055, 2.01, 1.92, "223945")
            f.front(x, -0.65, h + 0.12, 1.88, 1.79, "6d9199")
            shutter = [0.09, 1.68, 0.22, 0.94, 0.05, 0.18, 1.72][(i + row * 2) % 7]
            if shutter < 0.3:
                f.front(x, -0.655, h + 0.11, 1.89, 1.79, ["466478", "3d5667", "526878"][(i + row) % 3])
                f.front(x + 0.58, -0.663, h + 0.11, 0.044, 1.74, "2a3840")
            f.box(x, -0.66, h + 1.91 - shutter, 1.91, 0.083, shutter, "b6c8c0")
            if shutter > 0.3:
                for j in range(10):
                    f.front(x, -0.715, h + 1.89 - (j + 0.5) * shutter / 10, 1.89, 0.016, "8b9994")
            f.box(x, -0.63, h - 0.04, 2.18, 0.27, 0.11, "d6d3c8")
    f.front(24.6, -0.08, 3.45, 28.06, 1.31, "274052")
    for x in range(11, 39):
        f.front(x, -0.1, 3.45, 0.053, 1.31, "172934")
    for j in range(5):
        x = 12.4 + j * 6.04
        f.box(x, -0.31, -0.3, 0.97, 0.94, 5.07, "e5dac4", "stone")
        f.front(x + 2.4, -0.091, 2.39, 0.93, 0.79, "24343f")
        f.front(x + 2.4, -0.1, 2.452, 0.826, 0.67, GLASS)
    # Pórtico despejado. El vidrio del acceso queda flanqueado por soportes cilíndricos.
    f.front(6.6, -0.61, 5.34, 4.91, 9.29, "346287")
    f.front(6.6, -0.09, -0.04, 4.67, 4.81, "202832")
    for i, x in enumerate((5.27, 6.16, 7.04, 7.93)):
        f.front(x, -0.114, 0.49, 0.84, 4.14, ["334950", "446167", "405966", "344c57"][i])
        f.box(x, -0.15, 0.51, 0.86, 0.054, 0.56, "323539")
        if i in (1, 2):
            f.box(x, -0.174, 1.79, 0.87, 0.06, 0.224, "87847d")
            f.box(x + (0.32 if i == 1 else -0.32), -0.234, 1.54, 0.038, 0.075, 0.78, "d5cdb9")
    for h in (1.07, 3.54, 4.53):
        f.box(6.6, -0.14, h, 4.09, 0.06, 0.059, "202832")
    for x in (4.59, 8.61):
        f.cylinder(x, -0.51, -0.44, 0.206, 5.21, "44494c", n=14)
        f.cylinder(x, -0.51, 4.59, 0.246, 0.18, "323840", n=14)
    for x in (2.42, 10.48):
        f.box(x, -0.107, 2.44, 0.94, 0.051, 0.57, "a68a51")
        for i in range(4):
            f.front(x, -0.135, 2.52 + 0.094 * i, 0.58 - 0.1 * (i % 2), 0.018, "665537")
    f.box(6.6, -1.93, 5.24, 5.55, 3.14, 1.37, "46444a")
    f.box(6.6, -1.68, 4.77, 5.47, 3.49, 0.47, "282933")
    bay = f.sub(6.6, -0.4, 0, 45)
    bay.box(-0.07, -0.07, 8.35, 3.4, 3.4, 5.65, "2d6088")
    bay.box(-0.07, -0.07, 13.97, 3.5, 3.5, 0.18, "aaa99b")
    for side in (bay, bay.sub(0, 0, turn=-90)):
        for x in (-0.8, 0, 0.8):
            side.box(x, -1.795, 8.36, 0.029, 0.035, 5.6, "20344b")
    for h in (9.85, 11.35, 12.85):
        bay.box(-0.07, -0.07, h, 3.42, 3.42, 0.041, "234160")
    f.box(22.5, -0.69, 5.55, 3.44, 0.32, 1.69, "d4d0c0")
    f.front(22.5, -0.86, 5.63, 3.28, 1.53, "242e34")
    flags(f, 1.12, -0.76, 13.64, 4)
    # Ala norte de la plaza. Huecos estimados del lateral y junta de la esquina de vidrio.
    wing = f.sub(40.85, 0, 0, -90)
    wing.box(4.05, 0.26, 4.87, 8.35, 0.76, 0.37, IRON)
    wing.front(4.09, -0.21, 2.52, 7.79, 2.29, "395868")
    wing.box(4.05, 0.01, 14.48, 8.4, 0.51, 0.24, "766f64")
    for x in [1.71, 4.12, 6.53]:
        for h in [6.8, 10.64]:
            wing.front(x, -0.29, h, 1.77, 2.16, "d0cfc5")
            wing.front(x, -0.305, h + 0.06, 1.62, 2.02, "355265")
            wing.front(x, -0.33, h + 0.56, 1.54, 1.44, "9faca5")
    for x in (42.54, 45.55, 48.56, 51.57):
        for h in (6.8, 10.64):
            f.front(x, -8.04, h, 1.9, 2.05, "305163")
            f.front(x, -8.06, h + 0.31, 1.83, 1.66, "a2b3ad")
        f.box(x, -7.76, -0.55, 0.47, 0.77, 5.51, "dad1bd", "stone")
    f.box(47, -7.83, 4.96, 12.16, 0.65, 0.27, "504e4a")
    f.front(47, -7.97, 2.1, 11.67, 2.75, "344958")
    # Torre blanca y bastidor metálico abierto, visible desde la plaza.
    tx = 7.2
    f.box(tx, 5.6, 16.72, 6.75, 5.85, 1.47, "4b7f9b")
    f.box(tx, 5.64, 18.19, 3.52, 3.4, 12.94, "f7f5ef", "stone", 4.05)
    for k in range(4):
        side = f.sub(tx, 5.64, 0, 90 * k)
        for u in (-3.15, 3.15):
            side.box(u, -3.15, 18.19, 0.084, 0.085, 7.89, IRON)
        for h in (18.28, 20.36, 22.43, 24.49, 25.41):
            side.box(0, -3.15, h, 6.43, 0.14, 0.12, IRON)
        for h in (18.6, 18.9, 19.2, 24.84, 25.15):
            side.box(0, -3.15, h, 6.35, 0.055, 0.038, IRON)
        clock(side, 0, -1.724, 29.24, 1.12, False)
    f.box(tx, 5.64, 24.31, 6.53, 6.53, 0.145, IRON)
    for u, h in [(-1, 1.5), (0.1, 0.86), (0.84, 1.14)]:
        f.cylinder(tx + u, 5.6, 31.12, 0.034, h, IRON, n=5)


def sash(f, x, y, z, w, height):
    f.front(x, y, z, w, height, "e9e5d7")
    f.front(x, y - 0.017, z + 0.07, w - 0.14, height - 0.14, "41606b")
    f.front(x, y - 0.03, z + 0.087, 0.065, height - 0.17, IVORY)
    for k in (0.32, 0.65):
        f.front(x, y - 0.03, z + k * height, w - 0.14, 0.069, IVORY)
    f.box(x, y - 0.04, z - 0.063, w + 0.07, 0.21, 0.09, "ddd9ca")


def gallery(f, width, top, split, low, levels, right):
    """Dos fachadas contiguas de ladrillo, moduladas entre las pilastras del cruce."""
    ivory = "eae2cf"
    count = max(3, round(width / 3.3))
    step = width / count
    f.front(width / 2, -0.01, low, width, split - low, ivory, "stone", (width / 4, (split - low) / 4))
    f.box(width / 2, -0.057, top - 0.11, width + 0.08, 0.22, 0.23, ivory)
    f.box(width / 2, -0.065, split - 0.13, width, 0.24, 0.18, "f5eddb")
    level = (top - split) / (levels - 1)
    for j in range(count):
        x = (j + 0.5) * step
        f.front(x, -0.035, max(low, -0.38), step - 0.49, split - 0.16, "274747" if j % 3 else "2c393f")
        f.front(x, -0.054, split - 1.11, step - 0.6, 0.58, "52777a")
        f.box(x, -0.068, split - 1.16, step - 0.47, 0.06, 0.067, "e0d9c5")
        f.box(x, -0.046, low, 0.071, 0.09, split - low - 0.12, "d0cfc4")
        outer = j == (count - 1 if right else 0)
        if outer:
            f.front(x, -0.12, split - 0.1, step, top - split, IVORY, "stone", (0.8, (top - split) / 4))
            continue
        for row in range(levels - 1):
            z = split + row * level
            sash(f, x, -0.09, z + level * 0.17, min(1.58, step - 0.5), level * 0.66)
            f.box(x, -0.056, z + level * 0.85, min(1.69, step - 0.4), 0.18, 0.18, "faf4e5")
    for row in range(1, levels - 1):
        f.box(width / 2, -0.09, split + row * level - 0.14, width, 0.25, 0.23, "f9f3e7")


def mirador(mesh, row, top, split, levels):
    """Cuerpo curvo en vuelo y coronación abierta apoyada sobre la cubierta."""
    x, y = row["end"]

    def normal(target):
        span = math.dist((x, y), target)
        return (target[0] - x) / span, (target[1] - y) / span

    u, v = normal(row["start"])
    p, q = normal(row["next"])
    base = Frame(mesh, (x, y), (v + q, -u - p))
    center = base.sub(0, 1.56)
    count = 16
    phase = math.pi / count
    radius = 2.26
    center.cylinder(0, 0, split - 0.28, radius, top - split + 0.42, IVORY, n=count, phase=phase)
    level = (top - split) / (levels - 1)
    for j in range(levels):
        h = split + level * j
        center.cylinder(0, 0, h - 0.24, 2.38, 0.14, "ded4bf", 2.4, n=count, phase=phase)
        center.cylinder(0, 0, h - 0.10, 2.43, 0.14, "f9f3e4", n=count, phase=phase)
    for i in range(-3, 4):
        face = center.sub(0, 0, turn=i * 360 / count)
        for j in range(levels - 1):
            z = split + j * level
            if i % 2 == 0:
                sash(face, 0, -radius, z + 0.37, 0.842, 0.69 * level)
            else:
                for k in range(1, 6):
                    face.front(0, -radius + 0.022, z + k * level / 6, 0.85, 0.035, "bc9e85")
    # El octógono no toca el suelo ni cambia la huella o el campo de paso.
    for i in range(8):
        col = center.sub(0, 0, turn=i * 45)
        for h, r, d, color in [
            (0.12, 0.136, 0.18, IVORY),
            (0.3, 0.071, 2.92, IRON),
            (3.22, 0.116, 0.15, GOLD),
        ]:
            col.cylinder(0, -1.92, top + h, r, d, color, n=8)
        a, b = col.p(0, -1.92, top), col.p(1.92 / math.sqrt(2), -1.92 / math.sqrt(2), top)
        beam = Frame(mesh, a[:2], (b[0] - a[0], b[1] - a[1]), top)
        span = math.dist(a, b)
        beam.box(span / 2, 0, 3.35, span + 0.13, 0.21, 0.235, "e9e3d3")
        beam.box(span / 2, 0, 3.56, span + 0.16, 0.28, 0.075, "c8b59b")
        for h in (0.61, 1.14):
            beam.box(span / 2, 0, h, span, 0.039, 0.036, IRON)


def pitched(f, x, y, z, w, d, rise):
    a, b, c, d0 = [
        f.p(x + dx, y + dy, z)
        for dx, dy in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))
    ]
    left, right = f.p(x, y - d / 2, z + rise), f.p(x, y + d / 2, z + rise)
    f.mesh.quad(a, left, right, d0, WHITE, "roof", (w / 6, d / 4))
    f.mesh.quad(left, b, c, right, WHITE, "roof", (w / 6, d / 4))
    f.mesh.tri(a, b, left, "ddd2b9", "masonry", [(0, 1), (3, 1), (1.5, 0)])
    f.mesh.tri(c, d0, right, "d7c6a9", "masonry", [(0, 1), (3, 1), (1.5, 0)])


def cathedral(f):
    # Testero occidental, nave y contrafuertes del templo.
    f.box(12.4, 4, -0.8, 24.7, 8.6, 17.92, "eadbc3", "masonry", 4.7)
    f.box(12.5, 28, 16.95, 23.2, 54.1, 1.2, "d6c1a8", "masonry", 4.2)
    pitched(f, 12.5, 28.5, 18.12, 24.12, 55.25, 4.08)
    for k in range(2):
        side = f.sub(0 if k == 0 else 25.3, 32, 0, -90 if k == 0 else 90)
        for i in range(5):
            u = (i - 2) * 9.94
            side.box(u - 4.45, 0, -0.8, 1.34, 2, 18.86, "dbccb5", "masonry")
            side.arch(u, -0.76, 10.5, 2.79, 5.78, "bfac91")
            side.arch(u, -0.81, 10.63, 2.38, 5.39, "38434a")
            side.front(u, -0.844, 10.7, 0.1, 5.13, "ad997f")
            for j in range(4):
                side.front(u, -0.85, 11.7 + j * 0.98, 2.3, 0.09, "ad997f")
    for x, height in [(4.1, 30.6), (20.78, 19.28)]:
        f.box(x, 3.4, -0.9, 8.04, 8.3, height + 0.9, WHITE, "ladrillo", 4.3)
        f.box(x, 3.3, -0.83, 8.3, 8.47, 3.1, "cdbda8", "masonry", 4.6)
        for i in range(19):
            f.front(x, -0.793, 2.38 + i * 0.81, 4.28, 0.681, "ebdbbf", "masonry", (1.41, 0.2))
        for h in [8.44, height - 0.45, height - 0.2, height]:
            f.box(x, 3.3, h, 8.46, 8.68, 0.18, "c48a68")
    # Perfil curvo del cuerpo sur y tímpano de acceso.
    for j in range(13):
        x = 17.1 + j * 0.61
        h = 19.43 + 0.98 * math.sin(math.pi * j / 12) ** 2
        f.box(x, 0, 19.41, 0.63, 1.56, max(0.05, h - 19.4), "bc7e5d")
        f.box(x, 0, h, 0.65, 1.93, 0.16, "dba984")
    # Arcos del campanario y chapitel pizarroso.
    for ang in [0, 90, 180, 270]:
        b = f.sub(4.1, 3.4, 0, ang)
        y = -4.22
        for u in [-1.4, 1.4]:
            b.arch(u, y, 24.46, 1.72, 3.24, "9a6745")
            b.arch(u, y - 0.04, 24.59, 1.43, 2.92, "302825")
            b.cylinder(u, y - 0.14, 25, 0.48, 1, "988762", 0.18, n=8)
            b.box(u, y - 0.14, 26.29, 1.34, 0.19, 0.25, IRON)
        clock(b, 0, y - 0.06, 28.67, 1.18)
    for h, r, r2, d in [
        (30.82, 3.61, 1.98, 3.37),
        (34.19, 2.13, 2.13, 0.37),
        (34.56, 1.73, 1.73, 2.52),
        (37.08, 1.98, 1.83, 0.41),
        (37.49, 1.71, 1.14, 1.57),
        (39.06, 1.33, 1.33, 0.26),
        (39.32, 1.12, 0.94, 1.28),
        (40.6, 1.25, 1.15, 0.22),
        (40.82, 1.08, 0.12, 4.48),
    ]:
        f.cylinder(4.1, 3.4, h, r, d, "3d4752", r2, n=8, phase=math.pi / 8)
    for i in range(8):
        s = f.sub(4.1, 3.4, 0, i * 45)
        s.arch(0, -1.63, 34.71, 0.89, 2.13, "151c23")
        s.box(0.61, -1.62, 34.55, 0.14, 0.14, 2.45, "777b7b")
    f.cylinder(4.1, 3.4, 45.21, 0.29, 0.45, GOLD, n=8)
    f.cylinder(4.1, 3.4, 45.66, 0.043, 2.47, IRON, n=6)
    f.box(4.1, 3.4, 47.32, 1.48, 0.065, 0.09, IRON)
    # Portada, pilastras, óculo y cruz de piedra. No se replica el escudo.
    f.box(12.45, -0.49, -0.5, 8.56, 0.91, 12.71, "f0e2c9", "stone", 3.9)
    f.arch(12.45, -1, 0, 5.53, 7.7, "baab94")
    f.arch(12.45, -1.04, 0, 5.02, 7.38, "dfcdb2")
    f.arch(12.45, -1.07, 0.1, 4.63, 7.09, "44312a")
    for i in range(13):
        f.front(10.43 + i * 0.34, -1.12, 0.13, 0.024, 4.87, "6e4934")
    for x in (8.74, 9.35, 15.53, 16.14):
        f.box(x, -1.18, -0.34, 0.55, 0.44, 8.5, "e0d4c3")
        f.box(x, -1.17, 7.54, 0.8, 0.69, 0.65, IVORY)
        f.box(x, -1.12, 0.01, 0.86, 0.75, 1.54, "d5c6b1")
    f.box(12.45, -1.02, 7.84, 9.1, 1.58, 0.48, IVORY)
    f.arch(12.45, -1, 8.26, 6.04, 5.55, IVORY)
    f.arch(12.45, -1.04, 8.51, 4.89, 4.75, "d3c4ad")
    f.disc(12.45, -1.08, 11.03, 1.04, IVORY)
    f.disc(12.45, -1.13, 11.03, 0.74, "b6a48c")
    f.box(12.45, 1.27, 21.99, 0.23, 0.22, 2.15, IVORY)
    f.box(12.45, 1.24, 23.32, 1.27, 0.25, 0.19, IVORY)


def auditorium(f):
    f.box(15, 1, -1.3, 30, 2.64, 16.6, "e5cead", "stone", 7.3)
    f.box(24.4, 3, 14.65, 11.3, 7.3, 4.24, "eedab8", "stone", 8)
    for h in [14.55, 14.8, 15.13]:
        f.box(15, -0.41, h, 30, 0.33, 0.13, "cab090")
    for x in [3.5, 9.36, 15.2, 21.59, 27.2]:
        for n in range(3):
            f.box(
                x,
                -0.33 - n * 0.04,
                5.87 + n * 0.32,
                4.91 - 0.63 * n,
                0.13,
                8.05 - n * 0.64,
                ["c2ac8c", "e9d7bb", "dec5a4"][n],
            )
        for r, y, col in [(1.26, -0.56, "c3a784"), (1.17, -0.59, "f0dbbb"), (1.03, -0.611, "dec6a8")]:
            f.disc(x, y, 11.76, r, col)
        f.front(x, -0.55, 6.33, 2.38, 3.84, "c5a989")
        f.front(x, -0.58, 6.44, 2.18, 3.62, "ead5b6")
    f.box(15, 0, -0.5, 30, 1.82, 5.78, "b3ada3", "stone", 6)
    for h in range(1, 10):
        f.front(15, -0.926, h * 0.48, 30, 0.043, "6b594f")
    # El rótulo se lee en la pieza de granito curva. El público entra por el bloque de ladrillo.
    for x in (2.37, 8.86):
        for h in (6.62, 9.81):
            f.front(x, -0.65, h, 1.08, 1.27 if x < 4 else 0.54, "354453")
            f.box(x, -0.696, h - 0.085, 1.17, 0.22, 0.1, "dbc8a7")
    f.front(15, -0.966, 1.15, 1.42, 2.4, "494c4a")
    f.disc(15, -0.99, 3.8, 0.11, IRON, 12)
    for i in range(8):
        f.box(15.06, -2.974 + i * 0.239, -0.43, 2.91, 0.255, 0.57 + i * 0.145, "c6bfb7")
    f.box(15.06, -1.11, 1.1, 2.92, 0.31, 0.17, "ccc3b3")
    for x in [13.72, 16.33]:
        cultural.tube(f, x, -3.04, 1.09, x, -1.26, 2.12, 0.035)
        for k in (0, 3, 7):
            f.cylinder(x, -2.973 + k * 0.24, 0.11 + k * 0.145, 0.032, 1.02, IRON, n=7)
    for x in (1.73, 3.75, 5.77, 7.79, 9.81, 11.83):
        f.cylinder(x, -1.09, 0, 0.03, 1.12, IRON, n=8)
        f.box(x + 1.01, -1.09, 1.08, 2.06, 0.059, 0.064, IRON)
        f.box(x + 1.01, -1.09, 0.17, 2.06, 0.06, 0.055, IRON)
        for s in (-1, 1):
            f.bar(x + 1.01, -1.13, 0.61, 2.18, 0.039, s * 0.416, IRON)
    for h in (18.43, 18.64, 18.84):
        f.box(24.37, 2.89, h, 11.45, 7.53, 0.11, "d9bfa4")
    for x in (21.5, 26.8):
        f.front(x, -0.71, 16.62, 1.93, 1.45, "bba283")
        f.front(x, -0.72, 16.72, 1.73, 1.27, "ead7bf")

    # Arco muy tendido. UV continuas, sin replicar marcas del edificio.
    def face(t, z):
        return f.p(23.01 + 6.46 * t, -2.72 + 0.97 * t * t, z)

    for i in range(18):
        a, b = i / 9 - 1, (i + 1) / 9 - 1
        for z, h, c in [(-0.75, 6.65, "c3b9ab"), (5.9, 0.185, "b3ada3")]:
            f.mesh.quad(face(a, z), face(b, z), face(b, z + h), face(a, z + h), c)
        for k in range(1, 11):
            z = k * 0.52
            f.mesh.quad(
                *(
                    tuple(s + d for s, d in zip(face(t, v), (f.dy * 0.012, -f.dx * 0.012, 0), strict=True))
                    for t, v in ((a, z), (b, z), (b, z + 0.034), (a, z + 0.034))
                ),
                "886e63",
            )

        def cap(t):
            return f.p(23.01 + 6.46 * t, 0.32, 6.085)

        f.mesh.quad(face(a, 6.085), face(b, 6.085), cap(b), cap(a), "cfc6ba")
        if 2 <= i <= 15:

            def sign(t, h):
                x, y, z = face(t, h)
                return x + f.dy * 0.034, y - f.dx * 0.034, z

            f.mesh.quad(
                sign(a, 3.34),
                sign(b, 3.34),
                sign(b, 5.71),
                sign(a, 5.71),
                WHITE,
                "theatre",
                (1 / 14, 1),
                ((i - 2) / 14, 0),
            )
    for t in (-1, 1):
        a, b = face(t, -0.75), f.p(23.01 + 6.46 * t, 0.32, -0.75)
        ends = [a, b, f.p(23.01 + 6.46 * t, 0.32, 6.085), face(t, 6.085)]
        f.mesh.quad(*ends[::t], "c3b9ab")
    flags(f, 20.11, -1.09, 6.085, 3)


# El tramo libre de r13844099 mide 5,42 m entre la esquina y w405341898.
# La cota y los huecos son aproximaciones propias. No se prolonga la puerta por el lateral.
HOSPITAL_WIDTH = 5.42
THRESHOLD_DEPTH = 0.26


def hospital(f):
    """Testero occidental entre los dos vértices del frente corto."""
    x = HOSPITAL_WIDTH / 2
    cream, stone, brick = "f1d7b6", "a49a8c", "ac6045"
    iron = "30363b"
    f.box(x, 0.04, -0.48, HOSPITAL_WIDTH, 0.18, 8.86, cream)
    f.box(x, -0.135, -0.15, 2.12, THRESHOLD_DEPTH - 0.01, 0.21, "b5a69a", "stone")
    for side in (-1, 1):
        # Dos paños de granito con tres hiladas y esquinas de ladrillo alterno.
        for j in range(3):
            f.box(x + side * 1.86, -0.063, -0.46 + j * 0.49, 1.693, 0.102, 0.478, stone, "stone", 1.95)
        for i in range(64):
            width = 0.46 if (i // 4) % 2 else 0.78
            f.front(
                x + side * (x - width / 2),
                -0.077,
                1.01 + i * 0.1,
                width,
                0.082,
                (brick, "9e573f", "b87052")[i % 3],
            )
        for k in range(22):
            width = 0.37 + (k // 4) % 2 * 0.17
            f.front(x + side * (1.01 + width / 2), -0.128, 0.05 + k * 0.098, width, 0.083, brick)

    # Dovelas radiales y dos hojas de madera con plafones y montantes en relieve.
    f.arch(x, -0.115, 0.04, 2.06, 3.19, "322221")
    f.arch(x, -0.13, 0.066, 1.90, 3.08, "73472e")
    for j in range(35):
        angle = math.pi * (j + 0.5) / 35
        radius = 1.217
        f.bar(
            x + radius * math.cos(angle),
            -0.139,
            2.20 + radius * math.sin(angle),
            0.415,
            0.091,
            angle,
            (brick, "a65b41", "91472e")[j % 3],
        )
    for side in (-1, 1):
        for col in (0.25, 0.69):
            c = x + side * col
            for j in range(5):
                h = 0.15 + j * 0.398
                f.box(c, -0.149, h, 0.372, 0.05, 0.328, "522d20")
                f.box(c, -0.178, h + 0.03, 0.314, 0.02, 0.264, "875137")
                f.front(c, -0.19, h + 0.07, 0.242, 0.188, "693d29")
        for h in (0.07, 2.14):
            f.box(x + side * 0.481, -0.16, h, 0.94, 0.064, 0.069, "533022")
        f.disc(x + side * 0.16, -0.205, 1.15, 0.062, GOLD, 14)
    f.box(x, -0.164, 0.065, 0.046, 0.078, 3.045, "412619")
    for j in range(1, 8):
        angle = math.pi * j / 8
        f.bar(
            x + 0.52 * math.cos(angle), -0.17, 2.195 + 0.52 * math.sin(angle), 0.77, 0.031, angle, "45281b"
        )
    # Balcón de forja en voladizo sobre tres tornapuntas.
    for side in (-1, 1):
        for j in range(24):
            width = 0.32 + 0.17 * ((j // 4) % 2)
            f.front(x + side * (0.694 + width / 2), -0.084, 4.12 + j * 0.112, width, 0.091, brick)
    for j in range(-10, 11):
        f.bar(x + j * 0.089, -0.087, 6.99, 0.49, 0.069, math.pi / 2 - j * 0.037, brick)
    f.front(x, -0.106, 4.09, 1.435, 2.67, "29343a")
    for side in (-1, 1):
        f.front(x + side * 0.337, -0.128, 4.14, 0.63, 2.54, "708388")
        for j in range(4):
            f.front(x + side * 0.337, -0.133, 4.22 + j * 0.61, 0.514, 0.535, "455d62")
            f.front(x + side * 0.337, -0.144, 4.25 + j * 0.61, 0.454, 0.465, "64787a")
    f.box(x, -0.48, 4.018, 2.14, 0.91, 0.14, iron)
    for j in (-1, 0, 1):
        support = f.sub(x + j * 0.97, -0.08, 0, -90)
        support.bar(0.39, 0, 3.825, 0.78, 0.057, 0.53, iron)
        support.bar(0.39, 0.04, 3.825, 0.78, 0.057, 0.53, iron)
        support.box(0.05, 0, 3.48, 0.085, 0.07, 0.58, iron)
    for i in range(-8, 9):
        f.box(x + i * 0.128, -0.907, 4.146, 0.027, 0.039, 0.91, iron)
    for side in (-1, 1):
        for i in range(6):
            f.box(x + side * 1.024, -0.17 - i * 0.121, 4.146, 0.031, 0.031, 0.91, iron)
        f.box(x + side * 1.024, -0.502, 5.04, 0.05, 0.86, 0.064, iron)
    for z in (4.28, 4.97, 5.04):
        f.box(x, -0.908, z, 2.11, 0.06, 0.05, iron)
    for h, w in ((7.59, 5.47), (7.72, 5.58), (8.26, 5.64)):
        f.box(x, -0.078, h, w, 0.26, 0.115, "d6ac81")

    # Espadaña mixtilínea con frente, albardilla y reverso visibles desde la calle.
    def crest(u):
        a = abs(u)
        if a < 0.68:
            return 10.74
        if a < 2.06:
            t = (a - 0.68) / 1.38
            return 10.74 - 1.12 * math.sin(1.84 * t)
        return 10.74 - 1.12 * math.sin(1.84) - 1.30 * ((a - 2.06) / (x - 2.06)) ** 2

    for j in range(54):
        u, v = (x + (i / 54 - 0.5) * HOSPITAL_WIDTH for i in (j, j + 1))
        a, b = crest(u - x), crest(v - x)
        for depth, tint, rear in ((-0.09, cream, False), (0.29, "d8b89c", True)):
            corners = [f.p(u, depth, 8.35), f.p(v, depth, 8.35), f.p(v, depth, b), f.p(u, depth, a)]
            f.mesh.quad(*(corners[::-1] if rear else corners), tint)
        f.mesh.quad(
            f.p(u, -0.128, a - 0.083),
            f.p(v, -0.128, b - 0.083),
            f.p(v, -0.128, b),
            f.p(u, -0.128, a),
            "b88361",
        )
        f.mesh.quad(f.p(u, -0.14, a), f.p(v, -0.14, b), f.p(v, 0.337, b), f.p(u, 0.337, a), "bf7d55")
    f.arch(x, -0.116, 8.56, 1.076, 1.787, brick)
    f.arch(x, -0.127, 8.60, 0.79, 1.445, "744d3e")
    f.cylinder(x, -0.147, 8.58, 0.189, 0.89, "efe8d8", 0.104, n=10)
    f.disc(x, -0.245, 9.59, 0.138, "ebe2d3")
    for side in (-1, 1):
        f.cylinder(x + side * 2.016, 0.096, 9.63, 0.107, 0.35, "dbba95", 0.025, n=8)
    f.box(x, 0.048, 10.72, 0.052, 0.055, 0.69, iron)
    f.box(x, 0.048, 11.168, 0.39, 0.055, 0.052, iron)


def hospital_wing(mesh, terrain, model):
    """Dos lienzos con su orientación real y una cornisa continua sobre la rasante."""
    wall = [*model["wing"], model["anchor"]]
    top = terrain.at(*model["anchor"])
    for a, b in zip(wall, wall[1:], strict=False):
        span = math.dist(a, b)
        f = Frame(mesh, a, (b[0] - a[0], b[1] - a[1]), top)
        f.front(span / 2, -0.022, -3.5, span, 11.86, "edcfae")
        f.front(span / 2, -0.032, -3.5, span, 7.36, "f1dbbd")
        f.box(span / 2, -0.022, 8.15, span, 0.31, 0.18, "a96b4a")
        f.box(span / 2, -0.044, 8, span, 0.22, 0.084, "805a43")
        f.front(span / 2, -0.046, 4.01, span, 0.07, "bd8066", "ladrillo", (span / 3, 0.03))
        # La pendiente varía unos dos metros de un extremo al otro. Evitar zócalos flotantes.
        n = math.ceil(span / 1.5)
        for i in range(n):
            x0, x1 = i * span / n, (i + 1) * span / n
            h = [terrain.at(*f.p(u, 0, 0)[:2]) - top + 0.93 for u in (x0, x1)]
            mesh.quad(
                f.p(x0, -0.052, h[0] - 1.71),
                f.p(x1, -0.052, h[1] - 1.71),
                f.p(x1, -0.052, h[1]),
                f.p(x0, -0.052, h[0]),
                "a1998d",
                "stone",
                (1.2, 0.92),
            )
        count = round(span / 4.15)
        for i in range(count):
            u = (i + 0.42) * span / count
            for z, width, height in ((1.27, 0.47, 1.08), (4.57, 1.16, 2.13)):
                f.front(u, -0.052, z, width + 0.13, height + 0.14, "bd8460")
                f.front(u, -0.078, z + 0.06, width, height, "333735")
                f.front(u, -0.096, z + 0.12, width - 0.1, height - 0.115, "5b6661")
                f.box(u, -0.101, z - 0.025, width + 0.21, 0.208, 0.115, "b7a089")
                for j in range(1, 7):
                    f.front(u + (j / 7 - 0.5) * width, -0.14, z + 0.07, 0.023, height, IRON)
                for k in (0.25, 0.6):
                    f.front(u, -0.145, z + height * k, width, 0.034, IRON)
        drain = span - 0.37
        low = terrain.at(*f.p(drain, 0, 0)[:2]) - top - 0.14
        f.cylinder(drain, -0.114, low, 0.056, 8.325 - low, "514a42", n=8)
        if b == model["anchor"]:
            for j in range(64):
                width = 0.46 if (j // 4) % 2 else 0.78
                f.front(span - width / 2, -0.085, 1.01 + j * 0.1, width, 0.082, "a3583f")


RECIPES = {
    "townhall": townhall,
    "cathedral": cathedral,
    "theatre": cultural.culture,
    "station": cultural.station,
    "hospital": hospital,
}


def create(mesh, terrain, model, *, mass=None):
    point = model["anchor"]
    f = Frame(mesh, point, model["right"], terrain.at(*point))
    if model["recipe"] == "theatre":
        cultural.culture(Frame(mass or mesh, point, model["right"], f.z), terrain, model, mesh)
        a, b = model["auditorium"]
        auditorium(cultural.between(mass or mesh, a, b, terrain.at(*a)))
        return
    if model["recipe"] == "station":
        cultural.station(Frame(mass or mesh, point, model["right"], f.z), model)
        return
    if mass is not None and model["recipe"] in ("townhall", "hospital"):
        RECIPES[model["recipe"]](Frame(mass, point, model["right"], f.z))
    else:
        RECIPES[model["recipe"]](f)
    if model["recipe"] == "townhall":
        for j, pot in enumerate(planters(f)):
            pot.z = terrain.at(pot.x, pot.y)
            topiary(pot, j * 61)
    if model["recipe"] == "hospital":
        hospital_wing(mesh, terrain, model)
