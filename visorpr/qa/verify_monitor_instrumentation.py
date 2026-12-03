"""Fail closed unless the real system-bar instrumentation test actually passed."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CLASS = "com.josxtm.visorpr.features.viewer.FullscreenInsetsTest"
NAME = "fullscreenHidesAndRestoresActualSystemBars"


def verify(root):
    cases = []
    for path in root.rglob("TEST-*.xml"):
        suite = ET.parse(path).getroot()
        cases.extend(c for c in suite.iter("testcase") if c.get("classname") == CLASS)
    if len(cases) != 1 or cases[0].get("name") != NAME:
        raise ValueError("Missing or duplicate fullscreen instrumentation evidence")
    if any(cases[0].find(x) is not None for x in ("failure", "error", "skipped")):
        raise ValueError("Fullscreen instrumentation did not pass")
    return {"test": NAME, "status": "passed", "physical_device": False}


if __name__ == "__main__":
    result = verify(Path(sys.argv[1]))
    out = Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
