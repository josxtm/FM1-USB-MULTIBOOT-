#!/usr/bin/env bash
# Run from a disposable clean clone of the pinned motor.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd)
R=$(dirname "$D")
J="$R/f03-r7"
test "$(git rev-parse HEAD)" = 6aa022580b3f264b58ff60a73896436c0775c5e8
test "$(pwd -P)" = "$(git rev-parse --show-toplevel)"
test -z "$(git status --porcelain --ignored)"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE CARGO_TARGET_DIR
rustc -V
cargo -V
python3 -V
bwrap --version
git rev-parse HEAD
sha256sum Cargo.lock
for pair in 005:894667a708445e75de607362f60abe85d48a2036 006:67de1ac63f794bde4265fc0d93687a084db7b22d; do
    dest=aud-${pair%:*}
    mkdir "$dest"
    git -C "$R/.." archive "${pair#*:}:usb-storage-research/$dest" | tar -xf - -C "$dest"
    (cd "$dest"; sha256sum -c SHA256SUMS)
done
python3 aud-005/make_fixture.py media
cmp aud-005/fixtures.json media/fixtures.json
python3 aud-006/vectors.py media vectors
cmp aud-006/vectors.json vectors/vectors.json
for patch in "$R/f03-r3/engine.patch" "$R/f03-r4/core.patch" "$R/f03-r5/engine.patch" "$D/late.patch"; do
    sha256sum < "$patch"
    git apply "$patch"
done
cp "$D/r6.rs" "$R/f03-r5/r5.rs" "$J"/{map.rs,probe.rs,observe.inc} crates/fm1-soc/examples/
cargo test --locked -p fm1-soc --lib -- usb host audio midi fwsc::tests::container_counts_blocks_and_reads_the_identity the_flash_part_sets_the_fm1s_jedec_id --test-threads=1
cargo build --locked -p fm1-soc --example r5 --example r6 --example map --example probe
for mode in irq poll; do
    python3 "$R/f03-r5/guest.py" "$mode"
    timeout 30 target/debug/examples/r5 > "$mode.trace"
    gzip -dc "$R/f03-r5/logs/$mode.trace.gz" | cmp - "$mode.trace"
    python3 "$R/f03-r5/verify.py" "$mode" "$mode.trace" > "$mode.log"
    echo "R5 $mode incl WRITE stall and recovery identical"
done
python3 "$D/check.py"
python3 "$J/isolate.py"
