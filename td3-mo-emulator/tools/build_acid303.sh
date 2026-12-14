#!/bin/sh
# Build the original upstream offline voice harness, not the MPC plugin or SDK.
set -eu
PIN=a4b6d227000abaac707228fcf0f5f448b2519a92
[ "$#" -eq 2 ] || { echo "usage: sh tools/build_acid303.sh CHECKOUT OUTPUT_DIR" >&2; exit 2; }
src=$1
out=$2
if [ ! -e "$src" ]; then
    git clone --no-checkout https://github.com/sd88me/mpc-vst-acid303.git "$src"
    git -C "$src" checkout --detach "$PIN"
fi
[ "$(git -C "$src" rev-parse HEAD)" = "$PIN" ] || { echo "wrong upstream revision" >&2; exit 3; }
[ -z "$(git -C "$src" status --porcelain)" ] || { echo "upstream checkout not clean" >&2; exit 4; }
mkdir -p "$out"
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
L="$src/src/lemus"
${CXX:-g++} -O3 -std=c++17 -I"$L" "$src/tools/voicetest/tbtest.cpp" "$L/voice.cpp" "$L/oversampler.cpp" -o "$out/tbtest"
${CXX:-g++} -O3 -std=c++17 -I"$L" "$HERE/native_voice.cpp" "$L/voice.cpp" "$L/oversampler.cpp" -o "$out/native_voice"
"$out/tbtest" time > "$out/time.log"
"$out/tbtest" df > "$out/df.log"
sha256sum "$out/tbtest" "$out/native_voice" "$out/time.log" "$out/df.log" > "$out/SHA256SUMS"
echo "Harness ran; inspect logs. No TD-3-MO physical fidelity claim."
