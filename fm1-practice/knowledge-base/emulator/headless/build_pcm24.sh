#!/usr/bin/env bash
# Offline candidate build. Requires pre-acquired source, Rust and Cargo cache.
set -euo pipefail
umask 077
PIN=6aa022580b3f264b58ff60a73896436c0775c5e8
USB_BLOB=37c14472bb9258eb7e92e6cd07856b865bf0c374
MAIN_BLOB=00741f902ccc6704cfffbf0d66b408d8549a58c2
PATCH_BLOB=c9742a7b0c727c168584ac6ec0c784cd22c5f1c5
if [[ $# != 3 ]]; then
    echo 'Usage: build_pcm24.sh UPSTREAM_CHECKOUT NEW_OUTPUT_DIR RUST_VERSION' >&2
    exit 2
fi
source_dir=$(realpath -e -- "$1")
out=$(realpath -m -- "$2")
toolchain=$3
[[ $toolchain =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo 'exact Rust release required' >&2; exit 2; }
[[ $(uname -s) == Linux && $(uname -m) == x86_64 ]] || { echo 'Linux x86_64 required' >&2; exit 2; }
for cmd in git cargo rustc rustup sha256sum; do
    command -v "$cmd" >/dev/null || { echo "missing tool: $cmd" >&2; exit 2; }
done
[[ ! -e "$out" && ! -L "$out" ]] || { echo 'output already exists' >&2; exit 2; }
patch=$(realpath -e -- "$(dirname -- "$0")/pcm24-v060.patch")
[[ $(git hash-object "$patch") == "$PATCH_BLOB" ]] || { echo 'patch identity mismatch' >&2; exit 2; }
[[ $(git -C "$source_dir" rev-parse "$PIN^{commit}") == "$PIN" ]] || { echo 'upstream commit unavailable' >&2; exit 2; }
[[ $(git -C "$source_dir" rev-parse "$PIN:crates/fm1-soc/src/usb.rs") == "$USB_BLOB" ]] || { echo 'USB source identity mismatch' >&2; exit 2; }
# Keep dependencies offline and compiler version explicit; never install tools here.
export RUSTUP_AUTO_INSTALL=0
full_toolchain="$toolchain-x86_64-unknown-linux-gnu"
rustup toolchain list | awk -v t="$full_toolchain" '$1 == t { found=1 } END { exit !found }' || { echo 'pinned toolchain not installed' >&2; exit 2; }
[[ $(rustc "+$full_toolchain" --version) == "rustc $toolchain "* ]] || { echo 'Rust version mismatch' >&2; exit 2; }
mkdir -m 700 -- "$out"
printf 'INCOMPLETE\n' > "$out/status"
trap 'rc=$?; if (( rc != 0 )); then printf "FAILED exit=%s\n" "$rc" > "$out/status"; fi' EXIT
export CARGO_NET_OFFLINE=true
export CARGO_TARGET_DIR="$out/target"
export LC_ALL=C TZ=UTC
# Isolate source changes from the input checkout and reject symlinked patch targets.
git clone --no-hardlinks --no-checkout -- "$source_dir" "$out/upstream" > "$out/checkout.log" 2>&1
git -C "$out/upstream" checkout --detach "$PIN" >> "$out/checkout.log" 2>&1
cd "$out/upstream"
[[ ! -L crates/fm1-soc/src/usb.rs && $(git hash-object crates/fm1-soc/src/usb.rs) == "$USB_BLOB" ]]
[[ ! -L crates/fm1-live/src/main.rs && $(git hash-object crates/fm1-live/src/main.rs) == "$MAIN_BLOB" ]]
[[ -z $(git status --porcelain --untracked-files=no) ]]
git apply --check "$patch"
git apply "$patch"
[[ $(git diff --name-only) == $'crates/fm1-live/src/main.rs\ncrates/fm1-soc/src/usb.rs' ]]
git diff --check
{
    printf 'upstream_commit=%s\npatch_blob=%s\n' "$PIN" "$PATCH_BLOB"
    rustc "+$full_toolchain" -vV
    cargo "+$full_toolchain" -V
    sha256sum Cargo.lock crates/fm1-live/src/main.rs crates/fm1-soc/src/usb.rs "$patch"
} > "$out/provenance.txt"
cargo "+$full_toolchain" test --release --locked --offline -p fm1-soc --lib usb::tests > "$out/usb-tests.log" 2>&1
grep -Eq 'test result: ok\. [1-9][0-9]* passed; 0 failed' "$out/usb-tests.log"
cargo "+$full_toolchain" build --release --locked --offline -p fm1-live > "$out/build.log" 2>&1
install -m 500 "$CARGO_TARGET_DIR/release/fm1-live" "$out/fm1-live-pcm24"
cp -- LICENSE "$out/LICENSE.upstream"
(cd "$out" && sha256sum fm1-live-pcm24 > SHA256SUMS)
# Do not execute a candidate engine until its digest is explicitly accepted.
printf 'BUILT_NOT_FIRMWARE_VALIDATED\n' > "$out/status"
