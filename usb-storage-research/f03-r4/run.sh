#!/usr/bin/env bash
# Run in a disposable, clean checkout of fm1-emu.
set -euo pipefail
R=$(cd "$(dirname "$0")" && pwd)
test "$(git rev-parse HEAD)" = 6aa022580b3f264b58ff60a73896436c0775c5e8
test -z "$(git status --porcelain)"
(cd "$R" && sha256sum -c SHA256SUMS)
(cd "$R/../f03-r3" && sha256sum -c SHA256SUMS)
git apply "$R/../f03-r3/engine.patch"
git apply "$R/core.patch"
cp "$R/cpu_usb.rs" crates/fm1-soc/examples/
export PYTHONDONTWRITEBYTECODE=1
python "$R/guest.py"
cargo run --locked -p fm1-soc --example cpu_usb >guest.trace
cmp guest.trace "$R/guest.trace"
python "$R/verify.py" guest.trace
python "$R/control.py" target/debug/examples/cpu_usb
python "$R/test_intake.py"
CARGO_PROFILE_TEST_OPT_LEVEL=2 CARGO_PROFILE_TEST_OVERFLOW_CHECKS=true cargo test --locked -p fm1-core
CARGO_PROFILE_TEST_OPT_LEVEL=2 cargo test --locked -p fm1-soc --no-run 2>&1 | tee soc-build.log
mapfile -t bins < <(sed -n 's/.*Executable.*(\(.*\))$/\1/p' soc-build.log)
test "${#bins[@]}" = 2
python "$R/suite.py" "${bins[@]}"
cargo test --locked -p fm1-soc --doc
cargo test --locked -p fm1-live -p fm1-map -p fm1-emu -p fm1-isa -p fm1-web --no-fail-fast
