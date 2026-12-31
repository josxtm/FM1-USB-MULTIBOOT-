#!/usr/bin/env bash
# Linux AArch64 functional test, separate from the Android build. Use pinned binary only.
set -eu
[ "$(sha256sum < "$1" |cut -c1-64)" = b3be5876d7417a52ddba7a2691b94f1a7a0922fde2f205e704c1c975433671bb ]
[ "$(sha256sum < "$2" |cut -c1-64)" = 4134df0ffa347221c7d731f4956f21b0ea599791d8945b4889e4388e69e8505c ]
BIN="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
SYS="$ARMQA/usr/aarch64-linux-gnu"
G="$ARMQA/usr/lib/gcc-cross/aarch64-linux-gnu/14"
cmake -S engine -B target/arm-test -G Ninja -DCMAKE_BUILD_TYPE=Release \
 -DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY -DCMAKE_SYSTEM_NAME=Linux \
 -DCMAKE_SYSTEM_PROCESSOR=aarch64 -DCMAKE_SYSROOT="$SYS" \
 -DCMAKE_C_COMPILER="$BIN/clang" -DCMAKE_CXX_COMPILER="$BIN/clang++" -DCMAKE_ASM_COMPILER="$BIN/clang" \
 -DCMAKE_C_COMPILER_TARGET=aarch64-linux-gnu -DCMAKE_CXX_COMPILER_TARGET=aarch64-linux-gnu \
 -DCMAKE_ASM_COMPILER_TARGET=aarch64-linux-gnu -DWAMR_BUILD_TARGET=AARCH64
cmake --build target/arm-test --target vmlib -j2
CARGO_PROFILE_RELEASE_PANIC=abort cargo rustc --release --frozen --lib --crate-type staticlib --target aarch64-unknown-linux-gnu
"$BIN/clang++" -O2 --target=aarch64-linux-gnu --sysroot="$SYS" -nostdinc++ -std=c++17 \
 -isystem "$SYS/include/c++/14" -isystem "$SYS/include/c++/14/aarch64-linux-gnu" \
 -I"$WAMR/core/iwasm/include" -c tests/arm.cpp -o target/arm-test/qa.o
"$BIN/ld.lld" --sysroot="$ARMQA" -static -o target/arm-test/qa "$SYS/lib/crt1.o" "$SYS/lib/crti.o" "$G/crtbeginT.o" \
 target/arm-test/qa.o target/arm-test/wamr/libiwasm.a target/aarch64-unknown-linux-gnu/release/libfm1_flow_lab.a \
 -L"$G" -L"$SYS/lib" --start-group -lstdc++ -lm -lgcc -lgcc_eh -lc -lpthread -ldl --end-group "$G/crtend.o" "$SYS/lib/crtn.o"
"$ARMQA/usr/bin/qemu-aarch64" --version | head -1
"$ARMQA/usr/bin/qemu-aarch64" target/arm-test/qa "$1" "$2"
