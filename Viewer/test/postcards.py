"""Contrasta en el HTML instalado las cinco llegadas del controlador y las postales guardadas."""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from offline import local_resource
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("installed", type=Path, help="Carpeta de versión con el HTML y Getafe-Mapa")
parser.add_argument("--file", action="store_true", help="Abrir el HTML desde el disco")
args = parser.parse_args()
root = args.installed.resolve()
html = root / "Getafe-Centro.html"
here = Path(__file__).parent
stops = json.loads((here.parent / "route.json").read_bytes())["stops"]
run = json.loads(
    subprocess.check_output(
        ["node", str(here / "walk.mjs"), str(root / "Getafe-Mapa"), "--arrivals"], timeout=120
    )
)
key = "getafe-centro.paseo.1"
url = html.as_uri() if args.file else "http://localhost:4174/Getafe-Centro.html"
errors = []


def note_request(request):
    if not local_resource(url, request.url):
        errors.append(request.url[:160])


def open_page(context, arrival=None):
    page = context.new_page()
    if arrival is not None:
        data = json.dumps(arrival | {"quality": "bajo", "sound": False})
        page.add_init_script(f"localStorage.setItem('{key}', {json.dumps(data)});")
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", note_request)
    if not args.file:
        page.route(url, lambda route: route.fulfill(path=html, content_type="text/html; charset=utf-8"))
    page.goto(url, wait_until="domcontentloaded", timeout=90000)
    page.locator("#hud").wait_for(state="visible", timeout=90000)
    return page


def state(page):
    return page.evaluate("key => JSON.parse(localStorage.getItem(key))", key)


completed = []
assert len(stops) == len(run["arrivals"]) == 5
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=shutil.which("chromium") or shutil.which("google-chrome"),
        headless=True,
        args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--disable-dev-shm-usage"],
    )
    for stop, arrival in zip(stops, run["arrivals"], strict=True):
        assert completed == arrival["done"] and arrival["tour"]
        assert all(abs(a - b) < 0.001 for a, b in zip(arrival["xy"], stop["xy"], strict=True))
        # Un perfil desechable por prueba. Solo se inicializa la llegada calculada por el controlador.
        context = browser.new_context(offline=True, locale="es-ES", viewport={"width": 960, "height": 600})
        page = open_page(context, arrival)
        assert page.text_content("#objective-name") == stop["name"]
        assert "registrar" in page.text_content("#objective-hint")
        page.keyboard.press("r")
        page.locator("#postcard").wait_for(state="visible")
        assert page.text_content("#post-title") == stop["name"]
        assert stop["story"] in page.text_content("#post-story")
        completed.append(stop["id"])
        last = len(completed) == len(stops)
        assert ("RUTA COMPLETADA" in page.text_content("#stamp")) == last
        page.locator("#next").click()
        saved = state(page)
        assert saved["done"] == completed and saved["tour"] == (not last)
        print(stop["name"], saved["done"], flush=True)
        page.close()
        if last:
            page = open_page(context)
            assert page.text_content("#objective-type") == "RUTA COMPLETADA"
            assert page.locator("#dots .done").count() == 5
            assert state(page)["done"] == completed
            page.keyboard.press("r")
            assert state(page)["done"] == [] and state(page)["tour"]
            assert page.text_content("#objective-name") == stops[0]["name"]
        context.close()
    assert not errors, (len(errors), errors[:3])
    print(
        json.dumps(
            {
                "browser": browser.version,
                "html": hashlib.sha256(html.read_bytes()).hexdigest(),
                "file": args.file,
                "offline": True,
                "unexpected_requests": len(errors),
                "metres": run["metres"],
                "postcards": completed,
                "reopened": True,
                "restarted": True,
            }
        )
    )
    browser.close()
