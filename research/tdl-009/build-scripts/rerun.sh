set -eu
d=build/eng/crates/fm1-eng/src/bin
sed '/println!("engine: {} blocks, io/a\    eng.release(\&mut sb);' "$d/l0fuzz.rs" >"$d/l0release.rs"
diff -u "$d/l0fuzz.rs" "$d/l0release.rs" >logs/l0.patch || test $? = 1
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=$PWD/build/port/zig-link
export RUSTFLAGS="-Ctarget-cpu=cortex-a53 -Cdebuginfo=0"
export CARGO_PROFILE_RELEASE_LTO=off
(cd build/eng; cargo build --offline --locked --release --target aarch64-unknown-linux-gnu -p fm1-eng --bin l0release)
KINDS=BitExt,BitIns,BlockMove,DecBr,StWSp WALL=300 bash sim.sh l0release 2 120 /corpus/astra-0.1.fwsc /corpus/fm-kick-0.5.1.fwsc >logs/l0-retest.log 2>&1
echo $? >logs/l0-retest.exit
WALL=1100 bash sim.sh l0release 1 200 /corpus/astra-0.1.fwsc /corpus/fm-kick-0.5.1.fwsc >logs/l0-full.log 2>&1
echo $? >logs/l0-full.exit
