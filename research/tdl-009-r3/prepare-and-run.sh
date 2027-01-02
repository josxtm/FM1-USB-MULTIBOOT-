#!/bin/bash
# INERT CANDIDATE. Do not execute/publish to workflows before explicit profile admission.
set -euo pipefail
: "${ADMISSION_COMMENT:?explicit new admission required}"; [[ "$ADMISSION_COMMENT" =~ ^[0-9]+$ ]]
: "${GITHUB_RUN_ID:?}"; test "${GITHUB_REPOSITORY:?}" = josxtm/FM1-USB-MULTIBOOT-
test "${GITHUB_RUN_ATTEMPT:?}" = 1; test "$(uname -m)" = aarch64; test "$(id -u)" != 0; test "$(ps -p 1 -o comm=)" = systemd; test -f /sys/fs/cgroup/cgroup.controllers
# Approval pin is injected only after explicit authorization. Require one public fresh run of isolated branch.
test "${GITHUB_REF:?}" = refs/heads/test/tdl-009-r3-arm64; test "${GITHUB_EVENT_NAME:?}" = push; test "${GITHUB_ACTOR_ID:?}" = 365654905; test "${GITHUB_SHA:?}" != d552dd1cbc06584c7e3e7e0bb95d1ab0b1759a19
python3 - <<'PY'
import json,os,urllib.request
u='https://api.github.com/repos/josxtm/FM1-USB-MULTIBOOT-'
with urllib.request.urlopen(u,timeout=15) as f:d=json.load(f)
assert d['private'] is False and d['visibility']=='public'
with urllib.request.urlopen(u+'/issues/comments/'+os.environ['ADMISSION_COMMENT'],timeout=15) as f:a=json.load(f)
assert a['user']['id']==365654905 and a['issue_url']==u+'/issues/289' and 'TDL-009-R3-ARM64-ADMITTED' in a['body']
e=json.load(open(os.environ['GITHUB_EVENT_PATH']));assert e['after']==os.environ['GITHUB_SHA'] and not e.get('forced') and not e.get('deleted') and e['ref']==os.environ['GITHUB_REF']
with urllib.request.urlopen(u+'/compare/'+e['before']+'...'+e['after'],timeout=15) as f:c=json.load(f)
assert c['ahead_by']==1 and c['status']=='ahead' and len(c['files'])==1 and c['files'][0]['status']=='added' and c['files'][0]['filename']=='.github/workflows/tdl-009-r3-arm64.yml'
# marker is not a substitute for the owner's explicit approval; only custodian sets confirmed comment.
PY
root=$(sudo mktemp -d /run/tdl-r3.XXXXXX); unit="tdl-r3-${GITHUB_RUN_ID}.service"; src=$(mktemp -d); mounted=0
cleanup(){ sudo systemctl stop "$unit" >/dev/null 2>&1 || true; if test "$mounted" = 1; then sudo umount "$root"; fi; sudo rmdir "$root"; rm -rf "$src"; }
trap cleanup EXIT
sudo mount -t tmpfs -o size=134217728,nr_inodes=1024,nosuid,nodev,mode=0755 tmpfs "$root"; mounted=1
sudo install -d -m 0755 "$root/inputs" "$root/code"; sudo install -d -o nobody -g nogroup -m 0700 "$root/work"
# Staging is compiled from exact PUBLIC source, not a transfer of the private R2 ELF.
# Runtime after staging has no network. Compile is a necessary new build, not a re-run of old tests.
sudo apt-get update -qq; sudo apt-get install -y --no-install-recommends bubblewrap
/usr/bin/bwrap --version; dpkg-query -W bubblewrap libc6 libgcc-s1
cd "$src"; mkdir rust; cd rust
fetch(){ curl -fsSL --proto '=https' --proto-redir '=https' --max-time 100 --max-filesize "$3" "$1" -o "$2"; printf '%s  %s\n' "$4" "$2"|sha256sum -c -; }
fetch https://static.rust-lang.org/dist/2026-12-24/rustc-1.101.0-aarch64-unknown-linux-gnu.tar.xz rustc.tar.xz 250000000 accc191a7172350b5e14938f3469e56eabd61be07633546dbd7d8191d226a16a
fetch https://static.rust-lang.org/dist/2026-12-24/cargo-1.101.0-aarch64-unknown-linux-gnu.tar.xz cargo.tar.xz 80000000 4fcfeadf7d1bf075a53fc34f2aa9bbecb8e31eb67b94703238b7c74ce6583dd8
fetch https://static.rust-lang.org/dist/2026-12-24/rust-std-1.101.0-aarch64-unknown-linux-gnu.tar.xz std.tar.xz 100000000 dab6c2ead08407a4c2ab2b28939811caa30d52d5119ef514f38cbef621748926
for f in *.tar.xz; do tar -xJf "$f"; done
for d in rustc-*/ cargo-*/ rust-std-*/; do sh "$d/install.sh" --prefix="$src/toolchain" --disable-ldconfig >/dev/null; done
export PATH="$src/toolchain/bin:$PATH" CARGO_HOME="$src/cargo" RUSTC="$src/toolchain/bin/rustc"; rustc --version; cargo --version; gcc --version | head -1
cd "$src"
fetch_pin(){ git init -q "$2"; git -C "$2" fetch -q --depth 1 "https://github.com/$1" "$3"; git -C "$2" checkout -q --detach FETCH_HEAD; test "$(git -C "$2" rev-parse HEAD)" = "$3"; }
fetch_pin noerdk/fm1-brick brick 88614f9d30561dc1f02aac48f57cbe15934163e0
fetch_pin joakimeriksson/fm1-emu upstream 59842cab93571ad73a763165e5e730c0c946f928
cp -a brick/engine/fm1-eng eng; (cd eng; sh tools/vendor.sh ../upstream 59842ca)
ref=https://raw.githubusercontent.com/josxtm/FM1-USB-MULTIBOOT-/d552dd1cbc06584c7e3e7e0bb95d1ab0b1759a19/research/tdl-009-r2/src
fetch "$ref/l0r2.rs" eng/crates/fm1-eng/src/bin/l0r2.rs 40000 4aefc2553276f9aee5609d568cc8e4e1873a4491fc4eb54ef0fbc41ffe4e3e8f
fetch "$ref/tdl_r2_budget.rs" eng/crates/fm1-eng/src/tdl_r2_budget.rs 20000 4f8faee8a9f8a515a496fac5794ebafd300a26e42fce91840603b110b02bcf2d
fetch "$ref/tdl_release_probe.rs" eng/crates/fm1-eng/src/bin/tdl_release_probe.rs 20000 5681165909d744b641bb23aac3cfd493bbbe3787cc7f646fbe7581bad93ea3a1
fetch "$ref/validate_l0r2.py" validate_l0r2.py 20000 3183d39b76633c6afeebf00dbdccb5f661566f798b1e935c18fbd9f4c7e87605
( cd eng; cargo fetch --locked; export RUSTFLAGS='-Ctarget-cpu=cortex-a53 -Cdebuginfo=0 -Clink-arg=-fuse-ld=bfd' CARGO_PROFILE_RELEASE_LTO=off CARGO_PROFILE_RELEASE_CODEGEN_UNITS=16; cargo build --offline --locked --release --target aarch64-unknown-linux-gnu -p fm1-eng --bin l0r2 --bin tdl_release_probe )
for name in l0r2 tdl_release_probe;do p="eng/target/aarch64-unknown-linux-gnu/release/$name"; readelf -hW "$p"|grep -q AArch64; readelf -lW "$p"|grep -q 'ld-linux-aarch64.so.1'; readelf -lW "$p" | grep -E "LOAD|GNU_STACK"; if readelf -lW "$p" | grep -E "(LOAD|GNU_STACK) +.*RWE"; then exit 1; fi; sha256sum "$p"; sudo install -m 0555 "$p" "$root/inputs/$name"; done
fetch https://github.com/MichaelAPerry/ASTRA-FM-1/releases/download/v0.1/astra-0.1.fwsc astra-0.1.fwsc 612218 13ac51b0051d66f30a17670511d5477eeff9dcfa80ef6ab9f97126cd10004613
fetch https://github.com/davidamomusic/fm-kick/releases/download/v0.5.1/fm-kick-0.5.1.fwsc fm-kick-0.5.1.fwsc 614938 bae8ab53fe6c4b94a083a2ecd8f81c34df473695566d64401206f9d5f9f6ebf4
test "$(stat -c %s astra-0.1.fwsc)" = 612218; test "$(stat -c %s fm-kick-0.5.1.fwsc)" = 614938
sudo install -m 0444 astra-0.1.fwsc fm-kick-0.5.1.fwsc "$root/inputs/"
# worker/preflight must be fetched from pinned approved script revision by calling workflow.
for p in worker.py preflight.py; do sudo install -m 0444 "${TDL_CANDIDATE_DIR:?}/$p" "$root/code/"; done
sudo install -m 0444 validate_l0r2.py "$root/code/"
sudo chmod 0555 "$root/inputs" "$root/code"; pin_before=$(sudo sha256sum "$root/inputs/"* "$root/code/"*)
rc=0; timeout -k 5 485 sudo systemd-run --unit="$unit" --wait --pipe --collect --service-type=exec --property=User=nobody --property=Group=nogroup --property=NoNewPrivileges=yes --property=ProtectSystem=strict --property=ProtectHome=yes --property=PrivateDevices=yes --property=PrivateNetwork=yes --property=ProtectControlGroups=yes --property="ReadWritePaths=$root/work" --property=CPUQuota=100% --property=MemoryMax=1G --property=MemorySwapMax=0 --property=TasksMax=64 --property='TemporaryFileSystem=/tmp:rw,size=8388608,nr_inodes=128,mode=1777' --property=RuntimeMaxSec=480s --property=TimeoutStopSec=3s --property=KillMode=control-group /usr/bin/python3 -I -S "$root/code/worker.py" "$root" || rc=$?
test "$pin_before" = "$(sudo sha256sum "$root/inputs/"* "$root/code/"*)"; sudo systemctl stop "$unit" >/dev/null 2>&1 || true
if test -e "/sys/fs/cgroup/system.slice/$unit/cgroup.events"; then grep -qx 'populated 0' "/sys/fs/cgroup/system.slice/$unit/cgroup.events"; fi
# Explicit bounded return. Only synthetic/public diagnostic logs; never firmware or executables.
sudo python3 - "$root" "$rc" "$GITHUB_RUN_ID" "$GITHUB_SHA" <<'PY'
import base64,hashlib,json,os,pathlib,stat,sys,zipfile,io
root=pathlib.Path(sys.argv[1]);files={};rc=int(sys.argv[2]);allow={'neutral.log','release.log','l0.log','l0-exit.json','validation.json'}
for p in (root/'work').iterdir():
 if p.name not in allow:raise SystemExit('unexpected output')
 st=p.lstat();assert stat.S_ISREG(st.st_mode) and not p.is_symlink() and st.st_size<=2*1024*1024;files[p.name]=p.read_bytes()
manifest={'run_id':sys.argv[3],'commit':sys.argv[4],'attempt':1,'request_sha256':'e6b818987da34c6d15c06f9743793e1c397d389de5b6bf9eba55181267aa5a12','exit_code':rc,'runner':'ARM64 native','bins':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'inputs').iterdir() if p.name in ('l0r2','tdl_release_probe')}}
files['receipt.json']=json.dumps(manifest,sort_keys=True,separators=(',',':')).encode();files['SHA256SUMS']=''.join(hashlib.sha256(b).hexdigest()+'  '+n+'\n' for n,b in sorted(files.items())).encode()
buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
 for n,b in files.items():z.writestr(n,b)
raw=buf.getvalue();assert len(raw)<=262144
with zipfile.ZipFile(io.BytesIO(raw)) as z:assert z.testzip() is None
print('TDL_RETURN',len(raw),hashlib.sha256(raw).hexdigest());b64=base64.b64encode(raw).decode()
for i in range(0,len(b64),512):print('TDL_RETURN_CHUNK',i//512,b64[i:i+512])
PY
exit "$rc"
