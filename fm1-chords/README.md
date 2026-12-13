# FM1 CHORDS !!
Android standalone, offline, version 0.1.0-alpha (source candidate, not an APK release).
Owner request 2026-12-13: reproduce behavior of a 36.1s vertical reference video with target >=99% fidelity. User video shows the Bloom / line cliché visualizer by bpmcalc; no third-party video, audio, assets or source copied. Reimplementation uses independently authored Android Canvas rendering and synthetic chord audio. The demonstrated sequence is Unison → Am → Am(maj7) → Am7 → Am6 → Fmaj7 → E7sus4 → E7 → Am9. Eight colored paths, fixed playhead, scrolling past and faint future, glowing points, keyboard and progress; tap to pause/play, tap progress to seek. Pitches, durations, colors and audio synthesis are candidate approximations, not measured source MIDI/audio.
 
## Build and installation
Android Studio or JDK 17 + Gradle 8.7 + Android SDK platform 34/build tools; from this directory run `gradle :app:assembleDebug`. Output `app/build/outputs/apk/debug/app-debug.apk`. Install via `adb install -r app/build/outputs/apk/debug/app-debug.apk` on authorized Android 6+. No Internet or MIDI permission. No SDK/Gradle in authoring runtime: build, installation and physical tests NOT RUN. No signing/release artifact. To run pure model assertions: `mkdir -p out && javac -d out app/src/main/java/com/josxtm/fm1chords/Score.java tests/ScoreTest.java && java -cp out ScoreTest`. Tests included, execution not yet evidenced.

## Architecture / safety
Score → common timeline → native Canvas + locally synthesized PCM AudioTrack; tap transport; no hardware TX, flashing, telemetry or network. Independent project, conceptual relationships with MUSIC THEORY, PRACTICE, MUSIC ANALIZER and LINK; no actual integration or new routing authority. Build on dedicated branch; main inventory via separate documentary PR. Reference FM1 DOCUMENTATION STANDARD and CENTRAL ARCHIVE; no APK generated, archive gate pending actual artifact. Original assets remain private; do not redistribute source clip.

## Changelog / evidence / known issues
0.1.0-alpha (2026-12-13): initial candidate source and deterministic fixture. Base main 775e552231ed0f671506ba7d144c0c70d26069f7. No compilation/CI/device/visual fidelity measured. Audio timbre and exact voice voicings are approximations; playback clock and keyboard require real device validation; eight colors and visual layout are provisional. No external MIDI, MIDI file import, chord editor or library yet.

## Roadmap / acceptance
H01: render reference sequence with independently measured frame/event timeline, check nine states and voice-to-key alignment, compare normalized content bounds, paths, colors, marker timing and audio alignment (exclude Shorts chrome). Define a weighted metric before reporting 99%, test 30/60fps and seek/pause/resume on phone/tablet; measure actual frame timing and latency, no claim of equivalence before evidence. H02: editable progressions and MIDI input/import only after parity; receive-only by default. H03: release signing, installation evidence, hashes and private archive verification. No automation or other project modifications.

## 0.1.1-alpha — H01
Frame-measured label timing and pitch geometry, loop, 27 white keys, normalized layout, foreground lifecycle guard and seek status check. See [H01 reference and acceptance rubric](H01-REFERENCE-PARITY.md). APK/device/parity pending; initial build instructions unchanged.

## 0.1.2-alpha — H02 transport
Corrects static AudioTrack cumulative-counter semantics, pause/seek/restart, unsigned wrap and frame-aligned end; uses display vsync and explicitly labels silent fallback. Pure-JVM clock test passes 16 assertions; Android device behavior remains untested. To build manually, use `bash build-android.sh` from fm1-chords on an authorized JDK 17 / Gradle 8.7 / Android SDK 34 host. No scheduled workflow created.
