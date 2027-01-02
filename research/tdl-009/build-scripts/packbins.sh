set -eu
d=out/executables
strip="$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip"
: >logs/build-sums.txt
for f in build/port/target/aarch64-unknown-linux-gnu/release/fm1-brick build/eng/target/aarch64-unknown-linux-gnu/release/{l0fuzz,l0release,lockstep,bench,perfdiff,panel} ndk/sdl/libSDL2.so ndk/eng/target/aarch64-linux-android/release/lockstep ndk/port/target/aarch64-linux-android/release/fm1-brick bin/mit-read;do
 case "$f" in
   ndk/*) to=$d/android-arm64;;
   bin/*) to=$d/linux-x86_64;;
   *) to=$d/linux-arm64;;
 esac
 sha256sum "$f" >>logs/build-sums.txt
 if [[ "$f" = *fm1-brick ]];then cp "$f" "$to/";else "$strip" --strip-debug -o "$to/${f##*/}" "$f";fi
done
python3 -B code/check_elf.py "$d"/{linux,android}-arm64/* >logs/elf.log
