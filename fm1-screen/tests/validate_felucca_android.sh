#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
api=${1:?API 29 or 35}
out=${2:?evidence directory}
[[ "$api" == 29 || "$api" == 35 ]]
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
apk=${3:-}
app=com.josxtm.fm1screen
if [[ -n "$apk" ]]; then app=com.josxtm.fm1screen.lab; fi
mkdir -p "$out"
mapfile -t serials < <(adb devices | awk 'NR > 1 && NF {print $1}')
[[ "${#serials[@]}" == 1 && "${serials[0]}" =~ ^emulator-[0-9]+$ ]]
d=(adb -s "${serials[0]}")
prop() { "${d[@]}" shell getprop "$1" | tr -d '\r'; }
[[ "$(prop ro.kernel.qemu)" == 1 && "$(prop ro.build.version.sdk)" == "$api" ]]
[[ "$(prop ro.product.cpu.abi)" == x86_64 ]]
# Connectivity changes are asynchronous on a freshly booted emulator.
# Require two consecutive independent observations before installation/probe.
ready=0
for attempt in {1..30}; do
  "${d[@]}" shell cmd connectivity airplane-mode enable
  "${d[@]}" shell svc wifi disable
  "${d[@]}" shell svc data disable
  {
    printf 'airplane_mode_on='; "${d[@]}" shell settings get global airplane_mode_on | tr -d '\r'
    printf 'wifi_on='; "${d[@]}" shell settings get global wifi_on | tr -d '\r'
    printf 'mobile_data='; "${d[@]}" shell settings get global mobile_data | tr -d '\r'
  } | tee "$out/network-settings.txt"
  "${d[@]}" shell dumpsys connectivity | tr -d '\r' > "$out/connectivity.txt"
  {
    echo "attempt=$attempt"
    cat "$out/network-settings.txt"
    grep -Ei '^[[:space:]]*Active default network:' "$out/connectivity.txt" || true
  } >> "$out/network-preflight-history.txt"
  if grep -Fxq 'airplane_mode_on=1' "$out/network-settings.txt" &&
     grep -Fxq 'wifi_on=0' "$out/network-settings.txt" &&
     grep -Eiq '^[[:space:]]*Active default network:[[:space:]]+(none|null)[[:space:]]*$' "$out/connectivity.txt"; then
    ready=$((ready+1))
    if [[ "$ready" == 2 ]]; then break; fi
  else
    ready=0
  fi
  sleep 2
done
if [[ "$ready" != 2 ]]; then
  echo 'Could not verify stable offline routing and disabled Wi-Fi' >&2
  exit 1
fi
echo 'Stable offline preflight PASS'
"${d[@]}" shell dumpsys webviewupdate > "$out/webview.txt"
"${d[@]}" shell dumpsys midi > "$out/midi-before.txt"
if [[ -n "$apk" ]]; then
  "${d[@]}" install -r "$apk"
  runner="$app/$app.FeluccaLab"
  args=()
else
  "${d[@]}" install -r "$here/app/build/outputs/apk/debug/app-debug.apk"
  "${d[@]}" install -r "$here/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk"
  runner="$app.test/$app.CompatibilityInstrumentation"
  args=(-e feluccaOffline true)
fi
"${d[@]}" logcat -c
rc=0
timeout 240 "${d[@]}" shell am instrument -w "${args[@]}" "$runner" \
  | tee "$out/instrumentation.txt" || rc=$?
"${d[@]}" logcat -d -v brief FeluccaProbe:I chromium:W '*:S' > "$out/webview-probe.txt"
"${d[@]}" shell dumpsys midi > "$out/midi-after.txt"
"${d[@]}" shell dumpsys connectivity | tr -d '\r' > "$out/connectivity-after.txt"
grep -Eiq '^[[:space:]]*Active default network:[[:space:]]+(none|null)[[:space:]]*
[[ "$rc" == 0 ]]
tr -d "\r" < "$out/instrumentation.txt" > "$out/instrumentation.normalized.txt"
grep -Fx 'INSTRUMENTATION_RESULT: result=FM1_FELUCCA_OFFLINE_PASS' "$out/instrumentation.normalized.txt"
grep -Fx 'INSTRUMENTATION_CODE: -1' "$out/instrumentation.normalized.txt"
grep -F 'PANEL_FRAME original be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642' "$out/webview-probe.txt"
grep -F 'PANEL_FRAME bridge 05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0' "$out/webview-probe.txt"
grep -F 'PANEL_LIFECYCLE_PASS' "$out/webview-probe.txt"
for route in original bridge; do
  "${d[@]}" exec-out run-as "$app" cat "files/virtual-${route}.png" > "$out/virtual-${route}.png"
done
/usr/bin/python3 - "$api" "$out" <<'PY'
import hashlib, json, pathlib, re, statistics, sys
from PIL import Image
api, directory = int(sys.argv[1]), pathlib.Path(sys.argv[2])
events = {"BASE": [], "FRAME": [], "AFTER": []}
for line in (directory / "webview-probe.txt").read_text().splitlines():
    m = re.search(r"FeluccaProbe\s*\(\s*\d+\):\s*(BASE|FRAME|AFTER) (\{.*\})$", line)
    if m:
        events[m[1]].append(json.loads(m[2]))
