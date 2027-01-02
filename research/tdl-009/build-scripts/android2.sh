set -eu
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android31-clang"
export RUSTFLAGS="-Clink-arg=-Wl,-z,max-page-size=16384 -Cdebuginfo=0"
export CARGO_PROFILE_RELEASE_LTO=off
(cd ndk/eng; cargo build --offline --locked --release --target aarch64-linux-android --bin lockstep)
(cd ndk/port; cargo check --offline --locked --target aarch64-linux-android)
