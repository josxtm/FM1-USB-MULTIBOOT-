#!/usr/bin/env python3
"""Install the APK and verify navigation plus offline V1 replay using ADB."""
import argparse
import re
import subprocess
import time
import xml.etree.ElementTree as xml
from pathlib import Path

from synthetic_session import session

PACKAGE = "com.josxtm.fm1analizer"
SIZES = {"phone": ("1080x2160", "420"), "tablet": ("1920x1200", "160")}


def adb(*args, binary=False):
    result = subprocess.run(["adb", *map(str, args)], check=True, capture_output=True, timeout=120)
    return result.stdout if binary else result.stdout.decode(errors="replace").strip()


def screen():
    adb("shell", "uiautomator", "dump", "/sdcard/analizer-window.xml")
    return xml.fromstring(adb("shell", "cat", "/sdcard/analizer-window.xml"))


def find(label, exact=False, timeout=70):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        for element in screen().iter("node"):
            for prop in ("text", "content-desc"):
                value = element.get(prop, "")
                if (exact and value == label) or (not exact and label.casefold() in value.casefold()):
                    return element
        time.sleep(1)
    raise AssertionError(f"No se vio {label!r}")


def tap(label, exact=False):
    element = find(label, exact)
    x1, y1, x2, y2 = map(int, re.findall(r"\d+", element.attrib["bounds"]))
    assert x2 > x1 and y2 > y1, (label, element.attrib)
    adb("shell", "input", "tap", (x1 + x2) // 2, (y1 + y2) // 2)


def picture(output, name):
    png = adb("exec-out", "screencap", "-p", binary=True)
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    (output / f"{name}.png").write_bytes(png)


def reveal(label, form, reverse=False):
    if form == "tablet":
        return tap(label, exact=True)
    for attempt in range(4):
        try:
            return tap_visible(label)
        except LookupError:
            adb("shell", "input", "swipe", *(100, 255, 975, 255, 360) if reverse else (975, 255, 100, 255, 360))
    raise AssertionError(f"Pestaña fuera de alcance {label!r}")


def tap_visible(label):
    for element in screen().iter("node"):
        if element.get("text") == label:
            x1, y1, x2, y2 = map(int, re.findall(r"\d+", element.attrib["bounds"]))
            if x2 > x1 and y2 > y1:
                return adb("shell", "input", "tap", (x1 + x2) // 2, (y1 + y2) // 2)
    raise LookupError(label)


def documentary_persistence(index, form, output):
    """Explicit emulator-only test with a projected real documentary index."""
    import json
    raw = index.read_bytes()
    root = json.loads(raw)
    count = len(root["entries"])
    assert count > 0 and root["allowsTx"] is False
    invalid = dict(root, allowsTx=True)
    bad = output / "FM1-DOC-INVALID.json"
    bad.write_text(json.dumps(invalid), encoding="utf-8")

    def import_index(source, name):
        adb("push", source, "/sdcard/Download/" + name)
        adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d", "file:///sdcard/Download/" + name)
        tap("Importar índice documental", exact=True)
        try:
            tap(name)
        except AssertionError:
            try:
                tap("Show roots")
            except AssertionError:
                tap("Mostrar raíces")
            try:
                tap("Downloads", exact=True)
            except AssertionError:
                tap("Descargas", exact=True)
            tap(name)

    def open_documents():
        reveal("Catálogo", form)
        tap("Ver referencias CHOA / CHOCOR", exact=True)

    def stored():
        return adb("exec-out", "run-as", PACKAGE, "cat", "files/documentary.json", binary=True)

    def restart():
        adb("shell", "am", "force-stop", PACKAGE)
        opened = adb("shell", "am", "start", "-W", "-n", f"{PACKAGE}/.MainActivity")
        assert "Status: ok" in opened, opened
        find("RX ONLY")
        open_documents()
        find(f"Referencias documentales · sin verificación física ni autorización TX. {count} resultados.", exact=True)

    open_documents()
    import_index(index, "FM1-DOC-VALID.json")
    find(f"{count} referencias documentales cargadas. Sin autorización TX.", exact=True)
    tap("Cerrar aviso", exact=True)
    assert stored() == raw, "Persisted bytes differ from valid input"
    restart()
    import_index(bad, "FM1-DOC-INVALID.json")
    find("Cerrar aviso", exact=True)
    find("Failed requirement.", exact=True)
    assert stored() == raw, "Rejected import changed persisted bytes"
    restart()
    assert stored() == raw
    picture(output, f"{form}-documentary-restored")
    print("PASS documentary persistence, restart and rejected TX index")


def run(apk, form, output, offline, screen_apk, documentary_index=None):
    output.mkdir(parents=True, exist_ok=True)
    adb("wait-for-device")
    deadline = time.monotonic() + 180
    while adb("shell", "getprop", "sys.boot_completed") != "1":
        if time.monotonic() >= deadline:
            raise TimeoutError("Android no completó el arranque")
        time.sleep(3)
    size, density = SIZES[form]
    adb("shell", "wm", "size", size)
    adb("shell", "wm", "density", density)
    adb("shell", "input", "keyevent", "82")
    if screen_apk:
        assert "Success" in adb("install", "-r", screen_apk)
        assert "package:" in adb("shell", "pm", "path", "com.josxtm.fm1screen")
    assert "Success" in adb("install", "-r", apk)
    adb("shell", "pm", "clear", PACKAGE)
    adb("logcat", "-c")
    opened = adb("shell", "am", "start", "-W", "-n", f"{PACKAGE}/.MainActivity")
    assert "Status: ok" in opened, opened
    find("FM1 ANALIZER", exact=True)
    find("RX ONLY")
    picture(output, f"{form}-conexion")
    reveal("Monitor", form)
    find("Buscar")
    picture(output, f"{form}-monitor")
    if offline:
        fixture = output / "FM1-SINTETICO.zip"
        session(fixture)
        adb("push", fixture, "/sdcard/Download/FM1-SINTETICO.zip")
        adb("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
            "-d", "file:///sdcard/Download/FM1-SINTETICO.zip")
        # On a phone the final navigation tabs are in a horizontal strip.
        reveal("Informes", form)
        tap("Importar sesión ZIP", exact=True)
        try:
            tap("FM1-SINTETICO.zip")
        except AssertionError:
            adb("shell", "input", "keyevent", "4")
            tap("Importar sesión ZIP", exact=True)
            try:
                tap("Show roots")
            except AssertionError:
                tap("Mostrar raíces")
            try:
                tap("Downloads", exact=True)
            except AssertionError:
                tap("Descargas", exact=True)
            tap("FM1-SINTETICO.zip")
        tap("Reproducir", exact=True)
        find("OFFLINE")
        reveal("LCD", form, reverse=True)
        find("Big Screen V1")
        picture(output, f"{form}-lcd-sintetico")
    if documentary_index:
        documentary_persistence(documentary_index, form, output)
    crashes = adb("logcat", "-b", "crash", "-d")
    assert PACKAGE not in crashes, crashes
    if screen_apk:
        for package in ("com.josxtm.fm1screen", PACKAGE):
            assert "package:" in adb("shell", "pm", "path", package)
        print("PASS instalación simultánea de ANALIZER y SCREEN 027")
    print(f"PASS {form} · instalación, inicio y navegación" + (" · reproducción V1 sintética" if offline else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("form", choices=SIZES)
    parser.add_argument("output", type=Path)
    parser.add_argument("--launch-only", action="store_true", help="Omite la importación por SAF")
    parser.add_argument("--screen-apk", type=Path, help="APK 027 verificada para comprobar coexistencia")
    parser.add_argument("--documentary-index", type=Path, help="Índice real proyectado; prueba explícita de persistencia en emulador")
    opts = parser.parse_args()
    run(opts.apk, opts.form, opts.output, not opts.launch_only, opts.screen_apk, opts.documentary_index)
