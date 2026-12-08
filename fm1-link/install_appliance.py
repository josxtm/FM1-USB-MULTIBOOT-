#!/usr/bin/env python3
"""Commission a fresh, dedicated Zero W SD. Default: read-only preflight."""
import argparse
import configparser
import grp
import hashlib
import json
import os
import platform
import pwd
import re
import secrets
import shutil
import stat
import subprocess
from pathlib import Path
from ap_config import render
from profile_store import normalize_profile
from usb_router import validate_config

# Fixed destinations only; never install unlisted content as root.
UNITS=("fm1-link-appliance.target","fm1-link-ap.service","fm1-link-midi.service","fm1-link-http.service")
CODE=("README.md","router.py","usb_router.py","midi_engine.py","steppa_profile.py","alsa_bridge.py","control.py",
      "recovery.py","web_gateway.py","profile_store.py","ap_config.py","install_appliance.py","enroll_usb.py",
    "enrollment/index.html","enrollment/app.js","enrollment/style.css",
    "commission_seed.py","enrollment/prepare_sd.html","setup_boot.py","headless_session.py",
    "systemd/setup/fm1-link-setup-ap.service","systemd/setup/fm1-link-setup-http.service",
      "routes.example.json","bindings.example.json","profile.example.json",
      "profiles/shrub-163-dual.example.json","profiles/steppa-normal.example.json",
      "profiles/steppa-jam-diagnostic.example.json","web/index.html","web/style.css","web/app.js",
      "network/fm1-link.nft","network/ap_lifecycle.py")
SOURCE=set(CODE)|{"systemd/system/"+u for u in UNITS}
NM="/etc/NetworkManager/system-connections/FM1-LINK.nmconnection"

