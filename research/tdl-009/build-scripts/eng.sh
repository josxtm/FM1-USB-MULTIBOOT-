set -eu
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=$PWD/build/port/zig-link
export RUSTFLAGS="-Ctarget-cpu=cortex-a53 -Cdebuginfo=0"
export CARGO_PROFILE_RELEASE_LTO=off
cd build/eng
cargo build --locked --release --target aarch64-unknown-linux-gnu -p fm1-eng --bin lockstep --bin bench --bin l0fuzz --bin perfdiff
