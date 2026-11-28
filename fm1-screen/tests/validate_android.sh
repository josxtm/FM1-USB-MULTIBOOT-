#!/usr/bin/env bash
set -euo pipefail

device="$1"
build="$2"
label="$3"
folder=fm1-screen/distribution
output="$folder/screenshots"
apk="$folder/FM1-SCREEN-v1.0-comp.$label.apk"
baseline=()
mkdir -p "$output"

if [[ "$build" == '29' ]]; then
    # The debug fixture always supports DEMO and is signed with the instrumentation APK's key.
    apk=fm1-screen/test-distribution/test-target.apk
    baseline=("$folder/baseline/FM1-SCREEN-v1.0-comp.028.apk")
    adb install "$apk"
    adb install fm1-screen/test-distribution/tests.apk
    adb shell am instrument -w com.josxtm.fm1screen.test/com.josxtm.fm1screen.CompatibilityInstrumentation |
        tee "$output/compatibility-instrumentation.txt"
    grep -F 'FM1_COMPATIBILITY_PASS' "$output/compatibility-instrumentation.txt"
    adb uninstall com.josxtm.fm1screen.test
    adb uninstall com.josxtm.fm1screen
elif [[ "$build" == '19' ]]; then
    baseline=("$folder/baseline/FM1-SCREEN-v1.0-comp.018.apk")
fi

python3 fm1-screen/tests/android_smoke.py "$apk" "$output" "$device" "$build" "${baseline[@]}"
