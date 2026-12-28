# FM1-DOCK F03.07 — EMULATOR LAB acceptance
Date: 2026-12-28
Scope: virtual acceptance, upstream v1.2.0 at 859f94a8efa8e7261e910ccb53dc173446d187ea, stock fm1-emu 0.6.0 Linux x86-64.
Evidence index: evidence-index.json. Original upstream and main remain untouched.

## Acceptance matrix
- F03.01 Standard and Empty: baseline sound, panel, RAM and startup accepted.
- F03.02 BIG SCREEN: R2 private archive, 240x240 RGB565 USB-MIDI SysEx, full and partial refresh, logical reconnect. Prior R2 acceptance is virtual; GitHub run 52221405498 has no Actions artifact, evidence was returned via logs and preserved separately. Archive metadata independently checked during consolidation, not a new pixel replay.
- F03.03 PLAY: original tests and candidate regression, 12 cases/17 checks; candidate fixes clock STOP timeout and snapped-note reference counting. Four lanes, 48 shared steps; native-only checks not hardware evidence.
- F03.04 39 sound engines: 38 initial smoke passes, KR-1 dedicated transport test passes (before/after 0, playback peak 10618). Not exhaustive engine feature testing.
- F03.05 nine DSP effects: R1 native 8/9, virtual 9/9. CRUSH R2 fixes signed left shift; 983040 PCM16 values per channel, 3000 parameter combinations, sanitizers pass, 433408 stereo frames identical in tested virtual session. Original and candidate CRC identical; no assertion of entire binary identity.
- F03.06 audio audit: 21443136 stereo frames, zero clipping and overruns recorded. Stress 4/4 built-in engines, 67 virtual seconds each. MIDI R3: 787 events, zero active and sustained notes in both modeled receivers after transport; CC123 on channels 1,2,3,4,10 for AMB/DUB/HYP. Additional note offs remain documented, no assertion of universal receiver behavior.
- F03.07: consolidate index, verify artifact hashes and inventory; no new firmware execution.

## Technology handoff
SYNOPTIK / FM1 SCREEN: prioritize existing BS V2 receiver; retain camera fallback until physical USB host verification. Validate protocol framing, RGB565 decoding, partial refresh and reconnect.
STUDIO LAB: reuse captured panels, WAV and RAM as evidence; guides require per-screen provenance and real captures, not fabricated UI.
SEQTIK STUDIO: assess PLAY, chord and effect algorithms, channel routing and panic (CC123 plus explicit note-off tracking; CC120 as emergency only). Portability and licenses must be reviewed before code reuse; no Android integration accepted yet.
FLASH STUDIO: use verified FWSC provenance, package integrity and flash-layout safety; no physical write authorized here.
XCHORD: separate later investigation, not accepted as algorithm by sound smoke tests.

## License and boundaries
Upstream host GPL-3.0-only; module-specific licenses differ (e.g. AMB-1 MPL-2.0, third-party components MIT or GPL variants). Preserve original copyright, notices, source provenance and applicable redistribution obligations. Catalog metadata is a starting point, not a legal clearance for all transitive code.
Physical FM1, USB hardware timing, long-duration testing of 35 non-stress-tested engines, exhaustive per-preset feature tests, actual Android/TrimUI integrations and XCHORD are excluded.
No new paid service contracted. GitHub quota/billing not independently checked. No new firmware execution in consolidation.
