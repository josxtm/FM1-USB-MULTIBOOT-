#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# Run after the original browser build. Never write into build/emu or firmware/.
set -eu
tools=$(cd "$(dirname "$0")" && pwd)
cd "${1:?Usage: sh felucca-bridge-build.sh /path/to/Felucca}"
die() { echo "BRIDGE-01: $*" >&2; exit 1; }

test "$(git rev-parse HEAD)" = a099e112dafc1654127ad5c9e560257dd0d31159 || die "expected v1.8.4 commit"
git diff --quiet --ignore-submodules=none HEAD -- || die "modified upstream or submodules"
test "$(git -C firmware/bsp rev-parse HEAD)" = 9670b5d34082700d0a7413eb6264abe1756c0ece || die "unexpected BSP"
test "$(git -C firmware/engines rev-parse HEAD)" = 9a304aac5b2c29b14f38b8c7777f2dea5531bb92 || die "unexpected engines"
test -s build/emu/felucca.wasm || die "build the independent reference first"
emcc --version | head -1 | grep -F ' 3.1.74 ' || die "expected Emscripten 3.1.74"

# Only the version-pinned editor's accessors, without ed_handle, OTA or USB.
editor=firmware/src/editor.c
test "$(git hash-object "$editor")" = 5584a0cd181f7cc49c4f0f40187bfc9c3b19d292 || die "unexpected editor"
mkdir -p build/bridge
sed -n '1,2p;125p;150p;277,292p' "$editor" > build/bridge/bridge-editor.h

# Same flags as web/emu/build.sh, separate translation unit and output.
emcc -O2 -ffp-contract=off -std=gnu99 -w '-DFELUCCA_VERSION="v1.8.4"' \
    -I. -Ibuild/bridge -Ibuild/gen -Ifirmware/src -Ifirmware/hal -Ifirmware/bsp/chip -Ifirmware/bsp/boards/fm1 \
    --no-entry -sSTANDALONE_WASM -sSTACK_SIZE=1048576 -sINITIAL_MEMORY=33554432 -sFILESYSTEM=0 \
    -o build/bridge/combined.wasm "$tools/felucca-bridge.c"

# Keep a closed ABI. Remove the browser's audio buffers, channel MIDI,
# controls, test hooks and NOR access from this variant only.
node --input-type=module - "$tools/felucca-bridge.mjs" > build/bridge/exports.json <<'JS'
import {pathToFileURL} from 'node:url';
const {bridgeExports} = await import(pathToFileURL(process.argv[2]));
console.log(JSON.stringify(bridgeExports.map(name => ({name, export: name, root: true}))));
JS
"$(em-config BINARYEN_ROOT)/bin/wasm-metadce" --all-features build/bridge/combined.wasm \
    --graph-file=build/bridge/exports.json -o build/bridge/felucca-bridge.wasm
sha256sum build/emu/felucca.wasm build/bridge/felucca-bridge.wasm
