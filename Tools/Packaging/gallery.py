"""Verifica que las dos mallas se comparen con el mismo encuadre y que el visor sea el distribuido."""

from PIL import Image

from Tools.AssetManagement import safe_path
from Tools.Packaging.getafe import (
    DEFAULT_TAG,
    LEGACY_TAG,
    PAIRS,
    SHOTS,
    ZIP_MEMBERS,
    require,
    sha,
)
from WorldBuilder.core import ROOT, canonical, read

REPORT = ROOT / "Docs/Mapping/FidelityReports"
VISITS = {
    "madrid": [41, -41],
    "hospitalillo": [103.8, 5.2],
    "teatro": [-45, 413],
    "estacion": [-111, 423],
    "catedral": [181, -249],
}


def check_png(path, size, checksum):
    require(sha(path) == checksum, "Imagen modificada " + path.name)
    with Image.open(path) as image:
        require(image.format == "PNG" and image.size == size, "Formato de vista distinto")
        image.verify()
    with Image.open(path) as image:
        image.load()
        require(
            set(image.getexif()) <= {282, 283} and image.info.get("File", "<untitled>") == "<untitled>",
            "Metadatos no previstos en una vista",
        )


def review_pair(before, after, scene):
    baseline = read(REPORT / (LEGACY_TAG + ".json"))
    require(
        before["scene"] == baseline["glb"] and after["scene"] == scene != before["scene"],
        "La comparación requiere los GLB de ambas versiones",
    )
    for record in (before, after):
        require(
            record["engine"] == "Blender 5.2.6 LTS · Cycles"
            and record["width"] == 1440
            and record["samples"] == 14
            and set(record["frames"]) == PAIRS,
            "Faltan perspectivas o ajustes de render",
        )
    for name in sorted(PAIRS):
        a, b = before["frames"][name], after["frames"][name]
        keys = {"camera", "light", "exposure", "sky"}
        require(
            set(a) == set(b) == keys | {"sha256"}
            and all(a[k] == b[k] for k in keys)
            and len(a["camera"]) == 4
            and len(a["light"]) == 3,
            "Cámara o luz diferentes en " + name,
        )
        require(a["sha256"] != b["sha256"], "Pareja de imágenes idénticas en " + name)


def review_browser(proof, html, mobile):
    prefix = "mobile-" if mobile else ""
    require(
        proof["full_test"] is True
        and proof["offline"] is True
        and proof["page_errors"] == 0
        and proof["network_requests"] == 0
        and proof["html"] == html
        and proof["mobile_emulation"] is mobile
        and type(proof["direct_file"]) is bool
        and proof["browser"]
        and proof["visits"] == VISITS
        and set(proof["images"]) == {prefix + name + ".png" for name in SHOTS},
        "Prueba del visor incorrecta o incompleta",
    )


def comparison_gallery(work, model, viewer, notices):
    current = model["files"]["scene.glb"]
    html = sha(viewer)
    renders = {
        folder: read(safe_path(work, "comparison/" + folder + "/render.json"))
        for folder in ("Antes", "Blender")
    }
    review_pair(renders["Antes"], renders["Blender"], current)
    images = {}
    files = {
        **notices,
        "VISTAS.md": REPORT / "PORTADA.md",
        "Comparar.html": ROOT / "Tools/Packaging/Comparar.html",
    }

    def register(name, rel, size, checksum):
        source = safe_path(work, rel)
        check_png(source, size, checksum)
        require(checksum not in images.values(), "Vista repetida " + name)
        images[name] = checksum
        files[name] = source

    for folder, record in renders.items():
        for key, frame in record["frames"].items():
            name = f"{folder}/{key}.png"
            register(name, "comparison/" + name, (1440, 810), frame["sha256"])
    proofs = []
    for mobile in (False, True):
        prefix = "mobile-" if mobile else ""
        proof = read(safe_path(work, "shots-final/" + prefix + "smoke.json"))
        review_browser(proof, html, mobile)
        proofs.append(proof)
        for name, checksum in proof["images"].items():
            register(
                "Visor/" + name, "shots-final/" + name, (390, 844) if mobile else (1366, 768), checksum
            )
    record = {
        "version": DEFAULT_TAG,
        "html": html,
        "glb": current,
        "before_glb": renders["Antes"]["scene"],
        "before_version": LEGACY_TAG,
        "images": images,
        "credits": model["credits"],
        "browser": proofs,
        "renders": renders,
    }
    files["evidencia.json"] = canonical(record) + b"\n"
    require(set(files) == ZIP_MEMBERS["Getafe-Vistas.zip"], "Inventario de vistas incompleto")
    return files
