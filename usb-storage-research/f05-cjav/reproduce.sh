#!/usr/bin/env bash
# Run as an ordinary user in an authorized private Linux x86-64 environment.
set -euo pipefail
umask 077
D=$(cd "$(dirname "$0")" && pwd)
repo=$(git -C "$D" rev-parse --show-toplevel)
base=d479d6fd41491d1825805f7d0539bd056ea72f3a
F04="$repo/usb-storage-research/f04-cjav-final"
parent=$(realpath "${1:?pass an existing private workspace directory}")
test "$(id -u)" -ne 0
test "$(uname -m)" = x86_64
git -C "$repo" diff --exit-code "$base" -- usb-storage-research/f04-cjav-final usb-storage-research/f04-final usb-storage-research/f04-close
(cd "$F04" && sha256sum -c SHA256SUMS)
(cd "$D" && sha256sum -c SHA256SUMS)

bwrap --unshare-all --as-pid-1 --new-session --die-with-parent --clearenv --cap-drop ALL \
    --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --remount-ro / -- /usr/bin/true
work=$(mktemp -d "$parent/f05.XXXXXXXX")
git -C "$repo" fetch --no-tags origin fbb45f94d0ae3a9be296960f3bb2ecc844fec517 894667a708445e75de607362f60abe85d48a2036
git clone --depth=1 --branch v0.6.0 https://github.com/joakimeriksson/fm1-emu.git "$work/emu"

(
    cd "$work/emu"
    date -u +%FT%TZ
    git rev-parse HEAD
    rustc --version
    cargo --version
    cc --version | head -1
    /usr/bin/python3 --version
    bwrap --version
    bash "$F04/setup.sh"
    # Compile with F04's exact build recipe. Its last line is the historical Rust test selection.
    bash -c "$(sed '/^cargo test /d' "$F04/build.sh")" "$F04/build.sh"
) 2>&1 | tee "$work/build.log"
python3 -B "$D/run.py" "$work/emu" "$work/fixtures" "$work/evidence" | tee "$work/execution.log"
printf 'Evidencia local: %s\n' "$work"
