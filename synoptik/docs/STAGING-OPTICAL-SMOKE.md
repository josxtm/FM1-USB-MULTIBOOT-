# SYNOPTIK STAGING — Android optical smoke integration

2026-12-12 · Direction · debug-only compatibility experiment. Snapshot 6679b5c989ea9fdcf85775fa31e9a73ec2ac0328, Android #215, contract #210, engine #214. CODEXJOS remains paused. Do not merge this snapshot as a production change or distribute its APK.

## Build changes
Debug source set consumes the exact engine and contract sources already consolidated. The standalone contract test is excluded; instrumented tests reuse Fixtures.kt, not the desktop runner. Official Maven AAR org.opencv:opencv:4.9.0, matching the engine's tested API. Reference: https://opencv.org/blog/enhanced-opencv-for-android-support-arm-performance-gains/ and https://developer.android.com/build/migrate-to-built-in-kotlin . No JAR for desktop, no UVC library, no change to main Activity or manual replay UI.

## Verification to run
From synoptik/ with SDK 35 and JDK 21:
```sh
./gradlew :app:testDebugUnitTest :app:lintDebug :app:assembleDebug :app:assembleDebugAndroidTest
./gradlew :app:connectedDebugAndroidTest
```
New AndroidOpticalSmokeTest covers native library initialization/version, Bitmap-to-Mat and blank-negative scan, two generated LCDs with IoU >= .8 at initial detection, explicit assignments, rectification and color separation, rejection at 500 ms, panel A occlusion with B still visible, and the bundled replay crossing into GenericScan (no annotated accuracy claim for demo). Existing replay tests remain unchanged.

Status at publication: NOT_RUN locally; no Android SDK/Gradle or Maven access in this environment. A draft PR will use the existing SYNOPTIK Android CI; inspect the actual run before reporting PASS. No artifact upload or private media. Existing #215 CI PASS is not evidence for this change.

## Limits
Debug only. Not a UI integration, not real-time camera streaming, no physical USB/ABI/latency/16 KiB page-size acceptance. OpenCV's merged manifest, native dependencies, ABI compatibility, licensing and APK alignment need independent review before inclusion in a distributable build. If the experiment fails, preserve the manual path and fix in staging; no change to agent branches, production sources or the optical engine. Existing CI uses an x86_64 emulator; physical arm64 acceptance remains required.
