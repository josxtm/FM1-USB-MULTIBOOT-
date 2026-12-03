"""VisorPR milestone test for a fresh Android emulator. Drives only the installed sample."""
import json
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from rotation_evidence import display_rotation, screenshot_orientation
from ui_evidence import launcher_anr_close_bounds, matching_text

APP = "com.josxtm.visorpr"
NOTE = "VisorPR rotation test"
OUT = Path("app/build/reports/device")
OUT.mkdir(parents=True, exist_ok=True)
result = {"passed": []}
bounds_pattern = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")


def adb(*args, check=True):
    return subprocess.run(["adb", *map(str, args)], capture_output=True, text=True,
                          check=check, timeout=30).stdout.strip()


def shell(*args):
    return adb("shell", *args)


def until(label, probe, seconds=35):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        value = probe()
        if value:
            return value
        time.sleep(0.35)
    raise AssertionError(f"Timed out: {label}")


def hierarchy():
    path = "/data/local/tmp/visorpr-ui.xml"
    message = shell("uiautomator", "dump", path)
    if "dumped to" not in message.lower():
        return []
    return list(ET.fromstring(shell("cat", path)).iter("node"))


def find_bounds(label=None, *, description=None, kind=None, resource_id=None):
    for node in hierarchy():
        if node.get("package") != APP:
            continue
        if label and label not in node.get("text", "").splitlines():
            continue
        if description and description not in node.get("content-desc", "").splitlines():
            continue
        if kind and kind != node.get("class"):
            continue
        if resource_id and resource_id != node.get("resource-id"):
            continue
        match = bounds_pattern.fullmatch(node.get("bounds", ""))
        if match:
            x1, y1, x2, y2 = map(int, match.groups())
            if x2 > x1 and y2 > y1:
                return x1, y1, x2, y2
    return None


def find(label=None, **options):
    return until(label or next(iter(options.values())), lambda: find_bounds(label, **options))


def reveal_feedback(probe):
    """Find a visible control by scrolling inside the dock body only."""
    for direction in (1, -1):
        for _ in range(5):
            if found := probe():
                return found
            left, top, right, bottom = find(resource_id="visorpr_feedback_panel")
            x = right - (right - left) // 8
            upper = top + (bottom - top) // 2
            lower = bottom - (bottom - top) // 12
            start, end = (lower, upper) if direction == 1 else (upper, lower)
            shell("input", "swipe", x, start, x, end, 450)
    if found := probe():
        return found
    raise AssertionError("Feedback control did not appear after scrolling")


def tap_feedback(label):
    shell("input", "tap", *center(reveal_feedback(lambda: find_bounds(label))))


def center(rect):
    x1, y1, x2, y2 = rect
    return (x1 + x2) // 2, (y1 + y2) // 2


def tap(label=None, **options):
    shell("input", "tap", *center(find(label, **options)))


def screenshot(name, expected_rotation=None):
    path = OUT / f"{name}.png"
    with path.open("wb") as file:
        subprocess.run(["adb", "exec-out", "screencap", "-p"], stdout=file, check=True, timeout=15)
    if expected_rotation is not None:
        actual = display_rotation(shell("dumpsys", "window", "displays"))
        orientation = screenshot_orientation(path.read_bytes())
        expected = "portrait" if expected_rotation % 2 == 0 else "landscape"
        if actual != expected_rotation or orientation != expected:
            raise AssertionError(f"Unverified orientation at {name}: rotation={actual}, image={orientation}, expected={expected_rotation}/{expected}")


def close_enough(a, b):
    return max(abs(left - right) for left, right in zip(a, b)) <= 3


def ime_top():
    # API 35 reports the visible IME frame in physical display coordinates.
    for line in shell("dumpsys", "window", "displays").splitlines():
        if not re.search(r"\b(?:type|mType)=ime\b", line, re.I):
            continue
        if not re.search(r"\b(?:visible|mVisible)=true\b", line, re.I):
            continue
        frame = re.search(r"(?:mFrame|frame)=\[(\d+),(\d+)\]\[(\d+),(\d+)\]", line, re.I)
        if frame and int(frame[4]) > int(frame[2]) > 0:
            return int(frame[2])
    return None


def rotate(rotation):
    if rotation not in (0, 1, 2, 3):
        raise ValueError("Invalid rotation")
    # UiAutomation restores the previous user rotation mode after each dump.
    # Lock via WindowManager itself instead of changing only the setting.
    shell("wm", "user-rotation", "lock", rotation)
    until(f"display rotation {rotation}",
          lambda: display_rotation(shell("dumpsys", "window", "displays")) == rotation)



def start_for_smoke():
    """Recover once from the specifically observed launcher ANR, never an app ANR."""
    shell("am", "start", "-W", "-n", APP + "/.MainActivity")
    recovered = False

    def ready():
        nonlocal recovered
        nodes = hierarchy()
        rect = launcher_anr_close_bounds(nodes)
        if rect is not None:
            windows = shell("dumpsys", "window", "displays")
            if not any("mCurrentFocus=" in line and
                       "Application Not Responding: com.google.android.apps.nexuslauncher" in line
                       for line in windows.splitlines()):
                raise AssertionError("Unexpected ANR window identity")
            if recovered:
                raise AssertionError("Pixel Launcher ANR repeated during startup")
            screenshot("00-launcher-anr")
            (OUT / "launcher-anr-window.txt").write_text(windows)
            result["startup_recovery"] = "pixel_launcher_anr_closed_once"
            recovered = True
            shell("input", "tap", *center(rect))
            shell("am", "start", "-W", "-n", APP + "/.MainActivity")
            return False
        return bool(matching_text(nodes, "Relaciones"))

    until("VisorPR startup with Relaciones visible", ready, seconds=60)


