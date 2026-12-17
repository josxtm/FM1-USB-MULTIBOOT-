#!/usr/bin/env bash
# Execute only authored synthetic guests in a disposable, clean engine checkout.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd)
aud=894667a708445e75de607362f60abe85d48a2036
test "$(git rev-parse HEAD)" = 6aa022580b3f264b58ff60a73896436c0775c5e8
test "$(pwd -P)" = "$(git rev-parse --show-toplevel)"
test -z "$(git status --porcelain --ignored)"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
rustc -V
cargo -V
python3 -V
git rev-parse HEAD
sha256sum Cargo.lock
mkdir audit
git -C "$D/../.." archive "$aud:usb-storage-research/aud-005" | tar -xf - -C audit
(cd audit && sha256sum -c SHA256SUMS)
python3 audit/make_fixture.py media
cmp audit/fixtures.json media/fixtures.json
for patch in "$D/../f03-r3/engine.patch" "$D/../f03-r4/core.patch" "$D/engine.patch"; do
    sha256sum < "$patch"
    git apply "$patch"
done
cp "$D"/{preflight,r5}.rs "$D/../f03-r4/cpu_usb.rs" crates/fm1-soc/examples/
cargo test --locked -p fm1-soc --lib -- usb host audio midi fwsc::tests::container_counts_blocks_and_reads_the_identity --test-threads=1
cargo build --locked -p fm1-soc --example preflight --example r5 --example cpu_usb
bin=${CARGO_TARGET_DIR:-target}/debug/examples
python3 "$D/../f03-r4/guest.py"
"$bin/cpu_usb" > legacy.trace
cmp legacy.trace "$D/../f03-r4/guest.trace"
echo 'EP1 R4 trace unchanged'
for mode in irq poll; do
    python3 "$D/guest.py" "$mode"
    timeout 30 "$bin/r5" > "$mode.trace"
    sha256sum guest.bin "$mode.trace"
    python3 "$D/verify.py" "$mode" "$mode.trace"
    if test -f "$D/logs/$mode.trace.gz"; then
        gzip -dc "$D/logs/$mode.trace.gz" | cmp - "$mode.trace"
    fi
    sed '0,/ CBW /s/55534243/55534244/' "$mode.trace" > corrupt.trace
    if python3 "$D/verify.py" "$mode" corrupt.trace 2>negative.log; then exit 1; fi
    grep -q AssertionError negative.log
    echo "$mode corrupt CBW trace rejected"
done
