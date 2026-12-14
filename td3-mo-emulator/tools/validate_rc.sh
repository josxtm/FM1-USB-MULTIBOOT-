#!/bin/sh
# Strict reproduction of the published Linux reference build and both fixtures.
set -eu
cd "$(dirname "$0")/.."
[ "$#" -eq 1 ] || { echo "usage: sh tools/validate_rc.sh NEW_OUTPUT_DIR" >&2; exit 2; }
out=$1
export LC_ALL=C PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,12) else "Python 3.12+ required")'
mkdir -p -- "$(dirname "$out")"
mkdir -- "$out"
date -u '+%Y-%m-%dT%H:%M:%SZ'
git rev-parse HEAD HEAD:td3-mo-emulator
uname -sm
python3 -V
git --version
"${CXX:-g++}" --version | head -n 1

# Read exact Git objects without switching other modules or importing their code here.
extract_source() {
    if ! git cat-file -e "$1:$2" 2>/dev/null; then
        git fetch --no-tags --no-write-fetch-head origin "$1"
    fi
    git show "$1:$2" > "$out/$3"
    (cd "$out" && printf '%s  %s\n' "$4" "$3" | sha256sum -c -)
}
extract_source 0f46056aa9df9de41c968295cf115b80001d48a5 fm1-link/midi_engine.py midi_engine.py \
    1d9ffcc1799e01f9438464e9918197338e665fec509135d557d54386262e8ced
extract_source ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee fm1-practice/knowledge-base/emulator/headless/lab_contract.py lab_contract.py \
    c12cc677cbe53a5a2758c3e2d56d01430bbddaee07613b6137aae566691e0e15
export TD3_LINK_SOURCE="$out/midi_engine.py" TD3_FM1_CONTRACT="$out/lab_contract.py"
export TD3MO_NATIVE="$out/build/native_voice"

sh tools/build_acid303.sh third_party/acid303 "$out/build"
(cd "$out/build" && sha256sum -c SHA256SUMS)
run_suite() {
    log="$out/$1.log"
    shift
    if ! python3 "$@" -B -m unittest discover -s tests -v > "$log" 2>&1; then
        cat "$log" >&2
        exit 1
    fi
    tail -n 4 "$log"
    # unittest returns success even for skips or an empty discovery.
    grep -qx 'OK' "$log" && [ "$(grep -c ' \.\.\. ok$' "$log")" -eq 132 ] || {
        echo "incomplete test suite: $log" >&2
        exit 1
    }
}
run_suite normal
(export PYTHONOPTIMIZE=1; run_suite optimized -O)

# Historical pins from TD3-CJ-001 and TD3-DJ-001, never read from the new session.
exe_pin=25e4c3f2ebcf6bd4cfb7e9f4c215e1f5f61612bb22b7efc77e51f68b782bebd0
native_pin=1dc2f52c65ddc28fb5c632cb96826fcdf302c160fdd42a9c1888e88eedb72811
ref_pin=c50fd157324a2863bedf0911c11b8b817d863a09ee5fb7e3439b713ef601dabd
(cd "$out/build" && printf '%s  native_voice\n' "$exe_pin" | sha256sum -c -)
python3 -m td3mo.run fixtures/native.json "$out/native" --backend native --executable "$TD3MO_NATIVE" > /dev/null
python3 -m td3mo.run fixtures/diagnostic.json "$out/reference" --backend reference > /dev/null
python3 -m td3mo.interop "$out/native" fixtures/native.json --expected-report-sha256 "$native_pin" \
    --expected-executable-sha256 "$exe_pin" > "$out/native-interop.json"
python3 -m td3mo.interop "$out/reference" fixtures/diagnostic.json \
    --expected-report-sha256 "$ref_pin" > "$out/reference-interop.json"
cmp "$out/native/trace.json" "$out/reference/trace.json"
cmp "$out/native/audio.wav" evidence/TD3-CJ-001/audio.wav
(cd "$out" && sha256sum midi_engine.py lab_contract.py build/native_voice build/tbtest \
    native/* reference/* *-interop.json > sessions.sha256 && sha256sum -c sessions.sha256)

# Consolidated acceptance: retain all previous evidence gates, then exercise the
# proposed universal scenario and the bank/panel/track audio with real DSP.
python3 -m td3mo.universal fixtures/td3-dj-002-scenario.json "$out/reference" fixtures/diagnostic.json \
    --expected-report-sha256 "$ref_pin" --fm1-contract "$TD3_FM1_CONTRACT" --link-source "$TD3_LINK_SOURCE" > "$out/universal-receipt.json"
(cd "$out" && printf '%s  universal-receipt.json\n' ec1002b652e5c8c06a53b3749b5acfd3aa5106c79dd40a55869bd92f939eb839 | sha256sum -c -)
python3 -m tools.check_rc1_track "$out/track-reference" --backend reference --with-bank
python3 -m tools.check_rc1_track "$out/track-native" --backend native --with-bank \
    --executable "$TD3MO_NATIVE" --expected-executable-sha256 "$exe_pin"
python3 -O -m tools.check_rc1_track "$out/track-reference-optimized" --backend reference --with-bank
python3 -O -m tools.check_rc1_track "$out/track-native-optimized" --backend native --with-bank \
    --executable "$TD3MO_NATIVE" --expected-executable-sha256 "$exe_pin"
diff -rq "$out/track-reference" "$out/track-reference-optimized"
diff -rq "$out/track-native" "$out/track-native-optimized"
(cd "$out" && sha256sum universal-receipt.json track-reference/* track-native/* \
    track-reference-optimized/* track-native-optimized/* > consolidated.sha256 && sha256sum -c consolidated.sha256)
echo "TD3-RC1 consolidated acceptance PASS (132 tests per mode, offline scope only)"
