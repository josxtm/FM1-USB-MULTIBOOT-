#!/bin/sh
# Build the original upstream offline voice harness, not the MPC plugin or SDK.
set -eu
[ "$#" -eq 2 ] || { echo "usage: sh tools/build_acid303.sh CHECKOUT OUTPUT_DIR" >&2; exit 2; }
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
src=$1
out=$2
if [ ! -e "$src" ]; then
    PIN=$(python3 "$HERE/verify_acid303.py" --revision)
    git clone --no-checkout https://github.com/sd88me/mpc-vst-acid303.git "$src"
    git -C "$src" checkout --detach "$PIN"
fi
python3 "$HERE/verify_acid303.py" "$src"
mkdir -p "$out"
L="$src/src/lemus"
${CXX:-g++} -O3 -std=c++17 -I"$L" "$src/tools/voicetest/tbtest.cpp" "$L/voice.cpp" "$L/oversampler.cpp" -o "$out/tbtest"
${CXX:-g++} -O3 -std=c++17 -I"$L" "$HERE/native_voice.cpp" "$L/voice.cpp" "$L/oversampler.cpp" -o "$out/native_voice"
# Use upstream defaults even if a caller has set experimental tuning switches.
unset TB_DF TB_WARP TB_SQTOL TB_P1TOL TB_TOL TB_CTL TB_FASTMS TB_FULLMS TB_MIN
"$out/tbtest" time > "$out/time.log"
"$out/tbtest" df > "$out/df.log"
if [ "$(grep -c '^all at max, muffler [012]: finite, peak ' "$out/df.log")" != 3 ]; then
    echo "incomplete or non-finite Devil Fish stress run" >&2
    exit 5
fi
(cd "$out" && sha256sum tbtest native_voice time.log df.log > SHA256SUMS)
echo "Harness ran; inspect logs. No TD-3-MO physical fidelity claim."
