#!/usr/bin/env python3
"""Validate a tablet-generated first-boot seed and stage private AP files.

No NetworkManager, systemd or MIDI operations. No automatic import at boot.
"""
import argparse
import configparser
import json
import os
import re
import stat
from pathlib import Path
from ap_config import render

MAX_SEED=1024
SEED_NAME="FM1-LINK-SETUP.json"
FIELDS={"schema","wifi_psk","web_token","channel"}

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError("duplicate seed field")
        result[key]=value
    return result

def validate(data):
    if not isinstance(data,dict) or set(data)!=FIELDS:
        raise ValueError("unexpected seed fields")
    if type(data["schema"]) is not int or data["schema"]!=1:
        raise ValueError("unsupported seed schema")
    for key,length in (("wifi_psk",48),("web_token",64)):
        if not isinstance(data[key],str) or not re.fullmatch("[0-9a-f]{"+str(length)+"}",data[key]):
            raise ValueError("invalid credential format")
        if len(set(data[key]))<8:
            raise ValueError("credential lacks diversity; regenerate on tablet")
    if data["web_token"].startswith(data["wifi_psk"]):
        raise ValueError("credentials must be independently generated")
    if type(data["channel"]) is not int or data["channel"] not in (1,6,11):
        raise ValueError("invalid Wi-Fi channel")
    return dict(data)

def read_seed(path):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,"rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("seed must be a regular file")
        raw=stream.read(MAX_SEED+1)
    if len(raw)>MAX_SEED:raise ValueError("seed too large")
    try:
        data=json.loads(raw.decode("utf-8"),object_pairs_hook=unique_object)
    except (ValueError,UnicodeError):
        raise ValueError("invalid seed JSON") from None
    return validate(data)

def stage(data,directory):
    data=validate(data)
    directory=Path(directory)
    parent=directory.parent.lstat()
    if not stat.S_ISDIR(parent.st_mode) or parent.st_uid!=os.geteuid() or parent.st_mode&0o022:
        raise PermissionError("use a trusted output parent owned by current user")
    profile=render(data["wifi_psk"],"wlan0",data["channel"])
    cfg=configparser.ConfigParser();cfg.read_string(profile)
    files={
        "FM1-LINK.nmconnection":profile.encode("ascii"),
        "ap.uuid":(cfg["connection"]["uuid"]+"\n").encode("ascii"),
        "web-token":(data["web_token"]+"\n").encode("ascii"),
    }
    directory.mkdir(mode=0o700,exist_ok=False)
    created=[]
    try:
        directory.chmod(0o700)
        for name,raw in files.items():
            path=directory/name
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
            created.append(path)
            with os.fdopen(fd,"wb") as stream:
                os.fchmod(stream.fileno(),0o600)
                stream.write(raw);stream.flush();os.fsync(stream.fileno())
    except BaseException:
        for path in reversed(created):path.unlink()
        directory.rmdir()
        raise
    return {"ssid":"FM1-LINK","channel":data["channel"],"staged":True,
            "network_activated":False,"midi_activated":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed",type=Path)
    parser.add_argument("--stage",type=Path,help="new private staging directory")
    args=parser.parse_args()
    try:
        data=read_seed(args.seed)
        report=stage(data,args.stage) if args.stage else {
            "ssid":"FM1-LINK","channel":data["channel"],"staged":False,
            "network_activated":False,"midi_activated":False}
    except (OSError,ValueError):
        parser.exit(1,"Invalid seed or unsafe staging destination; no credentials printed.\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":main()
