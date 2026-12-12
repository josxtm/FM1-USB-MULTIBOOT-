#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
out=${1:?new absolute path of APK}
assets=${2:?absolute path of staged assets}
sdk=${ANDROID_HOME:-${ANDROID_SDK_ROOT:?Android SDK required}}
tools="$sdk/build-tools/35.0.0"
platform="$sdk/platforms/android-35/android.jar"
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
[[ "$out" == /* && "$assets" == /* && ! -e "$out" ]]
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
pkg=com.josxtm.fm1screen.lab
mkdir "$work/classes" "$work/dex"
mkdir -p "$work/assets/felucca-lab"
cp "$assets"/{felucca.wasm,felucca-bridge.wasm,recipe.json} "$work/assets/felucca-lab/"
cp "$root/assets/felucca-lab/"{kernel.js,replay.js} "$work/assets/felucca-lab/"
cat > "$work/AndroidManifest.xml" <<'MANIFEST'
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.josxtm.fm1screen.lab">
  <uses-sdk android:minSdkVersion="29" android:targetSdkVersion="35"/>
  <application android:label="Felucca virtual lab" android:debuggable="true" android:allowBackup="false">
    <activity android:name=".FeluccaLabActivity" android:exported="false"/>
  </application>
  <instrumentation android:name="com.josxtm.fm1screen.lab.FeluccaLab"
    android:targetPackage="com.josxtm.fm1screen.lab" android:label="Felucca offline laboratory"/>
</manifest>
MANIFEST
cat > "$work/FeluccaLab.java" <<'JAVA'
package com.josxtm.fm1screen.lab;

import android.app.Activity;
import android.app.Instrumentation;
import android.os.Bundle;
import android.util.Log;
import com.josxtm.fm1screen.felucca.FeluccaDeviceProbe;
import com.josxtm.fm1screen.felucca.FeluccaPanelProbe;

public final class FeluccaLab extends Instrumentation {
    @Override public void onCreate(Bundle args) {
        super.onCreate(args);
        start();
    }
    @Override public void onStart() {
        Bundle result = new Bundle();
        try {
            FeluccaDeviceProbe.verify(this);
            FeluccaPanelProbe.verify(this);
            result.putString("result", "FM1_FELUCCA_OFFLINE_PASS");
            finish(Activity.RESULT_OK, result);
        } catch (Exception | AssertionError error) {
            Log.e("FeluccaProbe", "Lab failure", error);
            result.putString("error", Log.getStackTraceString(error));
            finish(Activity.RESULT_CANCELED, result);
        }
    }
}
JAVA
javac --release 17 -cp "$platform" -d "$work/classes" \
  "$root/app/src/main/java/com/josxtm/fm1screen/felucca/"{FeluccaOfflinePreview.java,Rgb565.java,FeluccaVirtualPanel.java} \
  "$root/app/src/androidTest/java/com/josxtm/fm1screen/felucca/FeluccaDeviceProbe.java" "$root/app/src/debug/java/com/josxtm/fm1screen/lab/FeluccaLabActivity.java" "$root/app/src/androidTest/java/com/josxtm/fm1screen/felucca/FeluccaPanelProbe.java" "$work/FeluccaLab.java"
jar --create --file "$work/classes.jar" -C "$work/classes" .
"$tools/d8" --min-api 29 --lib "$platform" --output "$work/dex" "$work/classes.jar"
"$tools/aapt2" link -I "$platform" --manifest "$work/AndroidManifest.xml" \
  -A "$work/assets" -o "$work/unsigned.apk"
zip -q -j "$work/unsigned.apk" "$work/dex/classes.dex"
"$tools/zipalign" -f 4 "$work/unsigned.apk" "$work/aligned.apk"
keytool -genkeypair -alias lab -keystore "$work/local-test.jks" -storepass labonly \
  -keypass labonly -keyalg RSA -keysize 2048 -validity 2 -dname 'CN=Felucca Local Lab'
"$tools/apksigner" sign --ks "$work/local-test.jks" --ks-pass pass:labonly \
  --key-pass pass:labonly --out "$out" "$work/aligned.apk"
"$tools/apksigner" verify "$out"
"$tools/aapt2" dump permissions "$out" | grep -Fx "package: $pkg"
if "$tools/aapt2" dump permissions "$out" | grep -q '^uses-permission'; then
  echo 'Unexpected permissions in the laboratory APK' >&2
  exit 1
fi
