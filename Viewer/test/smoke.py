"""Ensayo sin conexión de la entrega HTML con Python, Playwright y Chromium de sistema."""

import argparse
import hashlib
import json
import shutil
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument("html", type=Path)
parser.add_argument("--out", type=Path, default=Path(".world/shots"))
parser.add_argument("--mobile", action="store_true")
parser.add_argument(
    "--file", action="store_true", help="Abrir con file: si lo permite la política del equipo"
)
parser.add_argument("--short", action="store_true")
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
prefix = "mobile-" if args.mobile else ""
errors = []
external = []
images = {}
visited = {}
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=shutil.which("chromium") or shutil.which("google-chrome"),
        headless=True,
        args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--disable-dev-shm-usage"],
    )
    context = browser.new_context(
        viewport={"width": 390, "height": 844} if args.mobile else {"width": 1366, "height": 768},
        device_scale_factor=1,
        offline=True,
        has_touch=args.mobile,
        is_mobile=args.mobile,
        locale="es-ES",
    )
    page = context.new_page()
    page.set_default_timeout(50000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "console",
        lambda msg: (
            print(msg.type, msg.text[:325], flush=True) if msg.type in ("error", "warning") else None
        ),
    )
    start_url = args.html.resolve().as_uri() if args.file else "http://localhost:4174/Getafe-Centro.html"
    if not args.file:
        page.route(
            start_url,
            lambda route: route.fulfill(path=args.html.resolve(), content_type="text/html; charset=utf-8"),
        )
    page.on(
        "request",
        lambda req: (
            external.append(req.url[:160]) if req.url.startswith("http") and req.url != start_url else None
        ),
    )
    started = time.monotonic()
    page.goto(start_url, wait_until="domcontentloaded", timeout=90000)

    def shot(name):
        filename = prefix + name + ".png"
        png = page.screenshot(path=str(args.out / filename), timeout=60000)
        images[filename] = hashlib.sha256(png).hexdigest()

    def click(selector):
        page.locator(selector).click(timeout=40000)

    def state():
        return page.evaluate("JSON.parse(localStorage.getItem('getafe-centro.paseo.1'))")

    try:
        page.wait_for_function(
            "() => document.querySelector('#loading').hidden || document.querySelector('#stage').textContent.startsWith('No se pudo')",
            timeout=80000,
        )
        print(
            "ready",
            browser.version,
            round(time.monotonic() - started, 2),
            page.locator("#stage").text_content(),
            flush=True,
        )
        assert page.is_visible("#hud"), page.locator("#stage").text_content()
        shot("plaza")
        assert "Constitución" in page.text_content("#street")
        if not args.short:
            click("#objective")
            page.wait_for_function(
                "() => document.querySelector('#objective-type').textContent.includes('PARADA')"
            )
            shot("ruta")
            click("#minimap")
            assert page.is_visible("#map")
            assert page.is_disabled("#travel")
            assert page.locator("#stops button").count() == 6
            assert page.locator("#stops").evaluate("el => el.scrollWidth <= el.clientWidth")
            if args.mobile:
                assert page.locator("#map aside").evaluate("el => el.scrollHeight <= el.clientHeight")
            assert page.locator("#dots i").count() == 5
            click("#stops button[data-id=central]")
            assert page.is_disabled("#travel")
            page.locator("#stops button").nth(3).click()
            click("#plus")
            shot("mapa")
            click("#cancel")
            for key, name, xy in (
                ("madrid", "madrid", [41, -41]),
                ("hospital", "hospitalillo", [103.8, 5.2]),
                ("lorca", "teatro", [-45, 413]),
                ("central", "estacion", [-111, 423]),
                ("magdalena", "catedral", [181, -249]),
            ):
                click("#minimap")
                click(f"#stops button[data-id={key}]")
                click("#travel")
                page.wait_for_function(
                    "() => !document.querySelector('#hud').hidden && document.querySelector('#map').hidden"
                )
                assert state()["xy"] == xy, "Llegada incorrecta a " + name
                # Esperar al refresco de calle y a la primera imagen completa de la nueva cámara.
                page.evaluate(
                    "() => new Promise(ok => requestAnimationFrame(() => requestAnimationFrame(() => ok(true))))"
                )
                if key == "central":
                    assert "Unesco" in page.text_content("#street")
                visited[name] = state()["xy"]
                shot(name)
            assert "Magdalena" in page.text_content("#street")
            if args.mobile:
                joy = page.locator("#joystick").bounding_box()
                page.mouse.move(joy["x"] + joy["width"] / 2, joy["y"] + joy["height"] * 0.5)
                page.mouse.down()
                page.mouse.move(joy["x"] + joy["width"] / 2, joy["y"] + 6)
            else:
                page.keyboard.down("w")
            start = state()["xy"]
            page.wait_for_timeout(1450)
            if args.mobile:
                page.mouse.up()
            else:
                page.keyboard.up("w")
            click("button[data-panel=menu]")
            assert state()["xy"] != start, "El personaje no se ha desplazado"
            page.select_option("#quality", "bajo")
            shot("pausa")
            click("#menu [data-resume]")
            saved = state()["xy"]
            page.reload(wait_until="domcontentloaded")
            page.locator("#hud").wait_for(state="visible", timeout=75000)
            assert state()["xy"] == saved, "La recarga no recuperó la posición"
            page.keyboard.press("Home")
            page.keyboard.press("v")
            page.keyboard.press("b")
            shot("aerea")
        assert not errors, errors
        assert not external, external
        receipt = {
            "html": hashlib.sha256(args.html.read_bytes()).hexdigest(),
            "browser": browser.version,
            "images": images,
            "visits": visited,
            "mobile_emulation": args.mobile,
            "direct_file": args.file,
            "full_test": not args.short,
            "offline": True,
            "network_requests": len(external),
            "page_errors": len(errors),
        }
        (args.out / (prefix + "smoke.json")).write_text(
            json.dumps(receipt, sort_keys=True), encoding="utf-8"
        )
        print(
            json.dumps(
                {
                    "offline": True,
                    "network": external,
                    "errors": errors,
                    "mobile": args.mobile,
                    "save": state(),
                }
            )
        )
    except Exception:
        print("state", page.locator("#stage").text_content(), errors, external)
        shot("failure")
        raise
    finally:
        browser.close()
