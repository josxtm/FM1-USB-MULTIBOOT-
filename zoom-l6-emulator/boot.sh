#!/usr/bin/env bash
# FM1 adapter: execute stock L6 boot test only; never flash hardware.
set -euo pipefail
pin=96682095feb0a7b1cbc8dcc1c615a9641a84dda2
expected=0517813eca54f29f6bb70d2010d9b34642c16613bea3e7c8c9e6d73bf1c5ba60
if [[ $# != 3 ]]; then
  echo "Usage: bash boot.sh UPSTREAM_CHECKOUT PRIVATE_L6_BIN NEW_PRIVATE_RUN_DIR" >&2
  exit 2
fi
for cmd in git cargo sha256sum realpath python3; do
  command -v "$cmd" >/dev/null || { echo "BLOCKED: missing $cmd" >&2; exit 3; }
done
src=$(realpath -e "$1")
fw=$(realpath -e "$2")
out=$(realpath -m "$3")
[[ -f "$fw" ]] || { echo "BLOCKED: firmware missing" >&2; exit 3; }
[[ "$(git -C "$src" rev-parse HEAD)" == "$pin" ]] || { echo "BLOCKED: wrong revision" >&2; exit 3; }
[[ -z "$(git -C "$src" status --porcelain --untracked-files=normal)" ]] || { echo "BLOCKED: dirty checkout" >&2; exit 3; }
[[ "$(sha256sum "$fw" | cut -d' ' -f1)" == "$expected" ]] || { echo "BLOCKED: wrong firmware SHA256" >&2; exit 3; }
case "$out/" in "$src/"*) echo "BLOCKED: run directory must be outside source checkout" >&2; exit 3;; esac
umask 077
mkdir "$out"
python3 - "$fw" "$out/config.toml" <<'PY'
import json, sys
from pathlib import Path
Path(sys.argv[2]).write_text('version = 1\nmodel = "l6"\n[firmware]\nl6 = '+json.dumps(sys.argv[1],ensure_ascii=False)+'\n')
PY
printf 'source=%s\nfirmware_sha256=%s\n' "$pin" "$expected" > "$out/inputs.txt"
cd "$src"
# No patches, no GUI, no connected physical device; upstream boot scenario.
cargo fetch --locked 2>&1 | tee "$out/fetch.log"
cargo run --offline --locked -p qemu-build -- --minimal 2>&1 | tee "$out/build.log"
cargo l6test check --config "$out/config.toml" 2>&1 | tee "$out/check.log"
cargo l6test run --config "$out/config.toml" --case boot --model l6 --backend headless --jobs 1 --output "$out/results" 2>&1 | tee "$out/test.log"
# Exit zero is not by itself a firmware PASS: inspect the upstream report and case evidence.
echo "Run completed; inspect report.json and case evidence before certification."
