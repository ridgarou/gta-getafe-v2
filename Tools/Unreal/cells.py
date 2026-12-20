"""Extraer una celda del GLB verificado manteniendo las primitivas glTF de cada capa."""

import numpy as np

from WorldBuilder.core import Invalid
from WorldBuilder.glb import ATTRS, GLB, unpack, verify


def unreal_cm(gltf):
    """Una transformación D01 desde metros (este, arriba, -norte) a cm (norte, este, arriba)."""
    return np.asarray(gltf, dtype=np.float64)[..., [2, 0, 1]] * (-100, 100, 100)


def local_to_ue(gltf, pivot):
    return unreal_cm(gltf) + unreal_cm(pivot)


def ground_z(points, indices, east, north):
    """Cota visible más alta sobre el XY local, solo caras de suelo orientadas hacia arriba."""
    a, b, c = points[indices.reshape(-1, 3)].astype(np.float64).transpose(1, 0, 2)
    u, v, p = b - a, c - a, [east, 0, -north] - a
    area = np.cross(u, v)[:, 1]
    use = area > 1e-10
    s = np.cross(p[use], v[use])[:, 1] / area[use]
    t = np.cross(u[use], p[use])[:, 1] / area[use]
    z = a[use, 1] + s * u[use, 1] + t * v[use, 1]
    inside = (s >= -1e-7) & (t >= -1e-7) & (s + t <= 1 + 1e-7)
    return float(z[inside].max()) if inside.any() else None


class Source:
    """Lector del subconjunto autocontenido escrito por WorldBuilder, con nodos sin transformación."""

    def __init__(self, payload, region):
        self.region = region
        doc, self.data = unpack(payload)
        self.doc = doc
        layout = GLB(region).doc
        nodes = [{"name": mesh["name"], "mesh": i} for i, mesh in enumerate(doc["meshes"])]
        if (
            doc["nodes"] != nodes
            or doc["scene"] != 0
            or doc["scenes"] != [{"name": region.title, "nodes": list(range(len(nodes)))}]
            or doc["extras"] != layout["extras"]
            or doc["asset"] != layout["asset"]
            or "extensionsUsed" in doc
        ):
            raise Invalid("Escena o ejes incompatibles con WorldBuilder")
        self.layers = {m["name"]: m["primitives"] for m in doc["meshes"]}
        if len(self.layers) != len(nodes):
            raise Invalid("Nombre de malla duplicado")
        self.images = {}
        for image in doc.get("images", []):
            name = image["name"]
            if name in self.images or image["mimeType"] != "image/png" or "uri" in image:
                raise Invalid("Imagen externa o duplicada")
            self.images[name] = self.view(image["bufferView"])
        # Al preparar lotes se comparten materiales por nombre. No sustituir un material modificado.
        materials = GLB(region)
        for material in doc["materials"]:
            materials.material(material["name"], self.images)
        if any(materials.doc.get(k) != doc.get(k) for k in ("materials", "textures")) or (
            [i["name"] for i in materials.doc.get("images", [])] != list(self.images)
        ):
            raise Invalid("Las recetas no reproducen los materiales del GLB")

    def view(self, index):
        view = self.doc["bufferViews"][index]
        start, size = view["byteOffset"], view["byteLength"]
        if (
            view["buffer"] != 0
            or start < 0
            or start % 4
            or size <= 0
            or start + size > len(self.data)
            or "byteStride" in view
        ):
            raise Invalid("Vista glTF no contigua o fuera de rango")
        return self.data[start : start + size].tobytes()

    def values(self, index, key):
        accessor = self.doc["accessors"][index]
        _, component, kind = ATTRS[key]
        if (
            accessor.get("byteOffset", 0)
            or "sparse" in accessor
            or accessor.get("normalized", False) != (key == "color")
            or (accessor["componentType"], accessor["type"]) != (component, kind)
        ):
            raise Invalid("Formato de atributo glTF incompatible")
        dtype = {5126: "<f4", 5125: "<u4", 5121: "u1"}[component]
        shape = (accessor["count"],) if kind == "SCALAR" else (accessor["count"], int(kind[-1]))
        return np.frombuffer(self.view(accessor["bufferView"]), dtype=dtype).reshape(shape)

    def mesh(self, name):
        primitives = {}
        for primitive in self.layers[name]:
            material = self.doc["materials"][primitive["material"]]["name"]
            attrs = primitive["attributes"]
            keys = ("p", "n", "color") + (() if material == "solid" else ("uv",))
            if (
                material in primitives
                or primitive.get("mode", 4) != 4
                or set(attrs) != {ATTRS[key][0] for key in keys}
            ):
                raise Invalid("Primitiva no admitida o material repetido")
            rows = {key: self.values(attrs[ATTRS[key][0]], key) for key in keys}
            rows["indices"] = self.values(primitive["indices"], "indices")
            primitives[material] = rows
        return primitives

    def cell(self, entry, controls):
        west, south, east, north = entry["bounds"]
        pivot = np.array([(west + east) / 2, 0, -(south + north) / 2], dtype="<f4")
        position = unreal_cm(pivot).astype(int).tolist()
        fragment = GLB(self.region)
        # El nuevo origen UTM describe las posiciones relativas al pivote, aún en metros glTF.
        e, n, z = self.region.origin
        fragment.doc["extras"]["origin"] = [e + float(pivot[0]), n - float(pivot[2]), z]
        actors = []
        maximum = 0.0
        for layer, expected in sorted(entry["triangles"].items()):
            name = f"{entry['name']}_{layer}"
            rows = self.mesh(name)
            for primitive in rows.values():
                original = primitive["p"]
                local = (original.astype(np.float64) - pivot).astype("<f4")
                deviation = np.abs(local_to_ue(local, pivot) - unreal_cm(original))
                maximum = max(maximum, float(deviation.max()))
                if layer == "ground":
                    for control in controls:
                        x, y = control["xy_m"]
                        if west <= x <= east and south <= y <= north:
                            h = ground_z(local, primitive["indices"], x - pivot[0], y + pivot[2])
                            if h is not None:
                                control["surface_z_cm"] = max(control.get("surface_z_cm", h * 100), h * 100)
                primitive["p"] = local
            if fragment.add(name, rows, self.images) != expected:
                raise Invalid(f"Recuento distinto de triángulos en {name}")
            actors.append({"name": name, "layer": layer, "materials": sorted(rows), "triangles": expected})
        if maximum > 0.01:
            raise Invalid("Desviación geométrica superior a una décima de milímetro")
        binary = fragment.bytes()
        stats = verify(binary)
        return binary, {
            "id": entry["name"],
            "location_cm": position,
            "bounds_m": entry["bounds"],
            "meshes": actors,
            "max_error_cm": maximum,
            "triangles": stats["triangles"],
        }
