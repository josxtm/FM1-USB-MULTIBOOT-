#!/usr/bin/env bash
set -eu
if [ "$1" = android ]; then
  cmake -S engine -B target/mobile -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" \
    -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-26 -DANDROID_STL=c++_static \
    -DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON -DRUSTLIB="${CARGO_TARGET_DIR:-$PWD/target}/aarch64-linux-android/release/libfm1_flow_lab.a"
else
  cmake -S engine -B target/desktop -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DRUSTLIB="$PWD/target/release/libfm1_flow_lab.a"
fi
