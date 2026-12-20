#!/usr/bin/env bash
# Run in a clean disposable checkout of upstream fm1-emu.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd)
test "$(git rev-parse HEAD)" = 6aa022580b3f264b58ff60a73896436c0775c5e8
test -z "$(git status --porcelain --ignored)"
mkdir audit ref
git -C "$D/../.." archive 894667a708445e75de607362f60abe85d48a2036:usb-storage-research/aud-005 | tar xf - -C audit
git -C "$D/../.." archive fbb45f94d0ae3a9be296960f3bb2ecc844fec517:usb-storage-research | tar xf - -C ref
for p in f03-r3/engine f03-r4/core f03-r5/engine f03-r6/late f03-r8/engine; do
    git apply "ref/$p.patch"
done
git apply "$D/../f04-close/native.patch"
git apply "$D/gate.patch"
cp ref/f03-r6/guest.py .
git apply ref/f03-r8/input.patch
ex=crates/fm1-soc/examples
cp ref/f03-r8/boot.inc ref/f03-r9/lab.rs ref/f03-r7/observe.inc "$ex/"
for mode in irq poll; do
    python3 guest.py "$mode"
    cp guest.bin "$ex/$mode.bin"
    cp main.len "$ex/$mode.len"
done
python3 audit/make_fixture.py media
cmp audit/fixtures.json media/fixtures.json
mkdir backend
src=$D/../f04-final
(cd "$src/r11" && sha256sum -c ../manifest-r11.sha256)
cp "$src"/r11/{bot_write.py,guarded.py,write_adapter.py,fat_read.c} backend/
patch -F0 -d backend -p0 < "$D/../f04-close/replay.patch"
patch -F0 -d backend -p0 < "$D/fat-a.patch"
cat >>crates/fm1-soc/Cargo.toml <<'EOF'

[[example]]
name = "bridge"
crate-type = ["cdylib"]
EOF
