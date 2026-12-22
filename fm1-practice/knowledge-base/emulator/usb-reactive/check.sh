#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
binary=$(realpath "${1:?candidate}")
input=$(realpath "${2:?V15}")
script=$(realpath "$(dirname "$0")/smoke.py")
expected=db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a
test "$(sha256sum < "$input" | cut -d' ' -f1)" = "$expected"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
install -m 444 "$input" V15.fwsc
sha256sum V15.fwsc > before
sha256sum "$binary"
timeout -k 2 25 unshare -Urn bash -eu -c '
    ip link set lo up
    ip -br addr
    prlimit --as=1073741824 --cpu=20 --nofile=128 -- "$1" --fwsc V15.fwsc \
        --headless --midi none --usb --remote 18137 &
    pid=$!
    trap "kill $pid 2>/dev/null || true" EXIT
    sleep .35
    python -u "$2"
    wait "$pid"
    trap - EXIT
    echo exit=0
' check "$binary" "$script"
cat before
sha256sum -c before
