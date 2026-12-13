# FM1 CHORDS — test log

2026-12-13 · 0.1.0-alpha · source commit `8f5b7f87f5ef3f17e63c6b3ba06982c16473d980`.

Local Linux OpenJDK 21.0.12.1: javac -encoding UTF-8 -d out Score.java ScoreTest.java; java -cp out ScoreTest. Result: `Score assertions PASS`. Both tested files' Git blob hashes match the repository tree: Score.java `89d9fad7af52053854c68fd4cc6f6b9f6a92f4e8`, ScoreTest.java `6ee008bd0d0b1383be50fd9e645a1588030561ed`. Checks nine stage boundaries, eight voices per stage, exact pitch at boundaries, descending chromatic fixture and clamp. This is a pure JVM fixture, not Android execution or visual/audio parity.

Android SDK/Gradle unavailable in local environment; assembleDebug, emulator, install, rendering, audio playback, signing and archive: NOT RUN. No APK generated. No new workflow or scheduled automation. Universe documentary PR #219 open; no merge performed. Next: compile in authorized Android build environment, collect APK and checksums, test real phone/tablet, measure reference alignment using a predeclared weighted parity rubric. Follow FM1 central archive policy after artifact exists.

## 0.1.1-alpha — H01 calibration
Reference measurements and acceptance criteria in H01-REFERENCE-PARITY.md. Android SDK/Gradle still unavailable; attempted DNS access to Google SDK and Gradle distributions failed. Revised source tests included; execution evidence to follow separately. No APK, no physical or render validation.

### H01 test result
Source commit `e00a44d47d7ddf2e8fb62749edcdf5586212b0de`. Linux OpenJDK 21.0.12.1, exact Git blob hashes verified: Score.java `3379cd5ea8416167be0e958b4c79a780bc1c619b`, ScoreTest.java `7159d3cf0e4cfcad730e5b208873fc3ec3b4ae05`. `javac -encoding UTF-8 -d out Score.java ScoreTest.java && java -cp out ScoreTest` → `Score H01 assertions PASS`. Nine state boundaries and preceding frames, 72 stage pitches, keyboard range, chromatic line, octave corrections, clamp/wrap, sampled pitches at 60 Hz. This tests deterministic model only. Registry PR #219 audit success: https://github.com/josxtm/FM1-USB-MULTIBOOT-/actions/runs/49108081087/job/151061242416 . No merge by this agent; Android compilation, APK, visual/audio parity, installation and private archive remain pending.
