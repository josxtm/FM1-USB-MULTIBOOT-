# USB-STORAGE-001 / F01–F03 checkpoint — 2026-12-16
Issue #263. Tested baseline 10a8b139ec0432a1a3b4e5353e2b99fd4586434a; virtual fixture published 68199f22aa1201e4635691cd5b540a72d8eed850.
## Reproducible execution
Linux local x86_64, GCC Debian 14.2.0-19. DNS to github.com fails; source retrieved via connector and reconstituted locally, exact Git blob IDs verified:
- candidate/msc.c 556b2621a5497c588ba038641e4c90efd8e83111
- candidate/test_msc_strict.c d0831d7eeac3e02f81c3857f63f11c16038656c1
- vendor/fm1-usb-stick/src/msc.h c7dff0a40da668be10b98b9971e1be1a2b512988
- vendor/fm1-usb-stick/src/stick_libc.h 56990dab8c284f4d8e2c3d6cace51f0e6a9c4f10
- candidate/virtual_bot_test.c 195691b3ab26026ff2788de18cb4c81b5aa243c4 (published blob matches local).
From usb-storage-research:
```sh
set -e
for test in test_msc_strict virtual_bot_test; do
  cc -std=c11 -O2 -Wall -Wextra -Werror -Ivendor/fm1-usb-stick/src candidate/msc.c candidate/$test.c -o /tmp/fm1-$test
  /tmp/fm1-$test
  cc -std=c11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -Wall -Wextra -Werror -Ivendor/fm1-usb-stick/src candidate/msc.c candidate/$test.c -o /tmp/fm1-$test-san
  /tmp/fm1-$test-san
done
```
Observed exit 0 each:
- MSC strict regression: 9 cases PASS (normal and sanitizer).
- Virtual BOT: 17 scenarios PASS (normal and sanitizer; includes negative control for missing payload integrity).
Scenarios overlap; not 26 unique capabilities or 52 tests. No sanitizer diagnostics.
Local executable SHA256 (not published binaries): strict cdece30237b2a74ad4369644d38663d1267d0a35182541d5d958c76666075605; strict-san 3ab99151028205f571ed7cbda736ff9a4960dbf3a497a9b5da148aa7e1d1b359; virtual 068ff67d15a88122e3f988c8a3c603852413678754d05c50d4c483c16ca427f4; virtual-san cbeecfe62d3b48cef4039bf58074f1e1f508fe9e92a9cd10d37e81eea6a94a7e.
## Limits and next gates
Fixture is 32 x 512 bytes, maximum read 4 blocks, in memory, no filesystem or controller/MMIO emulation. Probe, inquiry, multi-block reads, boundaries, short data, residue, bad tag/signature, stall, phase status, disconnection/reconnection, corrupt payload, reject write command in fake device, unchanged image. MSC raw command API is NOT a read-only security boundary; real driver must allowlist commands, validate CDB and buffer size, and handle phase-error recovery. BOT accepts data corruption with valid status: require independent SHA256 of file/package before trusting it. Full FAT image suite not run (mkfs.fat/mcopy absent); strict FAT bounds, malformed GPT/BPB/chain and independent digest remain pending. No physical TX.
## F03 central emulator compatibility
Read PR #233 ec7ea14f3c18e4c8ec4b75cd1da2f06454b3bbee, lab_contract.py blob 54d9d57b041165db19ce379c94ce163bcba85187, lab_dispatch.py blob 46558938e1c08335b782338f34ef24c8df70d907. Contract fm1.emulator.test/v1 rejects unknown capability and only supports explicit profiles. No USB MSC host capability; existing native USB is MIDI/audio/SysEx device side, HOST_WASM not a full USB controller. #238 head 7c4341d24bcd352a47817a4388d4bf32b0e926cb open draft, execution service not deployed. No original engine/firmware execution for this mission. Do not overload existing capabilities or silently fall back.
Proposal only: separate synthetic block/BOT harness first; later extend native SIE host model with explicit mode, synthetic medium SHA256 and geometry, faults and bounded operations, independently verified results; after tests propose new version/capability via EMULATOR LAB owner. No change to v1, no new route or permissions. Request for actual firmware MSC remains NOT_EXECUTED. F01 partial PASS scoped MSC, F02 partial PASS synthetic BOT, F03 documented gap; F04–08 not executed. No merge, no bootloader/firmware changes, no protected files, no new automation. Archive gate applies when delivering private artifacts; no private artifacts generated/published here.