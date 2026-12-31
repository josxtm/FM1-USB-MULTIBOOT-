#!/usr/bin/env bash
# Check the actual signed package against both original private inputs.
set -euo pipefail
APK=${APK:-release/FM1-FLOW-LAB-003-0.4.0-arm64.apk}
B="$TOOLS/android-15"
"$B/apksigner" verify --verbose --print-certs "$APK"
"$B/zipalign" -c -P 16 -v 4 "$APK"
"$B/aapt2" dump permissions "$APK"
if "$B/aapt2" dump permissions "$APK" | grep 'uses-permission'; then exit 1; fi
python3 tests/check_apk.py "$APK" "$1" "$2"
if target/desktop/bench4 "$1" "$2" 1; then echo 'wrong architecture accepted'; exit 1; fi
echo 'PASS x86_64 benchmark rejected ARM binary before loading'
