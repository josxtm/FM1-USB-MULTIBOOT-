set -eu
mkdir -p build/{core,port/src,port/eng,sdl-arm64}
git -C upstream archive 80943d6 | tar -xf - -C build/core
(cd build/core && patch -p2 < ../../brick/engine/core-vs-upstream-80943d6.patch)
cp -R brick/engine/fm1-eng build/eng
(cd build/eng && sh tools/vendor.sh ../../upstream 59842ca)
p=brick/engine/port
cp "$p"/{Cargo.toml,Cargo.lock,build.sh,zig-link,zig-link-gen} build/port/
cp "$p"/eng-Cargo.toml build/port/eng/Cargo.toml
cp "$p"/{main.rs,smooth.rs} build/port/src/
cp -R "$p"/font build/port/src/
ln -s ../core build/port/core
curl -fsSL 'https://deb.debian.org/debian/pool/main/libs/libsdl2/libsdl2-2.0-0_2.26.5+dfsg-1_arm64.deb' -o sdl.deb
echo '7d875b119108a240015e7739c7a0de402616975281bcd8169cb434326fa93a66  sdl.deb' | sha256sum -c -
dpkg-deb -x sdl.deb build/sdl-arm64
ln -s libSDL2-2.0.so.0 build/sdl-arm64/usr/lib/aarch64-linux-gnu/libSDL2.so
