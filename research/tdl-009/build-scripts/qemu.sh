set -eu
mkdir -p bin
curl -fsSL 'https://deb.debian.org/debian/pool/main/q/qemu/qemu-user_10.0.13+ds-0+deb13u1+b1_amd64.deb' -o q.deb
echo 'cefc7dcd60f40603cce1bc5b94e8b931eea34f0e07b7e61fec450ed62e2641ba  q.deb' | sha256sum -c -
dpkg-deb --fsys-tarfile q.deb | tar xf - --strip-components=2 ./usr/bin/qemu-aarch64
curl -fsSL https://deb.debian.org/debian/dists/bookworm/main/binary-arm64/Packages.xz -o pk.xz
python3 sysroot.py
