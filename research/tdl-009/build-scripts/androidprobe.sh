set -eu
mkdir -p ndk/{eng,port}
cp -R build/eng/{Cargo.*,crates,vendor} ndk/eng
cp -R build/port/{Cargo.*,eng,src} ndk/port
ln -s ../build/core ndk/core
ln -s ../core ndk/port/core
for f in sys mem engine prof; do
  sed -i 's/target_os = "linux"/any(target_os = "linux", target_os = "android")/g' ndk/eng/crates/fm1-eng/src/$f.rs
done
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android31-clang"
(cd ndk/eng; cargo check --offline --locked --target aarch64-linux-android --bin lockstep)
