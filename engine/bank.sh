#!/usr/bin/env bash
# Run from repository root with the approved private FMX and the x86-64 sidecar.
set -euo pipefail
bash engine/verify-deps.sh
CARGO_PROFILE_RELEASE_PANIC=abort cargo build --frozen --lib --release
bash engine/configure.sh desktop
cmake --build target/desktop --target bench -j2
g++ -std=c++17 -I"$WAMR/core/iwasm/include" -O2 -pthread tests/fifo.cpp -o target/fifo-test
target/fifo-test
for b in 1000 46060 1001; do
  date -u +%FT%TZ
  target/desktop/bench "$1" "$2" "$b"
done