assert len(events["BASE"]) == len(events["AFTER"]) == 1 and len(events["FRAME"]) == 20
assert events["BASE"][0]["api"] == api and events["BASE"][0]["abi"] == "x86_64"
assert events["AFTER"][0]["cancelSuppressedCallbacks"] is True
expected = {
  "original": "be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642",
  "bridge": "05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0",
}
report = {}
for route, digest in expected.items():
    frames = [row for row in events["FRAME"] if row["route"] == route]
    assert [row["cycle"] for row in frames] == list(range(10))
    assert all(row["rgb565_sha256"] == digest and row["width"] == row["height"] == 240
               and row["provenance"] == "virtual-offline" and not row["liveSynchronized"]
               for row in frames)
    png = directory / f"virtual-{route}.png"
    with Image.open(png) as bitmap:
        assert bitmap.size == (240, 240)
        rgb565 = bytearray()
        for r, g, b, a in bitmap.convert("RGBA").getdata():
            assert a == 255
            rgb565.extend((r & 248 | g >> 5, (g & 28) << 3 | b >> 3))
    assert hashlib.sha256(rgb565).hexdigest() == digest
    ms = [row["durationMs"] for row in frames]
    report[route] = {
        "firstMs": ms[0], "medianSubsequentMs": statistics.median(ms[1:]),
        "maximumMs": max(ms), "maximumPostSessionAppPssKiB": max(row["appPssKiB"] for row in frames),
        "pngSha256": hashlib.sha256(png.read_bytes()).hexdigest(),
    }
events["summary"] = report
events["target"] = "disposable Android emulator; not physical instrument"
(directory / "result.json").write_text(json.dumps(events, indent=2) + "\n")
PY
 "$out/connectivity-after.txt"
[[ "$("${d[@]}" shell settings get global airplane_mode_on | tr -d '\r')" == 1 ]]
[[ "$("${d[@]}" shell settings get global wifi_on | tr -d '\r')" == 0 ]]

[[ "$rc" == 0 ]]
tr -d "\r" < "$out/instrumentation.txt" > "$out/instrumentation.normalized.txt"
grep -Fx 'INSTRUMENTATION_RESULT: result=FM1_FELUCCA_OFFLINE_PASS' "$out/instrumentation.normalized.txt"
grep -Fx 'INSTRUMENTATION_CODE: -1' "$out/instrumentation.normalized.txt"
grep -F 'PANEL_FRAME original be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642' "$out/webview-probe.txt"
grep -F 'PANEL_FRAME bridge 05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0' "$out/webview-probe.txt"
grep -F 'PANEL_LIFECYCLE_PASS' "$out/webview-probe.txt"
for route in original bridge; do
  "${d[@]}" exec-out run-as "$app" cat "files/virtual-${route}.png" > "$out/virtual-${route}.png"
done
/usr/bin/python3 - "$api" "$out" <<'PY'
import hashlib, json, pathlib, re, statistics, sys
from PIL import Image
api, directory = int(sys.argv[1]), pathlib.Path(sys.argv[2])
events = {"BASE": [], "FRAME": [], "AFTER": []}
for line in (directory / "webview-probe.txt").read_text().splitlines():
    m = re.search(r"FeluccaProbe\s*\(\s*\d+\):\s*(BASE|FRAME|AFTER) (\{.*\})$", line)
    if m:
        events[m[1]].append(json.loads(m[2]))
assert len(events["BASE"]) == len(events["AFTER"]) == 1 and len(events["FRAME"]) == 20
assert events["BASE"][0]["api"] == api and events["BASE"][0]["abi"] == "x86_64"
assert events["AFTER"][0]["cancelSuppressedCallbacks"] is True
expected = {
  "original": "be958ccdd96fa929898101e6677192c0f6732683456668be04d62c7009378642",
  "bridge": "05c817275cb37744f9e5b03bbb9ed0a98d2c61f7d249b3a8a1141ddfeee5a7b0",
}
report = {}
for route, digest in expected.items():
    frames = [row for row in events["FRAME"] if row["route"] == route]
    assert [row["cycle"] for row in frames] == list(range(10))
    assert all(row["rgb565_sha256"] == digest and row["width"] == row["height"] == 240
               and row["provenance"] == "virtual-offline" and not row["liveSynchronized"]
               for row in frames)
    png = directory / f"virtual-{route}.png"
    with Image.open(png) as bitmap:
        assert bitmap.size == (240, 240)
        rgb565 = bytearray()
        for r, g, b, a in bitmap.convert("RGBA").getdata():
            assert a == 255
            rgb565.extend((r & 248 | g >> 5, (g & 28) << 3 | b >> 3))
    assert hashlib.sha256(rgb565).hexdigest() == digest
    ms = [row["durationMs"] for row in frames]
    report[route] = {
        "firstMs": ms[0], "medianSubsequentMs": statistics.median(ms[1:]),
        "maximumMs": max(ms), "maximumPostSessionAppPssKiB": max(row["appPssKiB"] for row in frames),
        "pngSha256": hashlib.sha256(png.read_bytes()).hexdigest(),
    }
events["summary"] = report
events["target"] = "disposable Android emulator; not physical instrument"
(directory / "result.json").write_text(json.dumps(events, indent=2) + "\n")
PY
