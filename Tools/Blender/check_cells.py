"""Contrastar los GLB del lote con la escena de origen usando el importador de Blender."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector


def ensure(ok, text):
    if not ok:
        raise ValueError(text)


def load_glb(path, checksum):
    ensure(hashlib.sha256(path.read_bytes()).hexdigest() == checksum, "SHA-256 incorrecto")
    bpy.ops.import_scene.gltf(filepath=str(path), merge_vertices=False, import_shading="NORMALS")


def column(elements, name, size, dtype=np.float32):
    data = np.empty(len(elements) * size, dtype=dtype)
    elements.foreach_get(name, data)
    return data.reshape(-1, size)


def capture(obj):
    m = obj.data
    xyz = column(m.vertices, "co", 3).astype(np.float64)
    mat = np.array(obj.matrix_world)
    return (
        xyz @ mat[:3, :3].T + mat[:3, 3],
        column(m.loops, "vertex_index", 1, np.int32),
        column(m.polygons, "material_index", 1, np.int32),
        column(m.color_attributes[0].data, "color", 4),
        column(m.uv_layers[0].data, "uv", 2) if m.uv_layers else np.array([]),
    )


def compare(scene, folder):
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    names = {m["name"] for c in plan["cells"] for m in c["meshes"]}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    load_glb(scene, plan["scene_sha256"])
    reference = {o.name: capture(o) for o in bpy.context.scene.objects if o.name in names}
    ensure(set(reference) == names, "Faltan capas del GLB completo")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    observed = {}
    triangles = 0
    max_error = 0.0
    for cell in plan["cells"]:
        file = cell["id"] + ".glb"
        load_glb(folder / file, plan["files"][file])
        north, east, up = cell["location_cm"]
        offset = Vector((east, north, up)) / 100
        for mesh in cell["meshes"]:
            key = mesh["name"]
            obj = bpy.data.objects[key]
            obj.location += offset
        bpy.context.view_layer.update()
        for mesh in cell["meshes"]:
            key = mesh["name"]
            obj = bpy.data.objects[key]
            xyz, *attributes = capture(obj)
            source, *original = reference.pop(key)
            ensure(xyz.shape == source.shape and len(obj.data.polygons) == mesh["triangles"], key)
            max_error = max(max_error, float(np.max(np.abs(xyz - source))) * 100)
            ensure(all(np.array_equal(a, b) for a, b in zip(attributes, original, strict=True)), key)
            triangles += len(obj.data.polygons)
            if mesh["layer"] != "ground":
                continue
            inverse = obj.matrix_world.inverted()
            for probe in plan["controls"]:
                e, n = probe["xy_m"]
                origin = inverse @ Vector((e, n, 100))
                hit, local, _, _ = obj.ray_cast(origin, Vector((0, 0, -1)))
                if hit:
                    z = (obj.matrix_world @ local).z * 100
                    observed[probe["id"]] = max(observed.get(probe["id"], z), z)
    ensure(not reference and len(bpy.context.scene.objects) == len(names), "Se duplicaron mallas")
    ensure(max_error < 0.01, "Desplazamiento de más de 0,1 mm")
    for probe in plan["controls"]:
        ensure(abs(probe["feet_cm"][2] - observed[probe["id"]]) < 0.01, "Contacto incoherente")
    return {
        "blender": bpy.app.version_string,
        "meshes": len(names),
        "triangles": triangles,
        "max_error_cm": max_error,
        "surface_z_cm": observed,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    print("CELL_CHECK", json.dumps(compare(args.scene.resolve(), args.folder.resolve())), flush=True)
