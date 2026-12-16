# USB-STORAGE-001 / F02-R4 — original C FAT integration
Parent d493013af2ae624a10ee9681ed2e85aa5348bd2e. 2026-12-16. Research-only, no main merge.
## Source acquisition and verification
DNS github.com still fails in local shell. Full upstream C and header retrieved via connector, manually reconstructed after deterministic block-comment removal, trimming each line and removing blank lines. Exact normalized Git blob IDs verified independently using GitHub create_blob from pinned source and local git hash-object:
- fat_ro.c original 76292da198171441444d081f23adc427f428358c => normalized 486df74ac6055c6ed3801b954c104a09b68fb805 (13977 bytes).
- fat_ro.h original 5d28e0db39556a26b334702ce8dd3f1a17b988ba => normalized be9937c5e4b8f09e7f876b94a38ec46f937c6316 (2392 bytes).
No normalized duplicates committed. Original vendor remains canonical, MIT license retained. Full parser compiled, but upstream mkfs/mtools test suite NOT_EXECUTED.
## Test execution
GCC -O2 -Wall -Wextra -Werror compiled candidate MSC, normalized upstream fat_ro and new bridge including F02-R3 guard. Python unittest: 16/16 normal (0.508 s), 16/16 -O (0.511 s), 16/16 with C UBSan library -fno-sanitize-recover=all (0.524 s); exits 0, no diagnostic. Same tests, not 48 unique. Local bridge blob a23cd10b5b8c91442500f4d3496d6c0343666305; test blob e8a53baa74ee5e324a75643d3716e189319033c9.
Real C fat_mount, fat_stat, fat_read through partition-relative guard and MSC synthetic BOT. FAT32 700-byte fragmented file, MBR and superfloppy, malformed geometry, bad cluster, root cross-link, cycles, mirror divergence, early EOC, extra chain, duplicate, LFN refusal, missing filename, inadequate buffer, injected read error, independent digest negative control, unchanged image. A digest mismatch is detected by external test, not rejected by extraction alone.
## Reproduce (canonical source in checkout; local execution used normalized copies)
From usb-storage-research:
```sh
set -e
inc=vendor/fm1-usb-stick/src
cc -std=c11 -shared -fPIC -O2 -Wall -Wextra -Werror -I"$inc" -If02-r3 f02-r2/msc.c "$inc/fat_ro.c" f02-r4/fat_bridge.c -o /tmp/libbridge.so
python f02-r4/test_fat_bridge.py /tmp/libbridge.so -v
python -O f02-r4/test_fat_bridge.py /tmp/libbridge.so -q
cc -std=c11 -shared -fPIC -O1 -g -fsanitize=undefined -fno-sanitize-recover=all -Wall -Wextra -Werror -I"$inc" -If02-r3 f02-r2/msc.c "$inc/fat_ro.c" f02-r4/fat_bridge.c -o /tmp/libbridge-ubsan.so
python f02-r4/test_fat_bridge.py /tmp/libbridge-ubsan.so -q
```
For exact local normalization, prepend "/* SPDX-License-Identifier: MIT; comment-stripped upstream for local test */" and LF to source after removing block comments via non-greedy regex, stripping each line and dropping empty lines; retain final LF. Source hashes above are authoritative. Reproduction command on canonical untouched sources not separately executed here.
## Limits
Strict FAT32 subset: 512-byte sectors, two mirrored FATs, single-cluster root, ASCII uppercase short names A-Z/0-9/underscore, 1 MiB file limit, no LFN/subdirectories/FAT16 extraction/GPT/exFAT. Test payload is 700 bytes only. Requires stable media and serial access: upstream global fat_multi_ok, no concurrent or same-capacity media replacement validation. Buffer and name length are caller contract. External trusted digest check mandatory before use. No claims of safe malicious-media handling, independent firmware execution, physical USB, controller SIE integration, firmware loading, write, or recovery. F02 subset read path PASS, broader acceptance pending; F03 no new implementation. Next: SIE virtual device fixture (control enumeration, bulk transactions, reset/stall/timeouts) and media generation token; preserve central v1 and no physical operations or merges.
