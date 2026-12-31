# FAB-02/03 — grouped native transcoder, stream pipeline and AVD preflight

2026-12-15. Actual local Linux x86_64 execution, GCC Debian 14.2.0-19, Python 3.13 environment. No agent result substituted for local execution. Direct git DNS remains blocked; two upstream source files were recovered through the GitHub connector, losslessly packed for local transfer, decoded and verified as exact bytes before compilation. NetUMP commit fdea8aacd733b69049135ed3179fd518402daca5.

## Native results

- UMP_Transcoder.c git blob 1a19556022f077e7d113a8d31ef80e8a2059d4c1; SHA256 b91c9c7e60ff54083be3e68d3e23398b82cd6f82ae43333573c6d179db3e22a6.
- UMP_Transcoder.h git blob 0e7a1b99b906c217c57b584eea52ba608e875078; SHA256 89e123ce45b53813c64c6355b9e8ff352209240aefdb24650d46d378308d11c7.
- check_transcoder.c git blob 993c05d8f2154b701a919cf467c9ac019331b51c. Native GCC -O2 and GCC -O1 -fsanitize=undefined -fno-sanitize-recover=all both output PASS_VALID_INPUT_TRANSCODER cases=251, exit 0. Both logs SHA256 8a6946cd13f247ff1eca7f3a6f488499710a389659d829dae994700d454cb761.
- Pinned build_transcoder.py compiled shared library SHA256 772f8fe187cfc55978d0a1381610c1e5537fd3125750495e5a6fc4a741c5625b. This is the converter only, not a NetUMP network service.
- Native adapter uses actual upstream C functions via ctypes; strict group 0, MT1/2/3 only, complete validated MIDI messages, SysEx payload 1..766 bytes. All those lengths exercised. MIDI2 MT4 and empty SysEx rejected deliberately, not silently mapped.
- Pipeline preserves original synthetic input trace and separates route/clock state; conversion uses completion timestamp, not reconstruction of original byte timing. Bounded input/output, no network dispatch or authorization.

## Python regression

95/95 normal and optimized, exit 0, 77 original + 11 native integration + 7 mocked AVD preflight. Existing bridge/test source Git blobs verified against earlier pinned revisions. Final added files match local Git blob identities:
bridge/native_ump.py 669ad5a6a615a751276f17b7797e3422af007d1e
bridge/midi_pipeline.py 7de84995bc12aed1994aea415bbecf5b0f0fc89e
tests/test_native_ump.py 9f4c3d13db9d8fd5abab31f9b565d080f88f9194
checks/build_transcoder.py ed750537f5f302c87faf5e5b73941b3e86e6de45
checks/android_preflight.py a3186cb8670b025fab9cbf58729da13d25805de2
tests/test_android_preflight.py cce65569a1ab509a27bb550716e649990efd17f8

Reproduce from fm1-apk-bridge with trusted exact upstream source directory and fresh output:
```sh
python checks/build_transcoder.py /path/to/NetUMP /path/to/new-build
export FAB_NATIVE_LIB=/path/to/new-build/libfab-transcoder.so
export FAB_NATIVE_SHA256=$(sha256sum "$FAB_NATIVE_LIB" | cut -d' ' -f1)
PYTHONPATH=bridge python -m unittest discover -s tests -v
PYTHONPATH=bridge python -O -m unittest discover -s tests -v
```
Without native library environment: 84 passed, 11 skipped, no failures. Actual local log SHA256 normal ac1abd1157579e2199eb0d29206c6ee152d168dfa30da11460b48319c894ed5b; optimized 30bd2c6b8dc5f4c8e9541452102db414ae9cd207bec37ca78de97ac7d77110c5; no-native cea927e6cf41f6425bbf4525e22d06382f50a70f98deaf99ccd30089d05d0003. Raw logs remain local; hashes are not a substitute for independent rerun.

## Android gate

python checks/android_preflight.py --serial emulator-5554 returned {"reason":"adb_not_found","status":"BLOCKED"}, exit 2. Log SHA256 8c0a26d8e16a3495f894632399a7e8fc8515583a6f3a4c28a6a2e4afba295d57. Seven tests use controlled fake ADB command results, not an actual Android runtime. No APK installed, no TYPE_VIRTUAL enumeration, no Android/UDP end-to-end execution. No new central emulator run or admission claim. DOTJOS host loopback evidence stays separate. Next gate: Android AVD on authorized runner, MIDI virtual service + original target APK identity, endpoint real TX/RX. No upstream source or binaries committed; no main merge, permissions, workflow or production changes.
