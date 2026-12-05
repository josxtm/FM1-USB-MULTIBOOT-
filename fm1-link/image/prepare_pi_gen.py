#!/usr/bin/env python3
"""Prepare a fresh pinned pi-gen checkout for a commissioning image."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from package_source import archive, read_sources

PI_GEN_SHA="4be6bbd0933c900517cb309d4f4f44267d2c2cac"
PACKAGES=("python3","python3-rtmidi","alsa-utils","network-manager","nftables","iproute2")
CONFIG="""IMG_NAME='FM1-LINK-commissioning'
RELEASE='bookworm'
STAGE_LIST='stage0 stage1 stage2'
DEPLOY_COMPRESSION='xz'
ENABLE_SSH=0
DISABLE_FIRST_BOOT_USER_RENAME=0
WPA_COUNTRY='ES'
"""
STAGE_RUN="""#!/bin/bash -e
install -d -m 0755 "$ROOTFS_DIR/usr/local/share/fm1-link"
install -m 0644 files/source.zip "$ROOTFS_DIR/usr/local/share/fm1-link/source.zip"
install -m 0644 files/build-info.json "$ROOTFS_DIR/usr/local/share/fm1-link/build-info.json"
on_chroot <<'CHROOT'
set -eu
getent group fm1link >/dev/null || groupadd --system fm1link
id fm1link >/dev/null 2>&1 || useradd --system --gid fm1link --no-create-home --shell /usr/sbin/nologin fm1link
usermod -a -G audio fm1link
python3 -c 'import rtmidi; assert rtmidi.API_LINUX_ALSA in rtmidi.get_compiled_api()'
python3 - <<'PYTHON'
import zipfile
from pathlib import Path
root=Path('/usr/local/share/fm1-link')
with zipfile.ZipFile(root/'source.zip') as archive:
    assert archive.testzip() is None
    archive.extractall(root)
PYTHON
cd /usr/local/share/fm1-link/fm1-link
python3 -B - <<'PYTHON'
from pathlib import Path
import json
from install_appliance import verify_bundle
import headless_session, recovery, setup_boot, enroll_usb
commit,_=verify_bundle(Path.cwd())
info=json.loads(Path('../build-info.json').read_text())
assert commit==info['fm1_link_commit']
PYTHON
for cmd in nmcli nft ip aconnect systemctl; do command -v "$cmd" >/dev/null; done
dpkg-query -W python3 python3-rtmidi alsa-utils network-manager nftables iproute2 > /usr/local/share/fm1-link/packages.tsv
test "$(dpkg --print-architecture)" = armhf
# No network credentials, no device bindings, no operational services enabled in image.
test ! -e /etc/fm1-link
test ! -e /var/lib/fm1-link
test ! -e /var/lib/fm1-link-setup
test ! -e /var/lib/fm1-link-headless
CHROOT
for unit in fm1-link-setup-ap.service fm1-link-setup-http.service; do
    install -m 0644 "$ROOTFS_DIR/usr/local/share/fm1-link/fm1-link/systemd/setup/$unit" "$ROOTFS_DIR/etc/systemd/system/$unit"
done
install -d -m 0755 "$ROOTFS_DIR/etc/systemd/system/multi-user.target.wants"
ln -s ../fm1-link-setup-http.service "$ROOTFS_DIR/etc/systemd/system/multi-user.target.wants/fm1-link-setup-http.service"
"""

def prepare(checkout, commit, sources, command=None):
    checkout=Path(checkout)
    if command is None:
        command=lambda:subprocess.check_output(["git","-C",str(checkout),"rev-parse","HEAD"],text=True).strip()
    if command()!=PI_GEN_SHA:raise ValueError("unexpected pi-gen revision")
    if not (checkout/"stage2/EXPORT_IMAGE").is_file():raise ValueError("pi-gen Lite stage missing")
    stage=checkout/"stage2/99-fm1-link"
    config=checkout/"config"
    if stage.exists() or config.exists():raise FileExistsError("fresh checkout required")
    blob=archive(commit,sources)
    info={"schema":1,"fm1_link_commit":commit,"pi_gen_commit":PI_GEN_SHA,"architecture":"armhf",
          "target":"Raspberry Pi Zero W ARMv6","distribution":"bookworm","commissioned":False,
          "physical_validation":"not_certified","source_sha256":hashlib.sha256(blob).hexdigest(),
          "package_versions":"resolved at build; see packages.tsv in image",
          "limitations":"Conditional headless AP; requires user-provided credentials and explicit USB enrollment. MIDI worker starts disarmed. Physical boot not certified."}
    stage.mkdir()
    (stage/"files").mkdir()
    (stage/"00-packages").write_text("\n".join(PACKAGES)+"\n")
    (stage/"01-run.sh").write_text(STAGE_RUN)
    (stage/"01-run.sh").chmod(0o755)
    (stage/"files/source.zip").write_bytes(blob)
    (stage/"files/build-info.json").write_text(json.dumps(info,indent=2)+"\n")
    config.write_text(CONFIG)
    return info

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pi-gen",type=Path,required=True)
    parser.add_argument("--commit",required=True)
    args=parser.parse_args()
    print(json.dumps(prepare(args.pi_gen,args.commit,read_sources(args.commit)),indent=2))

if __name__=="__main__":main()
