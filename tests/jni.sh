#!/usr/bin/env bash
set -euo pipefail
: "${TOOLS:?Set TOOLS as for Android build}"
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
CARGO_PROFILE_RELEASE_PANIC=abort cargo build --release --frozen --lib
INCLUDE="$TOOLS/android-ndk-r27c/toolchains/llvm/prebuilt/linux-x86_64/sysroot/usr/include"
cp "$INCLUDE/jni.h" "$WORK"
gcc -I"$WORK" -shared -fPIC -O2 -Wl,-z,defs,--exclude-libs,ALL android/bridge.c target/release/libfm1_flow_lab.a -lm -ldl -lpthread -o "$WORK/libflow.so"
java -jar "$TOOLS/ecj.jar" -8 -proc:none -d "$WORK" android/StreamMidi.java tests/MidiCheck.java tests/Lab.java
java -cp "$WORK" org.fm1.flowlab.MidiCheck
java -Djava.library.path="$WORK" -cp "$WORK" org.fm1.flowlab.Lab "$1"
