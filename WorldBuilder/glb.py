"""Escritor glTF 2.0 autocontenido, con una malla independiente por celda y capa."""

import json
import struct

import numpy as np

from . import VERSION
from .core import IGN_CREDIT, OSM_CREDIT, Invalid, canonical

ATTRS = {
    "p": ("POSITION", 5126, "VEC3"),
    "n": ("NORMAL", 5126, "VEC3"),
    "uv": ("TEXCOORD_0", 5126, "VEC2"),
    "color": ("COLOR_0", 5121, "VEC4"),
    "indices": ("indices", 5125, "SCALAR"),
}


def pad(blob, ch=b"\0"):
    return blob + ch * ((-len(blob)) % 4)


class GLB:
    def __init__(self, region):
        self.bin = bytearray()
        self.mats = {}
        self.doc = {
            "asset": {
                "version": "2.0",
                "generator": f"Getafe World Builder {VERSION}",
                "copyright": f"{OSM_CREDIT} | {IGN_CREDIT}",
            },
            "scene": 0,
            "scenes": [{"name": region.title, "nodes": []}],
            "nodes": [],
            "meshes": [],
            "accessors": [],
            "materials": [],
            "bufferViews": [],
            "buffers": [],
            "extras": {
                "origin": region.origin,
                "epsg": region.epsg,
                "axes": ["E", "up", "-N"],
                "unit": "m",
                "region": region.id,
            },
        }

    def view(self, raw, target=None):
        v = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(raw)}
        if target:
            v["target"] = target
        self.bin.extend(pad(raw))
        self.doc["bufferViews"].append(v)
        return len(self.doc["bufferViews"]) - 1

    def material(self, name, images):
        if name in self.mats:
            return self.mats[name]
        pbr = {"metallicFactor": 0.0, "roughnessFactor": 0.85}
        if name != "solid":
            image_id = len(self.doc.setdefault("images", []))
            self.doc["images"].append(
                {"name": name, "mimeType": "image/png", "bufferView": self.view(images[name])}
            )
            self.doc.setdefault("textures", []).append({"source": image_id})
            pbr["baseColorTexture"] = {"index": image_id}
        self.mats[name] = len(self.mats)
        self.doc["materials"].append({"name": name, "pbrMetallicRoughness": pbr})
        return self.mats[name]

    def accessor(self, key, array):
        _, component, kind = ATTRS[key]
        a = {
            "bufferView": self.view(array.tobytes(), 34963 if key == "indices" else 34962),
            "count": len(array),
            "componentType": component,
            "type": kind,
        }
        if key == "color":
            a["normalized"] = True
        if key == "p":
            a.update(min=array.min(axis=0).tolist(), max=array.max(axis=0).tolist())
        self.doc["accessors"].append(a)
        return len(self.doc["accessors"]) - 1

    def add(self, name, primitives, images):
        if not primitives:
            return 0
        data = {"name": name, "primitives": []}
        count = 0
        for mat, rows in sorted(primitives.items()):
            attrs = {ATTRS[k][0]: self.accessor(k, rows[k]) for k in ("p", "n", "color")}
            if mat != "solid":
                attrs["TEXCOORD_0"] = self.accessor("uv", rows["uv"])
            material = self.material(mat, images)
            data["primitives"].append(
                {
                    "attributes": attrs,
                    "indices": self.accessor("indices", rows["indices"]),
                    "material": material,
                }
            )
            count += len(rows["indices"]) // 3
        node_id = len(self.doc["nodes"])
        self.doc["scenes"][0]["nodes"].append(node_id)
        self.doc["nodes"].append({"name": name, "mesh": len(self.doc["meshes"])})
        self.doc["meshes"].append(data)
        return count

    def bytes(self):
        if not self.bin or not self.doc["meshes"]:
            raise Invalid("No hay geometría para exportar")
        self.doc["buffers"] = [{"byteLength": len(self.bin)}]
        payload = pad(canonical(self.doc), b" ")
        return (
            struct.pack("<4sIII", b"glTF", 2, 28 + len(payload) + len(self.bin), len(payload))
            + b"JSON"
            + payload
            + struct.pack("<I4s", len(self.bin), b"BIN\0")
            + self.bin
        )


def unpack(blob):
    if len(blob) < 28:
        raise Invalid("GLB truncado")
    magic, version, length, size, key = struct.unpack_from("<4sIII4s", blob)
    if (
        magic != b"glTF"
        or version != 2
        or len(blob) != length
        or key != b"JSON"
        or size % 4
        or size + 28 > length
    ):
        raise Invalid("Cabecera glTF incorrecta")
    doc = json.loads(blob[20 : 20 + size])
    count, chunk = struct.unpack_from("<I4s", blob, 20 + size)
    if chunk != b"BIN\0" or count + 28 + size != length or doc["buffers"] != [{"byteLength": count}]:
        raise Invalid("BIN inválido o recursos externos no permitidos")
    return doc, memoryview(blob)[28 + size :]


def verify(blob):
    doc, raw = unpack(blob)

    def array(i, attr):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        dtype, dim = {5126: ("<f4", 4), 5125: ("<u4", 4), 5121: ("u1", 1)}[a["componentType"]]
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        size = a["count"] * n * dim
        start = v["byteOffset"]
        if (
            (a["componentType"], a["type"]) != ATTRS[attr][1:]
            or start < 0
            or start % 4
            or size != v["byteLength"]
            or start + size > len(raw)
        ):
            raise Invalid("Accesor fuera de rango")
        values = np.frombuffer(raw[start : start + size], dtype=dtype).reshape(-1, n)
        if not np.isfinite(values).all():
            raise Invalid("Valor no finito")
        return values

    count = 0
    for m in doc["meshes"]:
        for pr in m["primitives"]:
            attrs = pr["attributes"]
            p = array(attrs["POSITION"], "p")
            n = array(attrs["NORMAL"], "n")
            c = array(attrs["COLOR_0"], "color")
            if (
                len(n) != len(p)
                or len(c) != len(p)
                or not np.allclose(np.linalg.norm(n, axis=1), 1, atol=0.0001)
            ):
                raise Invalid("Atributos de vértice no válidos")
            if "TEXCOORD_0" in attrs and len(p) != len(array(attrs["TEXCOORD_0"], "uv")):
                raise Invalid("UV incoherentes")
            indices = array(pr["indices"], "indices").reshape(-1, 3)
            if np.max(indices) >= len(p):
                raise Invalid("Índice de cara no válido")
            a, b, c = p[indices].transpose(1, 0, 2)
            if np.any(np.sum(np.cross(b - a, c - a) * n[indices[:, 0]], axis=1) <= 0):
                raise Invalid("Caras degeneradas o normales invertidas")
            count += len(indices)
    if not count:
        raise Invalid("GLB sin triángulos")
    return {"meshes": len(doc["meshes"]), "materials": len(doc["materials"]), "triangles": count}
