#!/usr/bin/env python3
"""Dedicated commissioning AP. No firmware or MIDI operations.

The root-owned state survives reboots. A new seed cannot replace it.
"""
import argparse
import configparser
import fcntl
import hmac
import os
import platform
import pwd
import re
import signal
import socket
import threading
import stat
import tempfile
import uuid
from pathlib import Path
from commission_seed import read_seed,stage,SEED_NAME
from network import ap_lifecycle as ap

ROOT=Path("/usr/local/share/fm1-link/fm1-link")
BOOT=Path("/boot/firmware")
STATE=Path("/var/lib/fm1-link-setup")
NM=Path("/etc/NetworkManager/system-connections/FM1-LINK-setup.nmconnection")
LOCK=Path("/run/lock/fm1-link-setup.lock")

def syncdir(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def private_read(path,uid,limit=4096):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,"rb") as f:
        info=os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid!=uid or info.st_mode&0o077:
            raise PermissionError("unsafe setup state")
        raw=f.read(limit+1)
    if len(raw)>limit:raise ValueError("state too large")
    return raw

def load_state(state,uid,root_uid=0):
    info=state.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid!=root_uid or info.st_mode&0o027:
        raise PermissionError("unsafe setup directory")
    profile=private_read(state/"FM1-LINK.nmconnection",root_uid)
    ident=str(uuid.UUID(private_read(state/"ap.uuid",root_uid).decode().strip()))
    token=private_read(state/"web-token",uid).decode().strip()
    cfg=configparser.ConfigParser();cfg.read_string(profile.decode("ascii"))
    if cfg["connection"]["uuid"]!=ident or not re.fullmatch("[0-9a-f]{64}",token):
        raise ValueError("invalid setup state")
    return profile,ident,token,cfg

def import_seed(seed,state,uid,gid,owner=os.chown,root_uid=0):
    seed=Path(seed);state=Path(state)
    if os.path.lexists(state):
        profile,ident,token,cfg=load_state(state,uid,root_uid)
        if os.path.lexists(seed):
            data=read_seed(seed)
            if not (hmac.compare_digest(data["wifi_psk"],cfg["wifi-security"]["psk"])
                    and hmac.compare_digest(data["web_token"],token)
                    and str(data["channel"])==cfg["wifi"]["channel"]):
                raise ValueError("different seed refused; existing setup preserved")
        else:return profile,ident
    else:
        data=read_seed(seed)
        with tempfile.TemporaryDirectory(prefix=".fm1-link-setup-",dir=state.parent) as tmp:
            pending=Path(tmp)/"pending"
            stage(data,pending)
            owner(pending/"web-token",uid,gid)
            owner(pending,root_uid,gid);pending.chmod(0o750)
            syncdir(pending)
            # All invocations on the dedicated image are serialized by LOCK.
            if os.path.lexists(state):raise FileExistsError("setup exists")
            pending.rename(state);syncdir(state.parent)
        profile,ident,_,_=load_state(state,uid,root_uid)
    # State is durable first. Removing FAT file is not secure erasure.
    seed.unlink();syncdir(seed.parent)
    return profile,ident

def install_profile(path,profile,root_uid=0):
    if os.path.lexists(path):
        if not hmac.compare_digest(private_read(path,root_uid),profile):
            raise ValueError("existing NetworkManager file differs")
        return
    # Persist a complete file before exposing the final name. No overwrite.
    fd,name=tempfile.mkstemp(prefix=".fm1-link-profile-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            os.fchmod(stream.fileno(),0o600)
            stream.write(profile);stream.flush();os.fsync(stream.fileno())
        os.link(name,path,follow_symlinks=False)
        syncdir(path.parent)
    finally:
        os.unlink(name)

def check_host():
    if os.geteuid()!=0 or platform.machine()!="armv6l":
        raise RuntimeError("root on original Zero W required")
    if not Path("/proc/device-tree/model").read_bytes().startswith(b"Raspberry Pi Zero W"):
        raise RuntimeError("wrong hardware")
    if not os.path.ismount(BOOT):
        raise RuntimeError("boot partition not mounted")
    if any(os.path.lexists(p) for p in ("/etc/fm1-link","/opt/fm1-link","/var/lib/fm1-link")):
        raise RuntimeError("operational installation exists")
    account=pwd.getpwnam("fm1link")
    if account.pw_uid==0:raise RuntimeError("invalid service account")
    return account

def notify_ready():
    address=os.environ.get("NOTIFY_SOCKET")
    if not address:raise RuntimeError("systemd notify socket required")
    if address.startswith("@"):address="\0"+address[1:]
    with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as sock:
        sock.settimeout(2)
        sock.sendto(b"READY=1",address)

def supervise_guard(ident,expected,stop,command=ap.probe,contain_command=ap.run,notify=notify_ready):
    """No automatic repair/restart of a changed firewall."""
    try:
        if not stop.is_set():
            ap.verify_guard(command,ident,expected)
            notify()
            while not stop.wait(2):
                ap.verify_guard(command,ident,expected)
    except Exception:
        # Keep changed rules intact; never delete someone else's firewall.
        ap.contain(contain_command,ident)
        raise
    else:
        ap.locked("down",contain_command,ident)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("up","down","supervise"))
    args=parser.parse_args()
    try:
        account=check_host()
        fd=os.open(LOCK,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if args.action in ("up","supervise"):
                profile,ident=import_seed(BOOT/SEED_NAME,STATE,account.pw_uid,account.pw_gid)
                install_profile(NM,profile)
                # Refuse any other active WLAN or guard before loading profile.
                if ap.active_uuid(ap.run) is not None or ap.table_exists(ap.run):
                    raise RuntimeError("network already in use")
                ap.run("nmcli","connection","load",str(NM))
                if args.action=="supervise":
                    stop=threading.Event()
                    def on_stop(*_):stop.set()
                    signal.signal(signal.SIGTERM,on_stop)
                    signal.signal(signal.SIGINT,on_stop)
                    expected=ap.locked("up",ap.run,ident,rules=str(ROOT/"network/fm1-link.nft"),capture=True)
                    supervise_guard(ident,expected,stop)
                else:
                    ap.locked("up",ap.run,ident,rules=str(ROOT/"network/fm1-link.nft"))
            else:
                _,ident,_,_=load_state(STATE,account.pw_uid)
                ap.locked("down",ap.run,ident)
        finally:os.close(fd)
    except Exception:
        parser.exit(1,"Commissioning AP operation refused or failed; inspect local state. No credentials printed.\n")
    print("Commissioning AP "+args.action+" completed; MIDI not started.")

if __name__=="__main__":main()
