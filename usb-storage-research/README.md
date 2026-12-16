# USB-STORAGE-001 / F01 — isolated source intake
2026-12-16 UTC · issue #263 · FM1 UNIVERSE 1.6.0.
Independent research branch. No merge, workflow, hardware access, firmware or deployment. Partial MIT host-test snapshot, not an installed FM1 driver. Upstream patches (MPL/other) excluded. Original MIT LICENSE applies to vendor and derived candidate; preserve copyright. See provenance.json.
## Static audit and decisions
- fm1-usb-stick 4b7a95b71637f42cf123645ae10ef39da9f95d19: src/msc.c 62–88 short data/residue accepted; 140 lba+count wrap; 39–54 invalid pointer/length assumptions. Strict candidate patch, original preserved. FAT16/32 512 B, MBR/GPT; src/fat_ro.c 15–17, 159–188, 274–320: review arithmetic, partition bounds, GPT count/CRC, FAT capacity, chain traversal. Global fat_multi_ok: review concurrent mounts. No exFAT or writes in candidate.
- FLUTTER 27bcdef17658a3ef5937696aa4f95e86138a74bf: app/web/emu/stick/disk.js (GPL-3.0-only) sparse blocks; tests/sim_drive.h latency/stalls; tests/host/stick_check.c verifies clusters/unchanged masters. disk.js 20–35 assumes valid aligned nonnegative indices. Reference only.
- Melodee 73b54d4946c945a17b28bd99462dbaa07afecca2 GPL-3.0-only: firmware/src/usb_host.c, tests/usb_host_test.c enumeration/hub/fault SIE model, MIDI host NOT MSC; docs/BOOT-SAFETY.md cut/retry, not universal.
- fm1-emu 59842cab93571ad73a763165e5e730c0c946f928 MIT: crates/fm1-soc/src/usb.rs device-mode, NOT host MSC; spiflash.rs P25Q80/UC25HQ80, power-cut injection. Compare #233/#238.
- lilfm1buddy f99cc6929c83a30a7c160cda3ae5f1756ca2314b GPL-3.0: esp32/disk.cpp 39–49 clears dirty before erase/write success; retry risk. External active ESP32, not passive USB disk.
- m-unbricker 204f88ddfb9d9b552018bd199bfa7daf62c1591d MIT: src/husb.rs / src/bot.rs same-chip USB0 host control/bulk, recovery disk protocol not generic files; check Apache-2.0 SDK attribution/dependencies before port. No recovery action.
- m-bootloader 6e6aeaa62cda3bcb8dc6487d684b00c6f480379f MIT: rust/tests/nor.rs, sdboot.rs, loader_lifecycle.rs: NOR constraints, simulated FAT32 SD, cut/retry. No replacement authorization.
- m-flasher 500cb94c390ab5b25d9b34151f4c15ae8d3dc5a0 MIT: src/tests.rs and web/test/formats.test.mjs integrity, protected regions, simulated device; private actual images skipped without FLASHER_TEST_DATA.
- fm1-base d5f4cb5ef63c5c305a91449e3a8a479a3b99dd27 MPL-2.0: device/backup.c excludes calibration, CRC per object; device/msc.c USB DEVICE not host; device/storage.c CRC/previous version; lib/fatfs separate license.
- Adafruit/jedgarpark FM-1_Flasher 15f298299d1aabe1855bed33040e4513f8d2b849 GPL-3.0-only: fm1catalog.py SHA256/package metadata; fm1update.py timeout/retry. No GPL source copied.
## Reproduce (host only)
From vendor/fm1-usb-stick: make test (gcc, dosfstools, mtools, Python3).
From usb-storage-research:
```sh
cc -std=c11 -O2 -Wall -Wextra -Werror -Ivendor/fm1-usb-stick/src candidate/msc.c candidate/test_msc_strict.c -o /tmp/fm1-msc-strict
/tmp/fm1-msc-strict
```
NOT_EXECUTED: current shell cannot resolve github.com and lacks mkfs.fat/mcopy; actual C build not yet evidenced. Nine synthetic cases prepared, not passed. Full FAT corruption/overflow, SCSI short/phase/retry, disconnect, concurrent mounts, hardware gating, consumer integration remain open. No merge or deployment.