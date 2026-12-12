"""Offline flow checks; Python Playwright, Chromium from $CHROMIUM if provided."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect

HERE = Path(__file__).resolve().parent
SERVER = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=HERE))
Thread(target=SERVER.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{SERVER.server_port}/SYNOPTIK-STUDIO-F05-v0.1.html"
KEY = "synoptik.studio.f05.layouts.v1"
with sync_playwright() as pw:
    chromium_path = os.environ.get("CHROMIUM")
    browser = pw.chromium.launch(executable_path=chromium_path)
    ctx = browser.new_context(viewport={"width": 1280, "height": 800}, has_touch=True, device_scale_factor=1)
    page = ctx.new_page()
    errors, external = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    def route(request):
        if urlparse(request.request.url).hostname != "127.0.0.1":
            external.append(request.request.url)
            request.abort()
        else:
            request.continue_()
    page.route("**/*", route)
    page.goto(URL)
    print("Chromium", browser.version)
    a, b = page.locator(".tile").nth(0), page.locator(".tile").nth(1)
    def tap(id):
        page.locator("#" + id).tap()
    def state(tile, name):
        expect(tile.locator(".state")).to_have_text(name)
    def dimensions(tile):
        return tile.evaluate("(el) => [el.style.left,el.style.top,el.style.width,el.style.height]")
    def check(name):
        print("PASS", name)

    tap("manual")
    expect(page.locator("#editorTitle")).to_have_text("Pantalla manual")
    tap("apply")
    expect(page.locator(".tile")).to_have_count(1)
    tap("remove")
    expect(page.locator(".tile")).to_have_count(0)
    check("Alta manual sin escanear y retirada")

    tap("scan")
    page.get_by_role("button", name="Contorno FM-1 · A").tap()
    tap("apply")
    page.get_by_role("button", name="Añadir Genérica · B").tap()
    tap("apply")
    expect(page.locator(".tile")).to_have_count(2)
    expect(page.get_by_role("button", name="Añadir FM-1 · A")).to_be_disabled()
    check("Autoescaneo sintético, contorno/lista, dos identidades y antidupe")

    tap("edit")
    corner = page.get_by_role("button", name="Esquina superior izquierda")
    for _ in range(34):
        corner.press("Shift+ArrowRight")
    expect(page.locator("#apply")).to_be_disabled()
    expect(page.locator("#geometry")).to_contain_text("cruzadas")
    tap("cancel")
    tap("edit")
    expect(page.locator("#apply")).to_be_enabled()
    rect = corner.bounding_box()
    if not rect:
        raise AssertionError("corner not visible")
    assert rect["width"] >= 48 and rect["height"] >= 48
    page.mouse.move(rect["x"]+24, rect["y"]+24)
    page.mouse.down()
    page.mouse.move(rect["x"]+34, rect["y"]+30, steps=4)
    page.mouse.up()
    tap("apply")
    check("Rechazo de geometría, cancelar, tirador de 48 px y mover una esquina")

    original_a, original_b = dimensions(a), dimensions(b)
    move = b.locator(".move").bounding_box()
    touch = ctx.new_cdp_session(page)
    def finger(event, x=None, y=None):
        touch.send("Input.dispatchTouchEvent", {"type": event, "touchPoints": [] if x is None else [{"x":x,"y":y}]})
    finger("touchStart",move["x"]+24,move["y"]+20)
    finger("touchMove",move["x"]+55,move["y"]+42)
    finger("touchEnd")
    assert dimensions(b)[:2] != original_b[:2]
    b.locator(".resize").press("ArrowLeft")
    assert dimensions(b)[2:] != original_b[2:]
    assert dimensions(a) == original_a
    check("Arrastre táctil y redimensionamiento de B sin afectar a A")

    edited_b = dimensions(b)
    tap("save")
    saved = page.evaluate("(key) => JSON.parse(localStorage.getItem(key))", KEY)
    assert len(saved["layouts"]) == 1
    assert not ({"confirmed","candidate","session","frame","state"} & set(saved["layouts"][0]["panels"][0]))
    tap("save")
    expect(page.locator("#notice")).to_contain_text("Ese nombre ya existe")
    page.reload()
    page.locator("#saved").select_option(label="Set 31D")
    tap("load")
    assert dimensions(b) == edited_b
    state(a,"CONFIRMAR ENCUADRE")
    expect(a.locator(".lcd")).to_have_count(0)
    expect(b.locator(".lcd")).to_have_count(0)
    check("Guardar, no sobrescribir, recargar, restaurar sin confirmar píxeles")

    tap("edit"); tap("apply")
    tap("edit")  # confirma A; seleccionar B sin moverlo
    tap("cancel")
    b.locator(".move").tap()
    tap("edit"); tap("apply")
    state(a,"SIMULACIÓN"); state(b,"SIMULACIÓN")
    page.locator(".details summary").tap()
    tap("simBlur")
    state(b,"CALIDAD BAJA"); expect(b.locator(".lcd")).to_have_count(1)
    tap("simStale")
    state(a,"CADUCADA"); expect(a.locator(".lcd")).to_have_count(0)
    tap("simAmbig")
    state(a,"CONFIRMAR ID"); expect(b.locator(".lcd")).to_have_count(1)
    tap("simRecover")
    expect(a.locator(".state")).to_have_text("CONFIRMAR ENCUADRE", timeout=2500)
    state(b,"SIMULACIÓN")
    a.locator(".move").tap()
    tap("edit"); tap("apply")
    expect(a.locator(".lcd")).to_have_count(1)
    check("Caducidad, calidad degradada, ambigüedad y recuperación separada")

    tap("simOff")
    state(a,"SIN FUENTE"); state(b,"SIN FUENTE")
    expect(page.locator(".lcd")).to_have_count(0)
    tap("simRecover")
    expect(a.locator(".state")).to_have_text("CONFIRMAR ENCUADRE",timeout=2500)
    state(b,"CONFIRMAR ENCUADRE")
    tap("edit"); tap("apply")
    b.locator(".move").tap(); tap("edit"); tap("apply")
    state(a,"SIMULACIÓN"); state(b,"SIMULACIÓN")
    check("Sesión nueva no restaura píxeles sin confirmación por panel")

    tap("simTimer")
    tap("goLive")
    expect(page.locator("body")).to_have_class("live")
    expect(page.locator("#board .resize")).to_have_count(0)
    expect(page.locator(".side")).not_to_be_visible()
    expect(page.locator(".demo")).to_have_text("◇ SIMULACIÓN")
    before = dimensions(b)
    page.evaluate("document.getElementById('remove').click(); document.getElementById('save').click()")
    tap("leaveLive")
    page.get_by_role("button",name="Seguir en LIVE").tap()
    expect(page.locator("body")).to_have_class("live")
    expect(a.locator(".state")).to_have_text("PERDIDA",timeout=6500)
    expect(a.locator(".lcd")).to_have_count(0)
    expect(b.locator(".lcd")).to_have_count(1)
    assert before == dimensions(b)
    if os.environ.get("EVIDENCE_DIR"):
        page.screenshot(path=str(Path(os.environ["EVIDENCE_DIR"]) / "studio-live.png"))
    tap("leaveLive")
    page.keyboard.press("Escape")
    expect(page.locator("body")).to_have_class("live")
    tap("leaveLive")
    page.get_by_role("button",name="Volver a edición").tap()
    expect(page.locator("body")).not_to_have_class("live")
    assert before == dimensions(b)
    check("Bloqueo LIVE, pérdida visible, salida cancelada y salida deliberada")

    # Una salida anterior confirmada no debe convertir Escape en confirmación.
    tap("goLive"); tap("leaveLive"); page.keyboard.press("Escape")
    assert page.locator("body").get_attribute("class") == "live"
    tap("leaveLive"); page.get_by_role("button",name="Volver a edición").tap()
    page.evaluate("(key) => localStorage.setItem(key,JSON.stringify({version:55,layouts:[]}))", KEY)
    # Conservamos la selección de la lista UI y la mesa hasta que se recargue.
    assert page.locator(".tile").count() == 2
    page.locator("#saved").select_option(label="Set 31D")
    tap("load")
    expect(page.locator("#notice")).to_contain_text("no válida")
    assert page.locator(".tile").count() == 2
    assert not errors, errors
    assert not external, external
    check("Carga inválida no destruye; sin errores JS ni peticiones externas")
    if os.environ.get("EVIDENCE_DIR"):
        page.screenshot(path=str(Path(os.environ["EVIDENCE_DIR"]) / "studio-edit.png"))
    page.set_viewport_size({"width":1024,"height":600})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator("#board")).to_be_visible()
    check("Viewport horizontal 1024×600 sin desbordamiento horizontal")
    browser.close()
    print("10/10 verificaciones de flujo")
