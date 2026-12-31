#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${TOOLS:?Absolute path to extracted build tools, platform, ECJ and NDK}"
: "${LAB_KEY:?Specify a private path outside source for a local test keystore}"
: "${LAB_PASS:?Set LAB_PASS before signing}"
export LAB_PASS
B="$TOOLS/android-15"
J="$TOOLS/android-35/android.jar"
export NDK="$TOOLS/android-ndk-r27c"
N="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
bash engine/verify-deps.sh
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$N/aarch64-linux-android26-clang"
DEST="${OUT:-$PWD/target/FM1-FLOW-LAB-007-0.7.0-arm64.apk}"
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
cd "$WORK"
mkdir -p lib/arm64-v8a classes assets dex
cd - >/dev/null
cp android/NOTICE.txt "$WORK/assets/"
CARGO_PROFILE_RELEASE_PANIC=abort cargo build --frozen --lib --release --target aarch64-linux-android
bash engine/configure.sh android
cmake --build target/mobile --target flow -j4
cp target/mobile/libflow.so "$WORK/lib/arm64-v8a/libflow.so"
java -jar "$TOOLS/ecj.jar" -8 -proc:none -bootclasspath "$J:$B/core-lambda-stubs.jar" -d "$WORK/classes" android/*.java
"$B/d8" --min-api 26 --release --lib "$J" --output "$WORK/dex" "$WORK"/classes/org/fm1/flowlab/*.class
"$B/aapt2" link -I "$J" --manifest android/AndroidManifest.xml -A "$WORK/assets" -o "$WORK/base.apk"
(cd "$WORK"; cp dex/classes.dex .; zip -q base.apk classes.dex; zip -0q base.apk lib/arm64-v8a/libflow.so)
"$B/zipalign" -P 16 -f 4 "$WORK/base.apk" "$WORK/aligned.apk"
if [[ ! -f "$LAB_KEY" ]]; then
    (umask 077; keytool -genkeypair -keystore "$LAB_KEY" -alias lab -keyalg RSA -keysize 3072 -validity 3650 -dname "CN=FM1 Flow Lab Test" -storepass:env LAB_PASS -keypass:env LAB_PASS)
fi
"$B/apksigner" sign --ks "$LAB_KEY" --ks-key-alias lab --ks-pass env:LAB_PASS --v4-signing-enabled false --out "$DEST" "$WORK/aligned.apk"
"$B/apksigner" verify --verbose --print-certs "$DEST"
"$B/zipalign" -c -P 16 4 "$DEST"
"$B/aapt2" dump badging "$DEST"
"$B/aapt2" dump permissions "$DEST"
unzip -t "$DEST"
"$N/llvm-readelf" -h -l -d --dyn-syms "$WORK/lib/arm64-v8a/libflow.so" | grep -E 'Machine:|LOAD |NEEDED|Java_org'
sha256sum "$DEST"
