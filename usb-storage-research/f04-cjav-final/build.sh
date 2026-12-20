#!/usr/bin/env bash
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd)
ex=crates/fm1-soc/examples
python3 -B "$D/writer.py"
sed 's/disk: Vec<u8>/disk: Vec<u8>, arm: Option<[u8;32]>/;s/s.stage_ro(disk);/if let Some(token) = arm { s.stage_f04(disk, stage, token); } else { s.stage_ro(disk); }/' ref/f03-r8/boot.inc > "$ex/boot04.inc"
cp "$D/bridge.rs" "$ex/"
cc -O2 -Wall -Wextra -Werror -fPIC -shared backend/fat_read.c -o backend/fat.so
cargo build --locked -p fm1-soc --example lab --example bridge
cp target/debug/examples/libbridge.so target/bridge.so
sha256sum target/bridge.so target/debug/examples/lab backend/fat.so media/AUD005-A.img
cargo test --locked -p fm1-soc --lib -- usb::tests:: host::tests::reject_write_and_out_of_range host::tests::stale_session_cannot_resume tests::usb_frame_and_bus_reset_interrupts_are_acknowledged_independently --test-threads=1
