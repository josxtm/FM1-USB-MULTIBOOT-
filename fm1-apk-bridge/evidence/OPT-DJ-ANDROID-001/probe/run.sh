#!/usr/bin/env bash
# Usar solo dentro de un AVD desechable autorizado, con servidor ADB local.
set -euo pipefail
serial=${1:?serial emulator-NNNN explícito}
preflight=${2:?ruta al android_preflight.py canónico}
test "$#" -eq 2
[[ "$serial" =~ ^emulator-[0-9]{4,5}$ ]]
test "$(sha256sum "$preflight" | cut -d' ' -f1)" = 704c84e88b1ca6606ac471d9acd235376b806c05fb2d89a5210a8f043ccd80d2
cd -- "$(dirname -- "$0")"
test -f out/signed.ready
python3 "$preflight" --serial "$serial"
pkg=io.github.josxtm.fab.synthetic
old="$(adb -s "$serial" shell pm list packages "$pkg")"
if [[ "$old" == *"package:$pkg"* ]]; then
    echo "La sonda ya existe: usar un AVD limpio; no se sobrescribe." >&2
    exit 2
fi
adb -s "$serial" shell getprop ro.build.fingerprint
adb -s "$serial" install out/probe.apk
trap 'adb -s "$serial" uninstall "$pkg" >&2' EXIT
out="$(mktemp)"
trap 'rm -f -- "$out"; adb -s "$serial" uninstall "$pkg" >&2' EXIT
timeout 35s adb -s "$serial" shell am instrument -w -r "$pkg/.Probe" | tee "$out"
grep -q 'PASS_TYPE_VIRTUAL_SYNTHETIC_3_OF_3' "$out"
grep -q 'INSTRUMENTATION_CODE: -1' "$out"
