# ZOOM L6 — integration boundary (proposal, 2026-12-15)
Reviewed actual FM1 headless lab_contract.py at ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee (#233). Its fm1.emulator.test/v1 strict request has nine fixed profiles, explicit identities, a 100–10000 ms duration and note/panel event validation. It does not accept L6 BIN, audio-file inputs, mixer routes or CC-level commands. Do not impersonate a supported profile, alter the dispatcher or create a new admission route without review.
## Offline interchange first
The existing FM1 and TD3 motors produce digital audio captures in their own formats. Proposed adapter accepts independently verified private PCM/WAV inputs with declared rate, sample format, lane count, frame count and SHA256. Convert to 48 kHz stereo float32 channel files; mono channels 1–2 receive explicit mono, channels 3–6 stereo. Preserve relative timing and gain with an explicit conversion manifest; no implied live routing or automatic downmix. Start a fresh isolated L6 session using the pinned QEMU and owner-supplied stock L6 1.20, use explicit panel/USB control commands, capture original digital output and record receipt with hashes, frame counts, actual observed capabilities and errors. Stop both guest processes and verify input originals unchanged. Fail closed if a dependency is missing or if an unsupported capability is requested. No new public service or physical device access.
## First integrated case
Two independent FM1 captures plus TD3 capture, routed to separate L6 channels, test level, selective mute, PAN and SD recording. A test with generated tones may qualify the adapter, not execution of FM1 or TD3 engines. The cross-engine acceptance requires new verified captures from the actual motors, a real L6 run with those inputs, and independent receipt re-reading. Not yet executed. MUSUK source recordings remain private and optional for separate musical validation; not a substitute for the three-engine test.
## Current limits
File-backed offline input and diagnostic USB are distinct from a host OS audio device, Android APK bridge, or live synchronized streams. USB 4-out/12-in short transport observed in INIT-013; no sustained or physical qualification. AUX routing lacks a verified capture point. No central profile registration, new service, consumer change or execution authorization created.

## INIT-014 — implemented offline preparation and one historical TD3 capture test
Use `python pcm_adapter.py manifest.json NEW_PRIVATE_AUDIO_DIR` with Python, NumPy 2.3.5 and SciPy 1.17.0 (tested versions). Manifest is an array of 1–6 sources, each with fields channel (1–6), path, sha256 (of the complete source file), container (raw or PCM WAV), format (s16le, packed s24le, s32le, raw f32le), rate, lanes (1 or 2), frames, map (explicit source lane index for mono destination or two indexes for stereo), gain (0..1 explicit), offset_frames (at 48 kHz). Max 60 seconds per converted source including offset. Output is independent stereo f32le 48 kHz channel files plus SHA-256 receipt; status PREPARED_NOT_EXECUTED. No float WAV parsing yet, no implicit downmix, clipping, normalization, or live transport. Only trusted local sources and private directories; this is not a hardened public service.
Adapter + unit tests published at 50336f31d2647e96030425ce3400e710d6fe0377; ten cases both normal and -O, and an independent real L6 run with three synthetic sources in the same formats as FM1/TD3 captures. See INIT-014 in KNOWN_ISSUES.md.
Historical TD3 native WAV source (not a new engine run): https://github.com/josxtm/FM1-USB-MULTIBOOT-/blob/9eb775fadd47e96b5696072c61821afde101308c/td3-mo-emulator/evidence/TD3-CJ-001/audio.wav . Full SHA256 d8a0d73da4a84cc5ca36becfd1f730f43b816162522179f13f7c19ca599b3394, 192044 bytes, PCM16 mono 48000 Hz, 96000 frames. Read and checked via authorized GitHub connector. Direct download into worker failed; exact 2400-frame excerpt transferred as encoded bytes and independently verified. Do not copy the full WAV or excerpt into public code. With the verified WAV locally available, extract the 50-ms contiguous segment starting at frame 50400 (zero-based), e.g.:
```python
import hashlib, wave
from pathlib import Path
src = Path("audio.wav")
if hashlib.sha256(src.read_bytes()).hexdigest() != "d8a0d73da4a84cc5ca36becfd1f730f43b816162522179f13f7c19ca599b3394":
    raise ValueError("source mismatch")
with wave.open(str(src), "rb") as w:
    if (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()) != (48000, 1, 2, 96000):
        raise ValueError("format mismatch")
    w.setpos(50400)
    excerpt = w.readframes(2400)
if hashlib.sha256(excerpt).hexdigest() != "5e2816a9b95ef9612ec817a2b1ea0e9a9f92480052131b1c962d8be650ea59e2":
    raise ValueError("excerpt mismatch")
with Path("td3_excerpt.s16le").open("xb") as out:
    out.write(excerpt)
```
Place the excerpt in the private working directory containing td3_excerpt_probe.py and pcm_adapter.py; do not commit it. The diagnostic script (9b723153b50294fc318c10756053dcf5e515e69e) executes the actual stock L6 with this looped excerpt:
```sh
timeout 55 python td3_excerpt_probe.py APPIMAGE_EXTRACTED_ROOT PRIVATE_FIRMWARE_ZIP
```
Run in a trusted, isolated local environment with pinned inputs; check exit and both QEMU process exits, not just printed PASS. Local supervisor uses wall-time settling and is experimental; consolidated host remains pending. Result: PASS for a short historical native capture fed into actual L6; not full-pattern playback, fresh TD3 execution, simultaneous FM1 engines or live stream. The explicit test gain is 0.01 to avoid clipping; this is not physical level calibration.

## INIT-016 — reusable private L6 session and independent readback
The existing `l6_session.py` was re-read from the feature branch and matches local executed blob 08405a4593438863559a63781e8707aca1ba3a1a. This is a private local candidate, not an installed service. Use the same input manifest described in INIT-014, actual pinned QEMU AppImage extraction and owner firmware ZIP:
```sh
timeout 80 python l6_session.py APPIMAGE_EXTRACTED_ROOT PRIVATE_FIRMWARE_ZIP manifest.json NEW_PRIVATE_RUN_DIR --duration 2000
```
The runner supports 500–5000 guest ms, fixed MASTER ADC and channel level gestures, automatic isolated temporary state, file-backed looping inputs and a bounded capture of MASTER. The input sources must remain available for independent readback. The run output has guest logs, master.s32 (48 kHz stereo s32le) and receipt.json; original inputs are not republished. No user-defined control sequences, SD session API, arbitrary ports, USB or MIDI streaming through this candidate API yet. Guest clocks and wall time differ; the capture window is buffered, not sample-exact. The executable SHA is pinned; the extracted dependency tree is not independently pinned by this runner. Use only a trusted local single-user environment.
Consumers can verify a capture without starting QEMU, using an independently supplied receipt SHA and source manifest, the same pinned pcm_adapter.py and tested NumPy/SciPy versions:
```sh
python verify_session.py PRIVATE_RUN_DIR --receipt-sha256 EXPECTED_RECEIPT_SHA256 --manifest manifest.json
python -m unittest -v test_pcm_adapter test_verify_session
python -O -m unittest -q test_pcm_adapter test_verify_session
```
READBACK_VERIFIED means the receipt matches an external digest, original source bytes are re-read and preparation recomputed, metadata/command count/exit and capture length/hash checks pass, and numerical peak/RMS are measured. Guest capture tolerance is up to 200 ms clock overshoot and +/-4800 frames vs elapsed, not evidence of exact sample timing. The verifier is offline, does not authenticate origin, independently verify executed guest commands, validate timing in real time, or qualify physical fidelity. Source path authorization and external pin custody belong to the existing private protocol. No new central dispatcher registration, service deployment or CHO destination. See INIT-016 in KNOWN_ISSUES.md.

## INIT-017 — cold recovery after worker reset
On Linux x86_64 with Python 3, NumPy/SciPy versions as INIT-016, recover the original L6 CI ZIP (artifact 16813412301, upstream run 49400621396, pinned source 96682095feb0a7b1cbc8dcc1c615a9641a84dda2). Retain the owner-supplied L6 firmware ZIP separately. Run:
```sh
python recover_engine.py ORIGINAL_L6_CI_ZIP NEW_PRIVATE_ENGINE_DIR
timeout 90 python -O coldstart_smoke.py ORIGINAL_L6_CI_ZIP PRIVATE_L6_FIRMWARE_ZIP NEW_PRIVATE_TEST_DIR
```
The first command verifies the archive, extracts only the pinned AppImage, invokes extraction (not AppRun/GUI), verifies QEMU and checks both machine types. The second reconstructs a fresh copy, generates synthetic fixtures, runs the existing L6 session and checks captured audio hash, length, stereo tone routing, peak and clean guest exit. Status COLDSTART_AUDIO_PASS is a basic offline regression, not live timing, FM1 input, or full upstream suite acceptance. Outputs contain engine files, input fixtures, guest logs and raw capture: keep private. No automatic acquisition or archival is performed by these scripts. Repeated recovery depends on authorized access to the original ZIPs.
New FM1 acquisition route: upstream joakimeriksson/fm1-emu release workflow run 48398591485 at 6aa022580b3f264b58ff60a73896436c0775c5e8, Linux x86_64 artifact 16331957455. Downloaded through GitHub Actions artifact connector and independently checked actual local ZIP SHA256 153634ed7de350674845d914c80f667c639d1ac5508b4c886a214b2860d06b34. Inner tar SHA256 68ab90db2ed4aac39de8f97c48c934350a5c489c5ab50669d56b2aef26a2d5d0, extracted fm1-live SHA256 dcd6016abb2c8166e919ff9b4742543f04b1df916c568b5fe80afdf1774302b6, version 0.6.0 (6aa022580, 2026-12-09). The original executable is available in this worker, but no matching FWSC recovered and no firmware execution yet. This is the official engine, not the PCM24 candidate. Artifact expiry may affect later retrieval. Do not copy binaries into Git or assume permanent access.

## INIT-019 — continuous SAI3 candidate (source only, NOT_BUILT)
The upstream pinned board source `emulator/qemu/hw/arm/l6max.c` at 96682095feb0a7b1cbc8dcc1c615a9641a84dda2, blob 8c18d49309ed623a301ab537c5c418a4669cdda9, captures only SAI index0 via the stock TDM capture. INIT-018 sampled actual SAI3 DMA ring independently. The proposed `sai3-capture.patch` (final commit 2961e74404d8134e656887feb30bad9f78561c03, blob 9c7321aa35f0328b08a5544b59ae4ccceb3677f7) selects SAI index1 only for the L6 two-bus model. Default/unset or explicit bus1 retains the existing TDM route/header; MASTER raw capture still uses index0. New bus3 output is marked L6A3 rather than L6TD, requires a separate capture path and explicit 1..60 seconds, and closes on unexpected non-two-word frame width. It inherits the existing service-clock capture and zero padding when the selected bus is not transmitting. File length alone is not proof of continuity. Do not equate the two digital slots with proven physical AUX jack mapping.
Build gate on a trusted Linux worker with approved complete pinned upstream source and Cargo/dependencies; use a separate checkout and leave the installed original engine untouched. Suggested commands (not executed here):
```sh
test "$(git rev-parse HEAD)" = 96682095feb0a7b1cbc8dcc1c615a9641a84dda2
test -z "$(git status --porcelain)"
test "$(git hash-object emulator/qemu/hw/arm/l6max.c)" = 8c18d49309ed623a301ab537c5c418a4669cdda9
test "$(git hash-object "$PATCH")" = 9c7321aa35f0328b08a5544b59ae4ccceb3677f7
git apply --check "$PATCH"
git apply "$PATCH"
git diff --check
cargo run --offline --locked -p qemu-build -- --minimal
```
Review upstream build dependencies and resulting binary/overlay identity, capture build logs and SHA. No automatic fallback to original binary if candidate fails. Candidate must have its own explicit reviewed engine identity; current l6_session.py only accepts original pinned binary and clears arbitrary environment, so it cannot launch this new candidate without a reviewed separate adapter. For candidate diagnostic only, pass explicitly to MAIN `L6_AUDIO_TDM_BUS=3`, `L6_AUDIO_TDM_CAPTURE=PRIVATE_NEW_AUX_FILE`, `L6_AUDIO_TDM_CAPTURE_SECONDS=30`, plus distinct `L6_AUDIO_RAW_CAPTURE` for MASTER. Capture begins with selected TX activity (including boot), not automatically at a requested mixer event. Use actual guest clock and recorded event windows; if 30 s is not sufficient adjust explicitly within 60, do not silently splice samples. After clean exit, read with `python read_aux_capture.py FILE --sha256 INDEPENDENT_EXPECTED_SHA --seconds 30`. This requires 16-byte L6A3 header, 48000 Hz, two slots, signed little-endian 32-bit and exactly 30*48000 frames. FORMAT_AND_HASH_VERIFIED means format and byte integrity only. Reader/unit tests run on synthetic data, not candidate output.
Acceptance required before promotion: reject invalid bus/profile/limit; prove unchanged SAI1 default behavior on same input and original firmware; compare MASTER under bus3; exercise AUX1/2 separately, simultaneously and closed, with distinct calibrated inputs and guest-clock window checks; compare against INIT-018 DMA snapshots; verify no gaps, unexpected zero regions, underruns or malformed output, preserve originals and clean guest exits. Repeat independently. Until this is done continuous capture remains NOT_EXECUTED and original QEMU remains the active engine. No new workflow, service or permission changes.

## INIT-023 — fail-closed shared loop alignment
The pinned L6 QEMU source at 96682095feb0a7b1cbc8dcc1c615a9641a84dda2, l6max.c lines 2936–2985, shares a playback cursor among all prepared channels and wraps after the longest channel. Shorter files contribute zero after their own end. The earlier INIT-022 aligned diagnostic fixed the test sources explicitly. The common `pcm_adapter.prepare` now requires all converted active inputs to have identical output frame counts at 48000 Hz, including explicit offsets, before creating the preparation directory. A single input is allowed; equal input rates are not required. No implicit padding beyond the existing declared offset, truncation, tiling, gain change or modification of source originals. For an intentional periodic loop, make a separately versioned and hashed prepared source of exactly the chosen duration; do not alter its master. The existing l6_session imports this adapter, so mismatch fails before launching any guest.
Run `python -m unittest -v test_loop_guard` and `python -O -m unittest -v test_loop_guard`. The published loop_guard_regression.py is an exact local diagnostic: it expects a fresh working directory with the pinned extracted engine in squashfs-root, the owner ZIP at its existing sandbox path, and the adapter and runner modules. It uses synthetic mono/stereo inputs, rejects a 48000 vs 48066-frame conversion, then runs the actual original L6 with equal 48000-frame loops. Do not equate this new regression with another three-instrument recording or real-time acceptance. Historic receipts remain evidence of their particular executions; readback alone does not assert alignment or execution authenticity.
The new evidence bundle (only own code, synthetic signals, receipts/logs) was uploaded to the owner's approved private Drive, then downloaded and SHA-256 verified. Private references are deliberately excluded from GitHub. Canonical library and Dropbox replica not verified; no declaration of dual-backup closure. See INIT-023 in KNOWN_ISSUES.md.
