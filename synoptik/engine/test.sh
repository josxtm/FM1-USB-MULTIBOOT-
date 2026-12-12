#!/bin/sh
# No network, Gradle, camera or Android SDK. See README for the two inputs.
set -eu
cd "$(dirname "$0")"
: "${OPENCV_JAR:?Set OPENCV_JAR to the absolute path of the desktop test jar}"
work=$(mktemp -d)
trap 'rm -f "$work/OpticalContract.kt" "$work/tests.jar"; rmdir "$work"' EXIT
if [ -n "${CONTRACT_KT:-}" ]; then
    cp "$CONTRACT_KT" "$work/OpticalContract.kt"
else
    git show 5e3f1dadb977bf659f2d8e780415a78f0e4ef425:synoptik/contracts/v0.1/OpticalContract.kt > "$work/OpticalContract.kt"
fi
echo "7560c087bb954b0fd267f024a3e2cfc576c1cc7b54a37ca3a38754cf1ff8a753  $work/OpticalContract.kt" | sha256sum -c -
echo "17823d249cb8ba18bc3cdb878db84936694d1cfaeac0f95517e320c8a8c458d9  $OPENCV_JAR" | sha256sum -c -
kotlinc -cp "$OPENCV_JAR" "$work/OpticalContract.kt" src/*.kt test/*.kt -d "$work/tests.jar"
kotlin -cp "$work/tests.jar:$OPENCV_JAR" synoptik.engine.EngineTestKt
