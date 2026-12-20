"""Verifica las doce parejas y las 20 capturas en el comparador ya instalado."""

import argparse
import json
import shutil
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("folder", type=Path)
parser.add_argument("--file", action="store_true")
parser.add_argument("--out", type=Path, help="Registrar la presentación inicial en cada ancho")
args = parser.parse_args()
root = args.folder.resolve()
index = "Comparar.html"
record = json.loads((root / "evidencia.json").read_bytes())
expected = set(record["images"])
assert len(expected) == 44
base = (root.as_uri() if args.file else "http://localhost:4174") + "/"
allowed = {base + name for name in expected | {index}}
errors = []
if args.out:
    args.out.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=shutil.which("chromium") or shutil.which("google-chrome"),
        headless=True,
    )
    for width, height in ((1366, 768), (390, 844)):
        context = browser.new_context(
            offline=True, viewport={"width": width, "height": height}, has_touch=width < 600
        )
        page = context.new_page()
        page.set_default_timeout(12000)
        page.on("pageerror", lambda error: errors.append(str(error)))

        def check(request):
            if request.url not in allowed:
                errors.append(request.url)

        def local(route):
            if route.request.url not in allowed:
                route.abort()
                return
            name = urlparse(route.request.url).path.lstrip("/")
            route.fulfill(
                path=root / name,
                content_type="image/png" if name.endswith(".png") else "text/html; charset=utf-8",
            )

        page.on("request", check)
        if not args.file:
            page.route("**/*", local)
        page.goto(base + index)
        seen = set()
        for mode, count in (("pair", 12), ("desktop", 10), ("mobile", 10)):
            page.locator(f"[data-mode={mode}]").click()
            assert page.locator("#list button").count() == count
            for i in range(count):
                # Al pasar de escritorio a móvil se conserva la captura seleccionada.
                if width < 600:
                    page.select_option("#picker", str(i))
                elif not i:
                    page.locator("#list button").first.click()
                else:
                    page.locator("#next").click()
                page.locator("#now").wait_for(state="visible")
                assert not page.is_visible("#error")
                assert page.is_visible("#past") == (mode == "pair")
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                for name in ["now", "past"] if mode == "pair" else ["now"]:
                    image = page.locator("#" + name)
                    seen.add(image.get_attribute("src"))
                    assert image.evaluate("el => el.naturalWidth") > 0
                if i == 0:
                    if args.out:
                        page.screenshot(path=str(args.out / f"{mode}-{width}.png"), full_page=True)
                    if mode == "pair":
                        slider = page.locator("#drag")
                        for key, value in [("Home", "0%"), ("End", "100%")]:
                            slider.press(key)
                            assert (
                                page.locator("#frame").evaluate("el => el.style.getPropertyValue('--drag')")
                                == value
                            )
                        box = slider.bounding_box()
                        x, y = box["x"] + box["width"] * 0.4, box["y"] + box["height"] / 2
                        if width < 600:
                            page.touchscreen.tap(x, y)
                        else:
                            page.mouse.click(x, y)
                        assert 35 <= int(slider.input_value()) <= 45
        assert seen == expected and not errors, (expected - seen, errors)
        print(f"Chromium {browser.version} · {width} px · {len(seen)} PNG locales · sin errores")
        context.close()
    browser.close()