def regular(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("not a regular file: "+str(path))
    return path.read_bytes()

def verify_bundle(root):
    root=Path(root)
    manifest=json.loads(regular(root/"MANIFEST.json"))
    if (manifest.get("schema")!=1 or manifest.get("type")!="experimental-source-bundle"
        or not re.fullmatch(r"[a-f0-9]{40}",manifest.get("commit",""))
        or manifest.get("sd_image") is not False):
        raise ValueError("invalid bundle manifest")
    hashes=manifest.get("files")
    if not isinstance(hashes,dict) or set(hashes)!=SOURCE:
        raise ValueError("unexpected source set")
    data={}
    for name in sorted(SOURCE):
        path=root/name
        # Reject symlinks in intermediate directories as well as file itself.
        for parent in path.parents:
            if parent==root:break
            if not stat.S_ISDIR(parent.lstat().st_mode):raise ValueError("unsafe source directory")
        data[name]=regular(path)
        if hashlib.sha256(data[name]).hexdigest()!=hashes[name]:
            raise ValueError("hash mismatch: "+name)
    return manifest["commit"],data

def build_plan(data,bindings,profile,uid,gid,channel=6):
    bindings=validate_config(bindings)
    profile=normalize_profile(profile)
    if profile["master"]!="internal":raise ValueError("appliance recovery requires internal master")
    if any("REPLACE" in v["port"].upper() for v in bindings.values()):
        raise ValueError("enrol actual USB bindings first")
    if set(data)!=SOURCE:raise ValueError("invalid source set")
    psk=secrets.token_urlsafe(24)
    token=secrets.token_urlsafe(32)
    nm=render(psk,"wlan0",channel)
    cfg=configparser.ConfigParser();cfg.read_string(nm)
    enc=lambda value:(json.dumps(value,indent=2)+"\n").encode()
    files={"/opt/fm1-link/"+name:(data[name],0o644,0,0) for name in CODE}
    files.update({"/etc/systemd/system/"+u:(data["systemd/system/"+u],0o644,0,0) for u in UNITS})
    files.update({
        NM:(nm.encode(),0o600,0,0),
        "/etc/fm1-link/ap.uuid":((cfg["connection"]["uuid"]+"\n").encode(),0o600,0,0),
        "/var/lib/fm1-link/bindings.json":(enc(bindings),0o600,uid,gid),
        "/var/lib/fm1-link/profile.json":(enc(profile),0o600,uid,gid),
        "/var/lib/fm1-link/web-token":((token+"\n").encode(),0o600,uid,gid),
    })
    dirs={"/opt/fm1-link":(0o755,0,0),"/etc/fm1-link":(0o700,0,0),
          "/var/lib/fm1-link":(0o700,uid,gid),"/var/lib/fm1-link/drafts":(0o700,uid,gid)}
    for name in CODE:
        parent=Path("/opt/fm1-link/"+name).parent
        while str(parent)!="/opt/fm1-link":
            dirs[str(parent)]=(0o755,0,0);parent=parent.parent
    return dirs,files

def preflight(root,dirs,files):
    root=Path(root)
    # Destination parents outside owned directories must already exist and be directories.
    for name in (*dirs,*files):
        path=root/name.lstrip("/")
        if os.path.lexists(path):raise FileExistsError("refusing existing "+name)
        parent=Path(name).parent
        while str(parent)!="/":
            if str(parent) not in dirs:
                p=root/str(parent).lstrip("/")
                if not stat.S_ISDIR(p.lstat().st_mode):raise ValueError("unsafe destination parent: "+str(parent))
            parent=parent.parent

def apply(root,dirs,files,owner=os.chown):
    root=Path(root)
    preflight(root,dirs,files)
    created_dirs=[];created_files=[]
    try:
        for name,(mode,uid,gid) in sorted(dirs.items(),key=lambda x:(x[0].count("/"),x[0])):
            path=root/name.lstrip("/")
            path.mkdir(mode=mode)
            created_dirs.append(path)
            # Keep directories installer-owned until every file is written.
            path.chmod(mode)
        for name,(data,mode,uid,gid) in sorted(files.items()):
            path=root/name.lstrip("/")
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
            created_files.append(path)
            with os.fdopen(fd,"wb") as stream:
                stream.write(data);stream.flush();os.fsync(stream.fileno())
                os.fchmod(stream.fileno(),mode)
            owner(path,uid,gid)
        # Hand over private directories last, deepest first. The enclosing
        # root-owned 0700 directory prevents early service-user access.
        for name,(mode,uid,gid) in sorted(dirs.items(),key=lambda x:x[0].count('/'),reverse=True):
            owner(root/name.lstrip('/'),uid,gid)
    except BaseException:
        # Only remove files/directories created by this invocation; never recurse.
        for path in reversed(created_files):path.unlink()
        for path in reversed(created_dirs):path.rmdir()
        raise

def check_host():
    if any(os.path.lexists(p) for p in ('/var/lib/fm1-link-setup','/var/lib/fm1-link-headless','/etc/NetworkManager/system-connections/FM1-LINK-setup.nmconnection')):
        raise RuntimeError('existing headless commissioning state; use a separate dedicated SD')
    if platform.machine()!="armv6l":raise RuntimeError("expected original Zero W armv6l")
    model=Path("/proc/device-tree/model").read_bytes().rstrip(b"\0").decode()
    if not model.startswith("Raspberry Pi Zero W"):raise RuntimeError("unexpected Pi model")
    if not Path("/dev/snd/seq").exists():raise RuntimeError("ALSA sequencer unavailable")
    for cmd in ("nmcli","nft","ip","aconnect","systemctl"):
        if not shutil.which(cmd):raise RuntimeError("missing dependency: "+cmd)
    import rtmidi
    if rtmidi.API_LINUX_ALSA not in rtmidi.get_compiled_api():
        raise RuntimeError("RtMidi ALSA unavailable")
    account=pwd.getpwnam("fm1link");group=grp.getgrnam("fm1link")
    if account.pw_uid==0 or account.pw_gid!=group.gr_gid:raise RuntimeError("invalid service account")
    grp.getgrnam("audio")
    if account.pw_shell not in ("/usr/sbin/nologin","/sbin/nologin","/bin/false"):
        raise RuntimeError("use a non-login service account")
    return account.pw_uid,group.gr_gid

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bindings",type=Path,required=True)
    p.add_argument("--profile",type=Path,required=True)
    p.add_argument("--channel",type=int,choices=(1,6,11),default=6)
    p.add_argument("--install",action="store_true")
    p.add_argument("--dedicated-sd",action="store_true")
    args=p.parse_args()
    if args.install and (os.geteuid()!=0 or not args.dedicated_sd):
        p.error("installation requires root and explicit --dedicated-sd")
    commit,data=verify_bundle(Path(__file__).resolve().parent)
    uid,gid=check_host()
    dirs,files=build_plan(data,json.loads(regular(args.bindings)),json.loads(regular(args.profile)),uid,gid,args.channel)
    preflight("/",dirs,files)
    print(json.dumps({"commit":commit,"mode":"install" if args.install else "preflight",
                      "directories":sorted(dirs),"files":sorted(files),"services_started":False},indent=2))
    if args.install:
        apply("/",dirs,files)
        print("Files installed. No network activation, no daemon-reload, no service enable/start.")
        print("Follow commissioning guide from local console. Credentials remain private on disk.")

if __name__=="__main__":main()
