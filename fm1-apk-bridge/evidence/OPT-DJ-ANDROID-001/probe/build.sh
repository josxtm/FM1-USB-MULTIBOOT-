#!/usr/bin/env bash
set -euo pipefail
: "${ANDROID_HOME:?SDK privado requerido}" "${ECJ_JAR:?ECJ fijado requerido}" "${PROBE_KEYSTORE:?keystore QA desechable requerido}"
here=$(cd -- "$(dirname -- "$0")" && pwd)
cd "$here"
test ! -e out
mkdir -p out/classes out/dex
sdk="$ANDROID_HOME/platforms/android-35/android.jar"
bt="$ANDROID_HOME/build-tools/35.0.0"
java -jar "$ECJ_JAR" -source 8 -target 8 -bootclasspath "$sdk" -d out/classes $(find src -type f -name '*.java' | sort)
"$bt/d8" --min-api 31 --lib "$sdk" --output out/dex $(find out/classes -type f -name '*.class' | sort)
"$bt/aapt2" compile --dir res -o out/resources.zip
"$bt/aapt2" link -I "$sdk" --manifest AndroidManifest.xml -o out/unsigned.apk out/resources.zip
(cd out/dex; zip -q -X ../unsigned.apk classes.dex)
"$bt/zipalign" -f 4 out/unsigned.apk out/aligned.apk
"$bt/apksigner" sign --ks "$PROBE_KEYSTORE" --ks-key-alias fab-local --ks-pass pass:lab-only --key-pass pass:lab-only --out out/probe.apk out/aligned.apk
"$bt/apksigner" verify --verbose --print-certs out/probe.apk
sha256sum out/probe.apk
touch out/signed.ready
