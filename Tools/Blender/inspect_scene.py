"""blender -b -t 2 -noaudio -P Tools/Blender/inspect_scene.py -- <scene.glb> [salida] [vistas]."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

cli = argparse.ArgumentParser()
cli.add_argument("scene", type=Path)
cli.add_argument("--out", type=Path)
cli.add_argument("--views", nargs="+", default=["overview"])
cli.add_argument("--width", type=int, default=1280)
cli.add_argument("--samples", type=int, default=12)
cli.add_argument("--save", action="store_true")
args = cli.parse_args(sys.argv[sys.argv.index("--") + 1 :])
path = args.scene.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(path), merge_vertices=False, import_shading="NORMALS")
scene = bpy.context.scene
objects = [o for o in scene.objects if o.type == "MESH"]
total = sum(len(o.data.polygons) for o in objects)
expected = json.loads(path.with_name("quality.json").read_text(encoding="utf-8"))["mesh"]
points = [o.matrix_world @ Vector(corner) for o in objects for corner in o.bound_box]
lo = [min(p[i] for p in points) for i in range(3)]
hi = [max(p[i] for p in points) for i in range(3)]
print(
    "BLENDER_CHECK",
    json.dumps(
        {
            "version": bpy.app.version_string,
            "meshes": len(objects),
            "faces": total,
            "min_xyz": lo,
            "max_xyz": hi,
            "materials": len(bpy.data.materials),
        }
    ),
    flush=True,
)
if not objects or abs(expected["triangles"] - total) > 0 or len(objects) != expected["meshes"]:
    raise RuntimeError("Blender y el manifiesto difieren en mallas o triángulos")
if not all(math.isfinite(z) for z in lo + hi):
    raise RuntimeError("Coordenadas no válidas")
if not args.out:
    sys.exit(0)

args.out = args.out.resolve()
args.out.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = bpy.app.version >= (5, 0, 0)
scene.cycles.max_bounces = 3
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 1
scene.cycles.use_adaptive_sampling = True
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width * 9 / 16)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -0.59
world = bpy.data.worlds.new("Cielo")
world.use_nodes = True
scene.world = world
nt = world.node_tree
nodes = nt.nodes
bg = nodes.get("Background")
sky = nodes.new("ShaderNodeTexSky")
sky.sky_type = "SINGLE_SCATTERING" if bpy.app.version >= (5, 0, 0) else "NISHITA"
sky.sun_elevation = math.radians(33)
sky.sun_rotation = math.radians(132)
sky.sun_disc = False
if hasattr(sky, "dust_density"):
    sky.dust_density = 1.5
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.22
sun_data = bpy.data.lights.new("Sol", "SUN")
sun_data.energy = 5
sun_data.angle = math.radians(2)
sun_data.color = (1, 0.86, 0.69)
sun = bpy.data.objects.new("Sol de tarde", sun_data)
scene.collection.objects.link(sun)
cam = bpy.data.objects.new("Getafe", bpy.data.cameras.new("Getafe"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 3500
terrain = json.loads(path.with_name("terrain.json").read_text())


def height(x, y):
    i = round((x - terrain["northWest"][0]) / terrain["step"])
    j = round((terrain["northWest"][1] - y) / terrain["step"])
    return terrain["values"][j][i] / 100


views = {
    "overview": ((570, -850, 770), (0, -5, 0), 45, 1700),
    "centro": ((186, -296, 159), (-7, -77, 4), 53, 0),
    "plaza": ((67, -164, 57), (-14, -94, 8), 41, 0),
    "calle": ((43, -37, height(43, -37) + 2.4), (86, 26, 1.8), 25, 0),
}
for record in json.loads(path.with_name("landmarks.json").read_text(encoding="utf-8")):
    if "view" not in record:
        continue
    x, y, z, u, v, h = record["view"]
    views[record["id"]] = (
        (x, y, height(x, y) + z),
        (u, v, height(u, v) + h),
        {"magdalena": 17, "hospitalillo": 14, "garcia-lorca": 15}.get(record["id"], 22),
        0,
    )


# Pares de control independientes de la versión de landmarks.json. Metros locales.
# La misma cámara en las dos mallas evita confundir el giro de la puerta con el de la vista.
def street_camera(x, y, u, v, h, lens):
    return ((x, y, height(x, y) + 1.8), (u, v, height(u, v) + h), lens, 0)


views.update(
    {
        "acceso-teatro": street_camera(-45, 413, -43.7145, 433.5365, 5.32, 21),
        "auditorio": street_camera(-31, 409.1, -14.4, 422.5, 7.45, 16),
        "cultura": street_camera(-74.7, 426.5, -53.1, 434.4, 5.18, 19),
        "estacion": street_camera(-111, 423, -156.91, 420.026, 4.36, 24),
        "portada": street_camera(103.8, 5.2, 115.43, -0.73, 4.65, 20),
        "esquina": street_camera(106, 9.6, 117.3, 0.1, 4.2, 21),
        "lateral": street_camera(124, 5.3, 116.53, 1.75, 4.1, 17),
        "cruce": street_camera(81.2, 15.2, 74.872, 28.137, 6.18, 17.5),
        "eje": street_camera(41, -41, 66, -4.4, 3.8, 24),
        "hacia-plaza": street_camera(35, -49.5, 11.98, -83.3, 3.4, 24),
        "soportales": street_camera(8.2, -101, -23.7, -94.1, 9.8, 19),
        "jardines": ((24.5, -120.5, height(0, -95) + 32), (-8, -101, height(-8, -101) + 2.4), 27, 0),
    }
)


def digest(source):
    with source.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


receipt = {
    "engine": "Blender " + bpy.app.version_string + " · Cycles",
    "scene": digest(path),
    "width": args.width,
    "samples": args.samples,
    "frames": {},
}
for view in args.views:
    eye, target, lens, ortho = views[view]
    cam.location = eye
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale = ortho
    cam.data.lens = lens
    light = Vector((-8, -6, 9) if view == "magdalena" else (7, -6, 9))
    comparison = view in {
        "acceso-teatro",
        "auditorio",
        "cultura",
        "estacion",
        "portada",
        "esquina",
        "lateral",
        "cruce",
        "eje",
        "hacia-plaza",
        "soportales",
        "jardines",
    }
    if view in {"portada", "esquina", "lateral"}:
        # Luz desde el lado de calle Madrid para leer la portada sin contraluz.
        light = Vector((-6, 3, 10))
    scene.view_settings.exposure = -0.36 if comparison else -0.59
    bg.inputs["Strength"].default_value = 0.39 if comparison else 0.22
    sun.rotation_euler = (-light).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(args.out / (view + ".png"))
    bpy.ops.render.render(write_still=True)
    receipt["frames"][view] = {
        "camera": [eye, target, lens, ortho],
        "light": list(light),
        "exposure": scene.view_settings.exposure,
        "sky": bg.inputs["Strength"].default_value,
        "sha256": digest(Path(scene.render.filepath)),
    }
(args.out / "render.json").write_text(
    json.dumps(receipt, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
)
if args.save:
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out / "Getafe.blend"), compress=True)
