#!/usr/bin/env python3
"""Check translation parity without Android or Gradle dependencies."""
from collections import Counter
from pathlib import Path
import re
import xml.etree.ElementTree as ET

RES = Path(__file__).resolve().parents[1] / "app/src/main/res"
LOCALES = ("values", "values-en", "values-de", "values-fr",
           "values-zh-rCN", "values-ja", "values-ru")
FORMAT = re.compile(r"%%|%(\d+)\$([a-zA-Z])")

def load(locale):
    root = ET.parse(RES / locale / "strings.xml").getroot()
    assert root.tag == "resources", locale
    strings = {}
    for node in root.findall("string"):
        key = node.attrib["name"]
        assert key not in strings, f"{locale}: duplicate {key}"
        value = "".join(node.itertext())
        assert value.strip(), f"{locale}: empty {key}"
        if node.attrib.get("translatable") == "false":
            continue
        strings[key] = Counter(m.group() for m in FORMAT.finditer(value))
    return strings

base = load(LOCALES[0])
assert base, "Empty reference"
for locale in LOCALES:
    actual = load(locale)
    assert actual.keys() == base.keys(), (
        locale, sorted(base.keys() - actual.keys()), sorted(actual.keys() - base.keys()))
    for key in base:
        assert actual[key] == base[key], f"{locale}: format mismatch {key}"
    print(f"{locale}: {len(actual)} keys, parity PASS")
print(f"{len(base) * len(LOCALES)} localized strings verified")
