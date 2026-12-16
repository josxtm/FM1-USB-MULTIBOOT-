# USB-STORAGE-001 / F02-R2 — 2026-12-16
Parent 8ec667763beaf1fe0476a8c1476b89ce99ed7168; isolated research branch. No hardware, actual firmware, bootloader, workflows or other module modifications.
## Observed local execution
GCC -O2 -Wall -Wextra -Werror: original strict regression 9/9 PASS and expanded virtual BOT fixture all assertions PASS. Repeated with ASan+UBSan (-no-pie), exit 0, no diagnostic. Added phase status reset then next read, deny WRITE/FORMAT and raw READ before transport, INQUIRY validation and invalid block size. Raw read-only diagnostic API restricted to fixed INQUIRY/REQUEST SENSE; REQUEST SENSE positive path not yet tested. This is not a security sandbox.
Python FAT32 reference harness calls compiled MSC library via ctypes and virtual CBW/data/CSW. Synthetic 66583 sectors x 512 bytes, FAT mirrors, fragmented 700-byte file. 12/12 unittest PASS normal and -O, same tests not double counted. Cases: direct volume, MBR, partition bounds, data corruption, mirror divergence, cycle, premature EOC, trailing chain, BPB, geometry, wrong external digest and unchanged image. Expected digest from trusted test fixture, not from disk. No disk images or binaries published. Reference reader is deliberately limited to mirrored FAT32, 512-byte sectors, 1 sector/cluster, single-cluster root, 8.3 names and <=1 MiB file; not the upstream C FAT reader, no GPT/exFAT or physical compatibility asserted. Upstream C FAT parser full suite still not executed.
## Reproduce from usb-storage-research
```sh
set -e
inc=vendor/fm1-usb-stick/src
for test in candidate/test_msc_strict.c f02-r2/virtual_bot_test.c; do
  cc -std=c11 -O2 -Wall -Wextra -Werror -I"$inc" f02-r2/msc.c "$test" -o /tmp/fm1-test-r2
  /tmp/fm1-test-r2
  cc -std=c11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -no-pie -Wall -Wextra -Werror -I"$inc" f02-r2/msc.c "$test" -o /tmp/fm1-test-r2-san
  /tmp/fm1-test-r2-san
done
cc -std=c11 -shared -fPIC -O2 -Wall -Wextra -Werror -I"$inc" f02-r2/msc.c -o /tmp/fm1-msc-r2.so
python f02-r2/fat32_msc_test.py /tmp/fm1-msc-r2.so -v
python -O f02-r2/fat32_msc_test.py /tmp/fm1-msc-r2.so -q
```
Local Git blob pins: msc.c 8b8003f80caac0cb2b9a78bf493358e35a197f9a; virtual_bot_test.c 12667a91a6e672209baad64db4ddad382621dbb9; fat32_msc_test.py 8d407707c3372b19c627a34859ba38a5cf795918. MIT upstream attribution in vendor/fm1-usb-stick/LICENSE. Derived C code under MIT.
Next: broader FAT C validation, proper CDB/buffer-capacity API, media identity and detach handling, emulated SIE host model. Central v1 remains without MSC host; no original firmware execution. No merge or acceptance of physical use.