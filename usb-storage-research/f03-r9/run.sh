#!/usr/bin/env bash
# Run only from a new, disposable checkout of the pinned motor.
set -euo pipefail
J=$(cd "$(dirname "$0")" && pwd)
R=$(dirname "$J")
D=$R/f03-r8
test "$(git rev-parse HEAD)" = 6aa022580b3f264b58ff60a73896436c0775c5e8
test "$(pwd -P)" = "$(git rev-parse --show-toplevel)"
test -z "$(git status --porcelain --ignored)"
export PYTHONDONTWRITEBYTECODE=1 CARGO_INCREMENTAL=0
export RUSTFLAGS="--remap-path-prefix=$PWD=/engine -C debuginfo=0"
unset PYTHONOPTIMIZE CARGO_TARGET_DIR
rustc -V
cargo -V
python3 -V
bwrap --version
git rev-parse HEAD
sha256sum Cargo.lock
mkdir audit
git -C "$R/.." archive 894667a708445e75de607362f60abe85d48a2036:usb-storage-research/aud-005 | tar -xf - -C audit
(cd audit; sha256sum -c SHA256SUMS)
python3 audit/make_fixture.py media
cmp audit/fixtures.json media/fixtures.json
for patch in "$R/f03-r3/engine.patch" "$R/f03-r4/core.patch" "$R/f03-r5/engine.patch" "$R/f03-r6/late.patch" "$D/engine.patch"; do
    sha256sum < "$patch"
    git apply "$patch"
done
cp "$R/f03-r6/guest.py" .
git apply "$D/input.patch"
ex=crates/fm1-soc/examples
cp "$D"/{boot.inc,layout.rs} "$J/lab.rs" "$R/f03-r7/observe.inc" "$ex/"
for mode in irq poll; do
    python3 guest.py "$mode"
    cp guest.bin "$ex/$mode.bin"
    cp main.len "$ex/$mode.len"
done
cargo test --locked -p fm1-soc --lib -- usb host audio midi fwsc::tests::container_counts_blocks_and_reads_the_identity the_flash_part_sets_the_fm1s_jedec_id --test-threads=1
cargo build --locked -p fm1-soc --example lab --example layout
sha256sum target/debug/examples/{lab,layout}
python3 "$J/supervise.py"
