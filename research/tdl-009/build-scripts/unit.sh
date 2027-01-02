set -eu
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=$PWD/build/port/zig-link
export RUSTFLAGS="-Ctarget-cpu=cortex-a53 -Cdebuginfo=0 -Lnative=$PWD/build/sdl-arm64/usr/lib/aarch64-linux-gnu"
export CARGO_PROFILE_RELEASE_LTO=off CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16
d=target/aarch64-unknown-linux-gnu/release
for sub in eng port; do
 if [[ $sub == eng ]];then opts='-p fm1-eng --lib';else opts='--bin fm1-brick';fi
 (cd build/$sub; cargo test --no-run --message-format=json --locked --offline --release --target aarch64-unknown-linux-gnu $opts) >tmp/$sub.jsonl
 src=$(python3 -c 'import json,sys; print(next(x["executable"] for x in map(json.loads,sys.stdin) if x.get("executable")))' <tmp/$sub.jsonl)
 cp "$src" "build/eng/$d/unit-$sub"
 WALL=240 bash sim.sh unit-$sub --test-threads=1 --nocapture --skip xip_window_mapped_and_refreshed >logs/unit-$sub.log 2>&1
done
