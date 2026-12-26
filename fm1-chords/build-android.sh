#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
command -v java >/dev/null
command -v javac >/dev/null
command -v gradle >/dev/null || { echo "Gradle 8.7 required" >&2; exit 2; }
sdk="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
test -n "$sdk" && test -f "$sdk/platforms/android-34/android.jar" || { echo "Android SDK platform 34 required" >&2; exit 2; }
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
javac -encoding UTF-8 -d "$tmp" app/src/main/java/com/josxtm/fm1chords/{Score,PlaybackClock,Chord,HarmonicTransitionEngine,VoiceLeadingEngine,Timeline}.java tests/*.java
java -cp "$tmp" ScoreTest
java -cp "$tmp" PlaybackClockTest
java -cp "$tmp" com.josxtm.fm1chords.ChordTest
java -Xmx32m -cp "$tmp" com.josxtm.fm1chords.TransitionTest
gradle --no-daemon :app:assembleDebug
apk=app/build/outputs/apk/debug/app-debug.apk
test -s "$apk"
unzip -tq "$apk"
sha256sum "$apk"
echo "Debug APK: $apk"
