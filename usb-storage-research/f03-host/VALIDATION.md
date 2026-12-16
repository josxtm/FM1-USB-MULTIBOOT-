# USB-STORAGE-001 / F03-R1 — USB Host transfer-level fixture
Parent b3c06f4118fd3c299208cca28c4e73f1a3529388. Research branch only.
## Execution
Reused existing locally compiled F02-R4 C bridge libraries, GCC 14.2.0; local source blob IDs rechecked: msc.c 8b8003f80caac0cb2b9a78bf493358e35a197f9a, fat_guard.c 88b192fda640200bda95e7f6dbf809cf6c6d1e13, fat_bridge.c a23cd10b5b8c91442500f4d3496d6c0343666305, normalized upstream fat_ro.c 486df74ac6055c6ed3801b954c104a09b68fb805, fat_ro.h be9937c5e4b8f09e7f876b94a38ec46f937c6316, fixture 8d407707c3372b19c627a34859ba38a5cf795918.
Local binary SHA256 libbridge.so dbe1ac96be417cdbbd86df5e85663e56c378d61ee912be370d30f6d04636d9bd; libbridge-ubsan.so 5c6ff68cf7f5836a264b91a06b4f324607027bbc399c9d496321948eff16b4f6. No binary published.
19/19 unittest normal (1.416s), Python -O (1.418s), C UBSan library (1.041s), exit 0 each, no diagnostic. Same tests, not 57 unique. Actual compiled C MSC and FAT reader driven through ctypes. Tests: descriptors, address and configuration state, enumeration, FAT32 extraction, MBR, digest rejection, simulated stall and timeout recovery, detach during transfer, same-capacity media replacement, bus reset invalidation, invalid CBW, wrong endpoint, write rejection, two independent instances (serial), immutable medium copy. 700-byte file fixture, >100 synthetic packet events. Expected SHA256 external to media.
## Reproduction
Build libraries using f02-r4/VALIDATION.md. From usb-storage-research:
```sh
python f03-host/test_usb_host.py /tmp/libbridge.so -v
python -O f03-host/test_usb_host.py /tmp/libbridge.so -q
python f03-host/test_usb_host.py /tmp/libbridge-ubsan.so -q
```
## Scope and gaps
Transfer-level reference only: fixed synthetic descriptors, abstract EP0 control (no individual setup/data/status packet timing), bulk max packet 64 bytes, simple read-only BOT, 1 LUN, 16 sectors/command maximum. No USB PHY, real bus timings, PID/toggle/CRC, NAK scheduler, interrupt, DMA, register or SIE emulation; no formal USB compliance. Generation token invalidates old sessions after reset/detach/replacement; synthetic serial operations, not concurrency protection or physical-media identity. Error injection on first bulk IN, not exhaustive. No writes or original firmware execution. Existing FAT subset restrictions apply.
Next F03-R2: inspect pinned host register paths and specify explicit MMIO/SIE state transition model, separate device role from host role; compare control/bulk traces against fixture, run existing device role regressions before proposing capability extension to central contract. No changes to emulator branches, contract v1, workflows, hardware, firmware, main or permissions. F03 transfer model PASS; native SIE integration NOT_EXECUTED.
