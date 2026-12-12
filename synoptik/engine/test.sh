#!/bin/sh
# One compilation for all suites. No network, Gradle, camera or Android SDK.
set -eu
cd "$(dirname "$0")"
: "${OPENCV_JAR:?Set OPENCV_JAR to the absolute path of the desktop test jar}"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
contract=5e3f1dadb977bf659f2d8e780415a78f0e4ef425:synoptik/contracts/v0.1
if [ -n "${CONTRACT_KT:-}" ]; then
    cp "$CONTRACT_KT" "$work/OpticalContract.kt"
else
    git show "$contract/OpticalContract.kt" > "$work/OpticalContract.kt"
fi
echo "7560c087bb954b0fd267f024a3e2cfc576c1cc7b54a37ca3a38754cf1ff8a753  $work/OpticalContract.kt" | sha256sum -c -
echo "17823d249cb8ba18bc3cdb878db84936694d1cfaeac0f95517e320c8a8c458d9  $OPENCV_JAR" | sha256sum -c -

# Also support an offline checkout with only a local copy of OpticalContract.kt.
if git cat-file -e "$contract/ContractTest.kt" 2>/dev/null; then
    git show "$contract/ContractTest.kt" > "$work/ContractTest.kt"
elif [ -n "${CONTRACT_KT:-}" ] && [ -f "$(dirname "$CONTRACT_KT")/ContractTest.kt" ]; then
    cp "$(dirname "$CONTRACT_KT")/ContractTest.kt" "$work/ContractTest.kt"
else
    echo "SKIP #210 tests: ContractTest.kt unavailable" >&2
fi
if [ -f "$work/ContractTest.kt" ]; then
    echo "9a5eb63d8f2cf53f4b9328f8fa1705f6837a1046ff9acd01384c2963ad0dfe33  $work/ContractTest.kt" | sha256sum -c -
fi

compile_cp=$OPENCV_JAR
if [ -n "${OPENCV_AAR:-}" ]; then
    echo "932519cec0b771759fd2910f9ba33beea06408d752f7e6b51b01b5ddac9d8dab  $OPENCV_AAR" | sha256sum -c -
    unzip -p "$OPENCV_AAR" classes.jar > "$work/official.jar"
    # Expose only the test loader. Desktop org.opencv classes must not mask
    # a missing API in the Android AAR.
    unzip -q "$OPENCV_JAR" 'nu/pattern/OpenCV*.class' -d "$work/loader"
    compile_cp="$work/official.jar:$work/loader"
    echo "Compiling against OpenCV Android API"
else
    echo "Compiling against desktop OpenCV only (OPENCV_AAR unset)"
fi
kotlinc -cp "$compile_cp" "$work"/*.kt src/*.kt test/*.kt -d "$work/tests.jar"

# Run the same bytecode with desktop natives, never Android binaries.
runtime_cp="$work/tests.jar:$OPENCV_JAR"
if [ -f "$work/ContractTest.kt" ]; then
    kotlin -cp "$runtime_cp" synoptik.contract.ContractTestKt
fi
kotlin -cp "$runtime_cp" synoptik.engine.EngineTestKt
