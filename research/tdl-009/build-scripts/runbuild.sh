set -eu
export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=$PWD/build/port/zig-link
export RUSTFLAGS="-Ctarget-cpu=cortex-a53 -Lnative=$PWD/build/sdl-arm64/usr/lib/aarch64-linux-gnu --remap-path-prefix=$CARGO_HOME/registry/src=/cargo/registry/src"
(cd build/port; cargo fetch --locked; cargo build --locked --offline --release --target aarch64-unknown-linux-gnu)
