"""Texturas originales periódicas. No se leen fotos, ortofotos ni ficheros de terceros."""

import io
import random
import re
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .core import ROOT, Invalid, read

SIZE = 512
SHOP_ROWS = 8
SHOP_FILE = ROOT / "Assets/Original/comercios.json"


def commercial_catalogue():
    data = read(SHOP_FILE)
    rows = data["facades"]
    if data["schema"] != 1 or data["usage"] != "fictional" or len(rows) != SHOP_ROWS:
        raise Invalid("Revisar el catálogo y su uso autorizado")
    if len({s["id"] for s in rows}) != len(rows):
        raise Invalid("ID comercial duplicado")
    for s in rows:
        if not re.fullmatch(r"#[a-fA-F0-9]{6}", s["color"]) or not all(
            re.fullmatch("[A-ZÁÉÍÓÚ0-9 ]{1,24}", s[key]) for key in ("name", "subtitle")
        ):
            raise Invalid("Rótulo incompatible con el alfabeto o los colores del piloto")
    return rows


def tint(color, t):
    return tuple(max(0, min(255, c + t)) for c in color)


def courses(draw, base, w, h, joint=2, spread=7, stagger=True):
    rng = random.Random(995)
    draw.rectangle((0, 0, SIZE, SIZE), fill=tint(base, -28))
    for j in range(SIZE // h):
        off = -w // 2 if stagger and j % 2 else 0
        for i in range(SIZE // w):
            tone = tint(base, rng.randrange(-spread, spread + 1))
            for x in [off + i * w, off + i * w + SIZE]:
                draw.rectangle((x + joint, j * h + joint, x + w - 1, (j + 1) * h - 1), fill=tone)
                draw.line((x + joint, j * h + joint, x + w - 1, j * h + joint), fill=tint(tone, 12))


def pane(d, x0, y0, x1, y1, tone, index=0):
    d.rectangle((x0 - 6, y0 - 7, x1 + 6, y1 + 4), fill="#8d7e70")
    d.rectangle((x0 - 4, y0 - 5, x1 + 4, y1 + 3), fill="#f3ecdb")
    d.rectangle((x0, y0, x1, y1), fill="#30383e")
    d.rectangle((x0 + 4, y0 + 4, x1 - 4, y1 - 4), fill=tone)
    w = x1 - x0
    h = y1 - y0
    d.polygon(
        [(x0 + 5, y0 + 4), (x1 - 4, y0 + 4), (x1 - 4, y0 + 0.26 * h), (x0 + 4, y0 + 0.59 * h)],
        fill="#758b94",
    )
    d.polygon(
        [
            (x0 + 5, y1 - 5),
            (x0 + 5, y0 + h * 0.55),
            (x0 + w * 0.17, y0 + h * 0.6),
            (x0 + w * 0.17, y0 + h * 0.4),
            (x0 + w * 0.35, y0 + h * 0.38),
            (x0 + w * 0.35, y0 + h * 0.65),
            (x1 - 4, y0 + h * 0.53),
            (x1 - 4, y1 - 4),
        ],
        fill="#3c484b",
    )
    d.rectangle((x0 + w * 0.49, y0, x0 + w * 0.51, y1), fill="#e1dfd5")
    d.rectangle((x0 - 7, y1, x1 + 7, y1 + 5), fill="#e3dace")
    d.rectangle((x0 - 7, y1 + 6, x1 + 7, y1 + 9), fill="#817569")
    roll = int(h * [0.15, 0.42, 0.09, 0.75, 0.22, 0.025, 0.02, 0.4][index % 8])
    if roll:
        d.rectangle((x0, y0, x1, y0 + roll), fill="#e6e2d5")
        for y in range(y0 + 2, y0 + roll, 4):
            d.line((x0, y, x1, y), fill="#b1ada1")
        d.line((x0, y0 + roll, x1, y0 + roll), fill="#343839", width=3)


def facade(d, kind):
    if kind == "brick":
        courses(d, (221, 153, 119), 32, 8, 1, 16)
    elif kind == "ochre":
        d.rectangle((0, 0, 512, 512), fill="#f7deb6")
    else:
        courses(d, (237, 232, 218), 128, 64, 1, 3, False)
    for j in range(2):
        top = 256 * j
        d.rectangle((0, top, 512, top + 9), fill="#ab998e")
        d.rectangle((0, top + 242, 512, top + 253), fill="#fbedd7")
        d.line((0, top + 254, 512, top + 254), fill="#716153", width=2)
        for i in range(2):
            x = i * 256 + 128
            bottom = top + (211 if kind == "ochre" else 168)
            w = 50 if kind == "ochre" else 70
            pane(d, x - w, top + 47, x + w, bottom, "#668191", 2 * j + i + (0 if kind == "brick" else 3))
            if kind == "ochre":
                d.rectangle((x - 77, top + 211, x + 77, top + 222), fill="#c9baa5")
                d.rectangle((x - 77, top + 223, x + 77, top + 231), fill="#97816a")
                for k in range(-72, 73, 9):
                    d.line((x + k, top + 145, x + k, top + 211), fill="#30383b", width=3)
                for k in (141, 145, 198, 207):
                    d.line((x - 74, top + k, x + 74, top + k), fill="#293235", width=3)


def label(d, xy, text, size, fill):
    # La fuente compacta de Pillow carece de vocales acentuadas. Dibujar la tilde por separado
    # evita depender de las fuentes instaladas en la máquina o de archivos externos.
    font = ImageFont.load_default(size=size)
    plain = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    d.text(xy, plain, font=font, fill=fill, anchor="mm", stroke_width=int(size >= 16))
    left = xy[0] - font.getlength(plain) / 2
    for i, c in enumerate(text):
        if c in "ÁÉÍÓÚ":
            x = left + font.getlength(plain[:i]) + font.getlength(plain[i]) / 2
            y = xy[1] + font.getbbox(plain[i], anchor="mm")[1] - max(2, round(size * 0.0625))
            d.line(
                (x - size * 0.04, y, x + size * 0.095, y - max(2, round(size * 0.11))),
                fill=fill,
                width=max(2, round(size * 0.075)),
            )


def shop(d, names):
    # Atlas vertical con bandas sin letras compartidas entre los módulos.
    for i, (name, small, color) in enumerate(names):
        y = i * 256
        d.rectangle((5, y + 32, 507, y + 251), fill="#443f38")
        for x, w in [(12, 170), (192, 108), (308, 192)]:
            d.rectangle((x, y + 69, x + w, y + 240), fill="#1d2d33")
            d.rectangle((x + 5, y + 75, x + w - 5, y + 232), fill="#4f6567")
            d.polygon(
                [(x + 5, y + 77), (x + w - 5, y + 77), (x + w - 5, y + 101), (x + 5, y + 143)],
                fill="#83959a",
            )
            d.line((x + 6, y + 154, x + w - 6, y + 154), fill="#baad94", width=3)
            if w > 110:
                for k in range(5):
                    a = x + 14 + k * (w - 20) // 5
                    d.rectangle(
                        (a, y + 173 + k % 2 * 8, a + 18, y + 209),
                        fill=["#d9b670", "#f8dca6", "#a45c3c"][k % 3],
                    )
                d.rectangle((x + 6, y + 212, x + w - 6, y + 224), fill="#9a7e61")
            else:
                d.rectangle((x + 12, y + 158, x + 18, y + 187), fill="#ded7c9")
        d.rectangle((4, y + 12, 508, y + 64), fill=color)
        d.rectangle((5, y + 64, 507, y + 75), fill="#292c2c")
        label(d, (256, y + 31), name, 27, "#fff1cf")
        label(d, (256, y + 54), small, 11, "#f8deb4")


def surface(name):
    im = Image.new("RGB", (SIZE, SIZE), "#ffffff")
    d = ImageDraw.Draw(im)
    noise = 3
    if name in ("brick", "ochre", "ivory"):
        facade(d, name)
    elif name == "shops":
        im = Image.new("RGB", (512, 256 * SHOP_ROWS), "#cdc1af")
        d = ImageDraw.Draw(im)
        records = commercial_catalogue()
        shop(d, [(s["name"], s["subtitle"], s["color"]) for s in records])
    elif name == "entry":
        courses(d, (218, 209, 187), 128, 64, 2, 5, False)
        for i in range(2):
            x = 256 * i
            if i == 0:
                d.rectangle((57, 140, 200, 478), fill="#43362e")
                d.rectangle((65, 151, 192, 405), fill="#476065")
                for off in (97, 131, 164):
                    d.line((off, 152, off, 410), fill="#262828", width=6)
                d.rectangle((56, 386, 201, 400), fill="#aa845f")
            else:
                pane(d, x + 45, 140, x + 210, 335, "#40555a", 2)
                for k in range(45, 211, 12):
                    d.line((x + k, 140, x + k, 339), fill="#35393a", width=3)
        d.rectangle((0, 478, 512, 512), fill="#897f76")
    elif name == "roof":
        courses(d, (200, 122, 84), 16, 32, 1, 15, False)
        for x in range(0, SIZE, 16):
            d.rectangle((x, 0, x + 2, 512), fill="#8f472e")
            d.line((x + 8, 0, x + 8, 512), fill="#e3a377", width=3)
        noise = 6
    elif name == "plaza":
        courses(d, (216, 204, 182), 64, 32, 2, 9)
        for u in (0, 480):
            d.rectangle((u, 0, u + 31, 511), fill="#ba9780")
            for y in range(0, 512, 32):
                d.line((u, y, u + 31, y), fill="#7a6a60")
        noise = 6
    elif name == "paving":
        courses(d, (203, 197, 186), 64, 64, 2, 10, False)
        noise = 7
    elif name == "madrid":
        courses(d, (187, 137, 110), 32, 16, 2, 16)
        d.rectangle((236, 0, 276, 512), fill="#6b6864")
        for y in range(0, 512, 32):
            d.rectangle((238, y, 274, y + 29), fill="#beb5a4")
        noise = 6
    elif name == "stone":
        courses(d, (248, 243, 235), 128, 64, 2, 4, False)
    elif name == "masonry":
        courses(d, (234, 218, 191), 64, 32, 2, 14)
        noise = 8
    elif name == "ladrillo":
        courses(d, (204, 137, 104), 32, 8, 1, 13)
        noise = 6
    elif name == "theatre":
        im = Image.new("RGB", (1024, 256), "#cec3b0")
        d = ImageDraw.Draw(im)
        for y in range(12, 256, 42):
            d.line((0, y, 1024, y), fill="#a79a87", width=2)
        label(d, (512, 79), "TEATRO AUDITORIO", 63, "#353943")
        label(d, (512, 167), "FEDERICO GARCÍA LORCA", 64, "#353943")
    elif name == "asphalt":
        d.rectangle((0, 0, 512, 512), fill="#76767a")
        noise = 10
    elif name == "grass":
        d.rectangle((0, 0, 512, 512), fill="#92a568")
        noise = 13
    else:
        raise ValueError(f"Material sin receta {name}")
    a = np.asarray(im, dtype=np.int16)
    grain = np.random.default_rng(265).normal(0, noise, (*a.shape[:2], 1))
    # Cuantización común para evitar ruido cromático y reducir el tamaño de texturas de detalle.
    img = Image.fromarray(np.clip(a + np.rint(grain / 3) * 3, 0, 255).astype("uint8"))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG", compress_level=6)
    return buffer.getvalue()


def textures():
    return {
        name: surface(name)
        for name in (
            "brick",
            "ochre",
            "ivory",
            "shops",
            "entry",
            "roof",
            "plaza",
            "paving",
            "madrid",
            "stone",
            "masonry",
            "ladrillo",
            "theatre",
            "asphalt",
            "grass",
        )
    }
