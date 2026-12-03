"""VisorPR monitor milestone: historical fixture only, no account credentials."""
import json
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from rotation_evidence import display_rotation, screenshot_orientation
from ui_evidence import launcher_anr_close_bounds, matching_text, immersive_notice_bounds

APP = "com.josxtm.visorpr"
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


def graph_nodes():
    result = {}
    for node in hierarchy():
        label = node.get("content-desc", "")
        if node.get("package") != APP or not label.startswith("Nodo FM1 "):
            continue
        match = bounds_pattern.fullmatch(node.get("bounds", ""))
        if match:
            rect = tuple(map(int, match.groups()))
            if rect[2] > rect[0] and rect[3] > rect[1]:
                result[label] = rect
    return result


def no_feedback():
    nodes = hierarchy()
    assert any(n.get("package") == APP for n in nodes), "No app hierarchy"
    for n in nodes:
        if n.get("package") == APP:
            assert "Feedback" not in n.get("text", "").splitlines()
            assert "Feedback" not in n.get("content-desc", "").splitlines()
            assert n.get("resource-id") != "visorpr_feedback_panel"


def historical():
    tap("FM1 histórico")
    find("FM1 · Topología histórica")
    find(description="Nodo FM1 radar")
    until("all 16 historical nodes", lambda: len(graph_nodes()) == 16)


def fullscreen_roundtrip(rotation):
    normal = find(resource_id="visorpr_graph_viewport")
    normal_nodes = graph_nodes()
    tap(description="Pantalla completa")
    acknowledged = False

    def immersive_ready():
        nonlocal acknowledged
        nodes = hierarchy()
        rect = immersive_notice_bounds(nodes)
        if rect is not None:
            if acknowledged:
                raise AssertionError("Android immersive notice repeated")
            screenshot(f"immersive-notice-{rotation}")
            result["immersive_notice_acknowledged"] = True
            acknowledged = True
            shell("input", "tap", *center(rect))
            return False
        return find_bounds(description="Salir de pantalla completa")

    until("Salir de pantalla completa", immersive_ready, seconds=60)
    full = find(resource_id="visorpr_graph_viewport")
    assert not find_bounds("Agenda"), "Navigation visible in full screen"
    assert not find_bounds("FM1 · Topología histórica"), "Header visible in full screen"
    assert graph_nodes().keys() == normal_nodes.keys(), "Nodes lost in full screen"
    path = OUT / f"immersive-{rotation}.png"
    screenshot(f"immersive-{rotation}", expected_rotation=rotation)
    import struct
    width, height = struct.unpack(">II", path.read_bytes()[16:24])
    assert full[2]-full[0] >= width*.9 and full[3]-full[1] >= height*.9, (full,width,height)
    assert (full[2]-full[0])*(full[3]-full[1]) > (normal[2]-normal[0])*(normal[3]-normal[1])
    no_feedback()
    if rotation == 0:
        tap(description="Salir de pantalla completa")
    else:
        shell("input", "keyevent", "KEYCODE_BACK")
    find("FM1 · Topología histórica")
    find("Agenda")
    until("restored viewport", lambda: close_enough(normal,find_bounds(resource_id="visorpr_graph_viewport") or (0,0,0,0)))
    restored = graph_nodes()
    assert restored.keys() == normal_nodes.keys()
    assert all(close_enough(normal_nodes[k],restored[k]) for k in normal_nodes), "Positions changed after immersive exit"
    result[f"fullscreen_{rotation}"] = {"normal": normal, "immersive": full, "display": [width,height]}
    result["passed"].append(f"fullscreen_{rotation}_and_restore")


def run():
    from drag_geometry import safe_drag_delta
    if "1" not in (shell("getprop", "ro.kernel.qemu"), shell("getprop", "ro.boot.qemu")):
        raise RuntimeError("Run on a disposable Android emulator")
    result["api"] = shell("getprop", "ro.build.version.sdk")
    result["source"] = "bundled historical FM1; not current activity"
    result["current_authenticated_monitor"] = "not_tested"
    shell("input", "keyevent", "KEYCODE_WAKEUP")
    shell("wm", "dismiss-keyguard")
    shell("wm", "size", "1200x1920")
    shell("wm", "density", "160")
    shell("settings", "put", "system", "accelerometer_rotation", "0")
    rotate(0)
    start_for_smoke()
    rotate(0)
    historical()
    no_feedback()
    result["passed"].append("feedback_absent")
    fullscreen_roundtrip(0)
    before = graph_nodes()
    target = "Nodo FM1 radar"
    dx,dy = safe_drag_delta(before,target)
    x,y = center(before[target])
    shell("input","swipe",x,y,x+dx,y+dy,650)
    moved = graph_nodes()
    assert moved.keys() == before.keys()
    assert not close_enough(before[target],moved[target])
    assert all(close_enough(before[k],moved[k]) for k in before if k != target)
    result["passed"].append("radar_moves_alone")
    screenshot("portrait-radar",expected_rotation=0)
    rotate(1)
    find("FM1 · Topología histórica")
    find(description=target)
    fullscreen_roundtrip(1)
    rotate(0)
    find(description=target)
    until("portrait position restored",lambda: close_enough(moved[target],find_bounds(description=target) or (0,0,0,0)))
    result["passed"].append("portrait_layout_restored")
    old_pid=shell("pidof",APP)
    assert old_pid
    shell("am","force-stop",APP)
    assert not adb("shell","pidof",APP,check=False)
    start_for_smoke()
    rotate(0)
    historical()
    until("persisted radar position",lambda: close_enough(moved[target],find_bounds(description=target) or (0,0,0,0)))
    result["passed"].append("position_persisted_after_restart")
    tap("Paquetes registrados (7)")
    tap("GOD-TEST-001:analyzer")
    find("Recorrido observado · 1 aristas")
    find("2026-11-30T03:36:20.438Z · RECEIVED · orders:analyzer:order")
    screenshot("historical-packet",expected_rotation=0)
    tap("Limpiar selección")
    no_feedback()
    result["passed"].append("historical_packet_selection")
    tap(description="Modo PR")
    tap("Agenda")
    find("Agenda de PR")
    no_feedback()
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
