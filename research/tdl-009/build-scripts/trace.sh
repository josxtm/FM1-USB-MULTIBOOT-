set -eu
d=build/eng/crates/fm1-eng/src/bin
sed '/let (mut ra, mut rb) =/a\        if label == "DecBr" {eprintln!("trace pc={pc:#x} requested={n} interp={ra:?}/{:#x} engine={rb:?}/{:#x} equal_registers={}",ca.pc,cb.pc,ca.regs==cb.regs);}' "$d/l0release.rs" >"$d/l0trace.rs"
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=$PWD/build/port/zig-link
export RUSTFLAGS="-Ctarget-cpu=cortex-a53 -Cdebuginfo=0"
export CARGO_PROFILE_RELEASE_LTO=off
(cd build/eng; cargo build --offline --locked --release --target aarch64-unknown-linux-gnu -p fm1-eng --bin l0trace)
for mode in 0 1; do
 PERF=$mode KINDS=DecBr WALL=180 bash sim.sh l0trace 2 0 /corpus/astra-0.1.fwsc /corpus/fm-kick-0.5.1.fwsc >logs/trace-$mode.log 2>&1
 echo $? >logs/trace-$mode.exit
done
