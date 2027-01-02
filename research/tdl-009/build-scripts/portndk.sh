set -eu
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android31-clang"
export RUSTFLAGS="-Clink-arg=-Wl,-z,max-page-size=16384 -Cdebuginfo=0 -Lnative=$PWD/ndk/sdl"
export CARGO_PROFILE_RELEASE_LTO=off CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16
cd ndk/port
cargo build --offline --locked --release --target aarch64-linux-android