def run():
    if "1" not in (shell("getprop", "ro.kernel.qemu"), shell("getprop", "ro.boot.qemu")):
        raise RuntimeError("Run on a disposable Android emulator")
    result["api"] = shell("getprop", "ro.build.version.sdk")
    shell("input", "keyevent", "KEYCODE_WAKEUP")
    shell("wm", "dismiss-keyguard")
    shell("wm", "size", "1080x2160")
    shell("wm", "density", "420")
    shell("settings", "put", "system", "accelerometer_rotation", "0")
    shell("settings", "put", "secure", "show_ime_with_hard_keyboard", "1")
    rotate(0)
    start_for_smoke()
    # Startup recovery can restore the rotation used by the earlier instrumented
    # test. Reapply the requested lock after the launcher recovery, not only before it.
    rotate(0)
    tap("Relaciones")
    origin = "Rama de origen docs/radar-documentation-standard-v1"
    before = find(description=origin)
    screenshot("00-before-portrait-drag", expected_rotation=0)
    tap(description=origin)
    x, y = center(before)
    shell("input", "swipe", x, y, x + 120, y + 100, 550)
    moved = find(description=origin)
    assert not close_enough(before, moved), (before, moved)
    result["passed"].append("portrait_drag")
    screenshot("01-map-portrait", expected_rotation=0)
    tap("Feedback")
    tap("−")
    find("Abrir")
    tap("Abrir")
    find(description="Cerrar Feedback")
    result["passed"].append("feedback_collapse_and_reopen")
    field = "android.widget.EditText"
    tap(kind=field)
    top = until("visible portrait IME", ime_top)
    assert find(kind=field)[3] <= top + 2, "Editor overlaps portrait IME"
    shell("input", "text", NOTE.replace(" ", "%s"))
    find(NOTE, kind=field)
    screenshot("02-editor-ime-portrait", expected_rotation=0)
    result["passed"].append("portrait_ime_and_typing")

    rotate(1)
    find(NOTE, kind=field)
    tap(kind=field)
    top = until("visible landscape IME", ime_top)
    rect = find(NOTE, kind=field)
    assert rect[3] <= top + 2, "Editor overlaps landscape IME"
    find(description="Cerrar Feedback")
    screenshot("03-editor-ime-landscape", expected_rotation=1)
    result["passed"].append("rotation_and_landscape_ime")
    shell("input", "keyevent", "KEYCODE_BACK")
    reveal_feedback(lambda: find_bounds("Guardado local"))
    tap(description="Cerrar Feedback")
    find(description=origin)
    screenshot("04-map-landscape", expected_rotation=1)
    rotate(0)
    restored = find(description=origin)
    screenshot("04-map-portrait-restored", expected_rotation=0)
    result["portrait_bounds"] = {"before":before, "moved":moved, "restored":restored}
    assert close_enough(moved, restored), f"Portrait layout lost on rotation: {moved} != {restored}"
    result["passed"].append("portrait_layout_restored")

    old_pid = shell("pidof", APP)
    assert old_pid
    shell("am", "force-stop", APP)
    assert not adb("shell", "pidof", APP, check=False), "Old app process still alive"
    shell("am", "start", "-W", "-n", APP + "/.MainActivity")
    new_pid = shell("pidof", APP)
    assert new_pid and new_pid != old_pid
    rotate(0)
    restarted = find(description=origin)
    screenshot("04-map-portrait-restarted", expected_rotation=0)
    result["portrait_bounds"]["restarted"] = restarted
    assert close_enough(moved, restarted), f"Position lost after force-stop: {moved} != {restarted}"
    find("Rama de origen · docs/radar-documentation-standard-v1")
    tap("Feedback")
    find(NOTE, kind=field)
    find("Guardado local")
    result["passed"].append("cold_start_map_selection_and_draft")

    # Public feedback regression: no browser launch or network submission.
    # A foreign issue URL is rejected locally; closing review must preserve
    # the original note and must not create a verified receipt.
    tap_feedback("Preparar incidencia pública")
    find("Revisar incidencia pública")
    find("Número o enlace de una incidencia existente")
    tap(kind=field)
    shell("input", "text", "https://example.com/issues/42")
    shell("input", "keyevent", "KEYCODE_BACK")
    tap("Verificar recepción")
    find("Introduce un número o el enlace de Issues del repositorio FM1.")
    screenshot("05-public-feedback-rejected-reference")
    tap("Cerrar")
    reveal_feedback(lambda: find_bounds(NOTE, kind=field))
    find("Guardado local")
    tap_feedback("Preparar incidencia pública")
    find("Revisar incidencia pública")
    find("Número o enlace de una incidencia existente")
    assert not any("Recepción verificada en GitHub" in n.get("text", "").splitlines()
                   for n in hierarchy() if n.get("package") == APP), "Unexpected receipt"
    tap("Cerrar")
    reveal_feedback(lambda: find_bounds(NOTE, kind=field))
    result["passed"].append("public_feedback_invalid_reference_and_cancel")

    # The historical FM1 graph is included in the APK. No GitHub login or
    # network transfer is necessary; this test never opens the current query.
    tap(description="Cerrar Feedback")
    tap("FM1 histórico")
    find("FM1 · Topología histórica")
    screenshot("05-fm1-historical")
    result["passed"].append("historical_fm1_topology_loaded")
    tap("Agenda")
    find("Agenda de PR")
    result["passed"].append("return_to_agenda")


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        result["error"] = str(exc)
        screenshot("failure")
        (OUT / "last-window.txt").write_text(shell("dumpsys", "window", "displays"))
        (OUT / "last-ui.xml").write_text(adb("shell", "cat", "/data/local/tmp/visorpr-ui.xml", check=False))
        raise
    finally:
        (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n")
