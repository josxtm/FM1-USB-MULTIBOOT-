# FM1 CHORDS !!
Android standalone and offline. Last compiled APK: 0.1.2-alpha (H03 debug APK). H04 source candidate: 0.1.3-alpha, not compiled.
Owner request 2026-12-13: reproduce behavior of a 36.1s vertical reference video with target >=99% fidelity. User video shows the Bloom / line cliché visualizer by bpmcalc; no third-party video, audio, assets or source copied. Reimplementation uses independently authored Android Canvas rendering and synthetic chord audio. The demonstrated sequence is A3 → Am → Am(maj7) → Am7 → Am6 → Fmaj7 → E7sus4 → E7 → Am9. Eight colored paths, fixed playhead, scrolling past and faint future, glowing points, keyboard and progress; tap to pause/play, tap progress to seek. Pitches, durations, colors and audio synthesis are candidate approximations, not measured source MIDI/audio.
 
## Build and installation
Use JDK 17, Gradle 8.7, Android SDK Platform 34 and Build Tools 34.0.0. Run `bash build-android.sh` from this directory to execute both JVM suites, assemble the debug APK, check ZIP integrity and print the SHA-256. Install the output on Android 6+ with `adb install -r app/build/outputs/apk/debug/app-debug.apk`. The app requests neither Internet nor MIDI permissions. See the [build and test log](BUILD-AND-TEST-LOG.md) for H03 results and the scope of validation.

## Architecture / safety
Score → common timeline → native Canvas + locally synthesized PCM AudioTrack. Tap to pause or play and use the bottom bar to seek. The app runs offline. The FM1 inventory describes conceptual relationships with MUSIC THEORY, PRACTICE, MUSIC ANALIZER and LINK. H03 follows the FM1 Documentation Standard and Central Archive directive. The original reference clip remains private.

## Changelog / evidence / known issues
0.1.0-alpha (2026-12-13): initial candidate source and deterministic fixture. Base main 775e552231ed0f671506ba7d144c0c70d26069f7. No compilation/CI/device/visual fidelity measured. Audio timbre and exact voice voicings are approximations; playback clock and keyboard require real device validation; eight colors and visual layout are provisional. No external MIDI, MIDI file import, chord editor or library yet.

## Roadmap / acceptance
H01: render reference sequence with independently measured frame/event timeline, check nine states and voice-to-key alignment, compare normalized content bounds, paths, colors, marker timing and audio alignment (exclude Shorts chrome). Define a weighted metric before reporting 99%, test 30/60fps and seek/pause/resume on phone/tablet; measure actual frame timing and latency, no claim of equivalence before evidence. H02: editable progressions and MIDI input/import only after parity; receive-only by default. H03: release signing, installation evidence, hashes and private archive verification. No automation or other project modifications.

## 0.1.1-alpha — H01
Frame-measured label timing and pitch geometry, loop, 27 white keys, normalized layout, foreground lifecycle guard and seek status check. See [H01 reference and acceptance rubric](H01-REFERENCE-PARITY.md). APK/device/parity pending; initial build instructions unchanged.

## 0.1.2-alpha — H02 transport
Corrects static AudioTrack cumulative-counter semantics, pause/seek/restart, unsigned wrap and frame-aligned end; uses display vsync and explicitly labels silent fallback. Pure-JVM clock test passes 16 assertions; Android device behavior remains untested. To build manually, use `bash build-android.sh` from fm1-chords on an authorized JDK 17 / Gradle 8.7 / Android SDK 34 host. No scheduled workflow created.

## 0.1.3-alpha — H04 chord selector
Tap ACORDES to choose one of 12 roots and 17 chord qualities (204 combinations). Escuchar starts a four-second looping exercise; the keyboard, colored paths, chord spelling and synthesized PCM use the same pitches. Demostración restores the original sequence with A3 in place of its previous unison label. No changes to permissions or external modules. H04 Android build, on-device audio/rendering and release/archive are pending.
