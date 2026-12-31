#!/usr/bin/env bash
# Differential package: preserve the entire verified 0.4.0 native payload byte-for-byte.
set -euo pipefail
cd "$(dirname "$0")/.."
grep -q 'android:versionName="0.4.1"' android/AndroidManifest.xml || { echo "Historical 0.4.1 builder; use android/build.sh for 0.5.0"; exit 1; }
: "${TOOLS:?SDK35, build tools35, ECJ 3.39}"
: "${BASE_APK:?Original signed 0.4.0 APK absolute path}"
: "${LAB_KEY:?Private experimental key outside source}"
: "${LAB_PASS:?Local signing password in environment}"
export LAB_PASS
B="$TOOLS/android-15"; J="$TOOLS/android-35/android.jar"
DEST="${OUT:-$PWD/target/FM1-FLOW-LAB-004-0.4.1-arm64.apk}"
mkdir -p "$(dirname "$DEST")"
echo "fc3cfa48bae0409e438cd9ef994753a54504f7798979cd15b49202623c362f19  $BASE_APK"|sha256sum -c -
"$B/apksigner" verify "$BASE_APK"
WORK=$(mktemp -d)
trap 'rm -rf -- "$WORK"' EXIT
mkdir -p "$WORK"/{lib/arm64-v8a,classes,assets,dex}
unzip -p "$BASE_APK" lib/arm64-v8a/libflow.so > "$WORK/lib/arm64-v8a/libflow.so"
echo "e186e44f9bac8014868091f7ed2e16c183efa00cd88a63b883672a26b1ea5d16  $WORK/lib/arm64-v8a/libflow.so"|sha256sum -c -
unzip -p "$BASE_APK" assets/NOTICE.txt > "$WORK/assets/NOTICE.txt"
cmp "$WORK/assets/NOTICE.txt" android/NOTICE.txt
java -jar "$TOOLS/ecj.jar" -8 -proc:none -bootclasspath "$J:$B/core-lambda-stubs.jar" -d "$WORK/classes" android/*.java
"$B/d8" --min-api 26 --release --lib "$J" --output "$WORK/dex" "$WORK"/classes/org/fm1/flowlab/*.class
"$B/aapt2" link -I "$J" --manifest android/AndroidManifest.xml -A "$WORK/assets" -o "$WORK/base.apk"
(cd "$WORK"; cp dex/classes.dex .; zip -q base.apk classes.dex; zip -0q base.apk lib/arm64-v8a/libflow.so)
"$B/zipalign" -P 16 -f 4 "$WORK/base.apk" "$WORK/aligned.apk"
if [[ ! -f "$LAB_KEY" ]]; then
 (umask 077; keytool -genkeypair -keystore "$LAB_KEY" -alias lab -keyalg RSA -keysize 3072 -validity 3650 -dname "CN=FM1 Flow Lab Test 0.4.1" -storepass:env LAB_PASS -keypass:env LAB_PASS)
fi
"$B/apksigner" sign --ks "$LAB_KEY" --ks-key-alias lab --ks-pass env:LAB_PASS --v4-signing-enabled false --out "$DEST" "$WORK/aligned.apk"
"$B/apksigner" verify --verbose --print-certs "$DEST"
"$B/zipalign" -c -P 16 4 "$DEST"
"$B/aapt2" dump badging "$DEST"
"$B/aapt2" dump permissions "$DEST"
unzip -t "$DEST"
cmp <(unzip -p "$DEST" lib/arm64-v8a/libflow.so) "$WORK/lib/arm64-v8a/libflow.so"
sha256sum "$DEST"
