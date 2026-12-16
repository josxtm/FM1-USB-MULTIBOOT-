# USB-STORAGE-001 F02-R3 — FAT geometry guard and SIE gap
2026-12-16. Parent b73a577fb00b3eaacd0cbaa5171c0e98481cc238. Research only, no product merge.
## Original FAT reader — static audit
Pinned vendor fat_ro.c blob 76292da198171441444d081f23adc427f428358c and header 5d28e0db39556a26b334702ce8dd3f1a17b988ba re-read. fat_mount has no capacity parameter; 32-bit multiplication/addition of FAT geometry; known FAT MBR partition type accepted without checking partition length. next_cluster conflates EOC and errors; directory LFN assembly lacks checksum/sequence validation; GPT parser accepts arbitrary entry sizes and low 32-bit addresses. These are source-review findings, not dynamically reproduced vulnerabilities. Full original C reader NOT_EXECUTED (source accessible through connector but not directly retrievable in shell; DNS and mkfs.fat/mcopy absent). Do not claim original FAT C full suite PASS.
## New tested candidate
Independent geometry/read guard, C, layered on F02-R2 MSC and previous synthetic BOT. Explicit MBR slot or superfloppy, no auto fallback. Strict 512-byte sectors, two FATs, 64-bit geometry arithmetic, capacity and buffer checks, no GPT/hybrid, reject invalid root, FAT too small and media capacity change. 20 unittest cases PASS normal, Python -O, and C UBSan library (no diagnostics); three executions of same cases, not 60 unique tests. FAT16 geometry only, FAT32 MBR/superfloppy, single sector actual data read, unchanged medium. The guard does not validate all FAT metadata/chains, duplicate entries or MBR overlap; caller must use trusted returned geometry, re-probe on change, no same-capacity identity detection. Original FAT reader not yet wired to guard. Multi-sector reads not exercised by Python fixture.
Local hashes: fat_guard.c 88b192fda640200bda95e7f6dbf809cf6c6d1e13; test_fat_guard.py 47d1513589d88c4d875cedf3db1b4185544f4236; F02-R2 msc.c 8b8003f80caac0cb2b9a78bf493358e35a197f9a. GCC 14.2.0. No binaries/images published.
Reproduce from usb-storage-research:
```sh
set -e
inc=vendor/fm1-usb-stick/src
cc -std=c11 -shared -fPIC -O2 -Wall -Wextra -Werror -I"$inc" f02-r2/msc.c f02-r3/fat_guard.c -o /tmp/libguard.so
python f02-r3/test_fat_guard.py /tmp/libguard.so -v
python -O f02-r3/test_fat_guard.py /tmp/libguard.so -q
cc -std=c11 -shared -fPIC -O1 -g -fsanitize=undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -I"$inc" f02-r2/msc.c f02-r3/fat_guard.c -o /tmp/libguard-ubsan.so
python f02-r3/test_fat_guard.py /tmp/libguard-ubsan.so -q
```
## F03 SIE integration plan (not executed)
m-unbricker @204f88ddfb9d9b552018bd199bfa7daf62c1591d src/husb.rs blob c22a09bfb346739726eed69cd53d9808f1f8fea7: host USB0 polled control EP0 and bulk, SIE access 123–149, mode setup 166+, control 295+, bulk_setup 367+, bulk_out 396+, bulk_in 449+. MIT; verify dependencies and attribution before port.
Melodee @73b54d4946c945a17b28bd99462dbaa07afecca2 tests/usb_host_test.c blob 0656fa38db8dd1813b1e29df2d24ab159e4a3cdc: SIE mock 213–294, MIDI host and enumeration, not controller silicon; GPL reference only.
fm1-emu @59842cab93571ad73a763165e5e730c0c946f928 crates/fm1-soc/src/usb.rs blob 37c14472bb9258eb7e92e6cd07856b865bf0c374: device role, read/write registers 334/346, SIE 413/463, dev_setup/in/out 540/559/641, frame 723, external host enumerate 842. Need explicit host role and virtual peripheral, not relabel existing external host. Plan: isolate register adapter, test role transitions, EP0 enumeration, bulk IN/OUT packets and reset/stall/timeouts against synthetic device, compare existing device-role regressions, add explicit capability proposal to #233/#238 only after evidence. No contract or emulator branch changed. No original firmware or physical execution. 
Next: exact full upstream C parser build, bounded adapter and malformed-chain/LFN tests; then SIE virtual register fixture. All original vendor files remain intact.