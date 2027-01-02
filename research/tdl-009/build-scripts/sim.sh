#!/bin/bash
set -eu
ulimit -c 0
ulimit -f 65536
args=()
for f in build/eng/target/aarch64-unknown-linux-gnu/release/{l0fuzz,l0release,l0trace,l0aligned,panel,lockstep,bench,perfdiff,unit-eng,unit-port} build/port/target/aarch64-unknown-linux-gnu/release/fm1-brick;do
 if [[ -f $f ]];then args+=(--ro-bind "$f" /test/${f##*/});fi
done
if [[ -n ${BINS:-} ]]; then args=(); for f in "$BINS"/*; do args+=(--ro-bind "$f" /test/${f##*/}); done; fi
mkdir -p tmp
exec timeout -k 3 "${WALL:-180}" bwrap --die-with-parent --unshare-all --new-session --cap-drop ALL --ro-bind "$PWD/sysroot/lib" /lib --ro-bind "$PWD/sysroot/usr" /usr --dev /dev --proc /proc --tmpfs /tmp --bind "$PWD/tmp" /work --ro-bind "$PWD/corpus" /corpus --ro-bind "$PWD/bin/qemu-aarch64" /qemu "${args[@]}" --chdir /work --clearenv --setenv SDL_VIDEODRIVER dummy --setenv SDL_AUDIODRIVER dummy --setenv SDL_RENDER_DRIVER software --setenv FM1_TEST_SCRIPT "${SCRIPT:-800:down;1200:up;1800:quit}" ${AUTO:+--setenv FM1_AUTOSTART "0"} ${ENGINE:+--setenv FM1_ENGINE "$ENGINE"} ${KEYS:+--setenv FM1_TEST_KEYS "$KEYS"} --setenv ENG_PASSES 1 --setenv ENG_FLUSH_EVERY "${FLUSH:-0}" ${KINDS:+--setenv FM1_L0_KINDS "$KINDS"} --setenv FM1_L0_PERF "${PERF:-0}" /qemu -cpu cortex-a53 /test/"$@"
