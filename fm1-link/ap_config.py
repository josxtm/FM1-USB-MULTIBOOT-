#!/usr/bin/env python3
"""Generate a private NetworkManager AP profile; never activate or modify network."""
import argparse
import os
import re
import secrets
import uuid
from pathlib import Path

SSID="FM1-LINK"
ADDRESS="10.42.17.1"
PREFIX=24
PORT=8080

def render(psk, interface="wlan0", channel=6, uid=None):
    if not re.fullmatch(r"[A-Za-z0-9_-]{20,63}",psk):
        raise ValueError("use a 20–63 character URL-safe Wi-Fi passphrase")
    if not re.fullmatch(r"wlan[0-9]{1,3}",interface):
        raise ValueError("expected wlan interface")
    if type(channel) is not int or channel not in (1,6,11):
        raise ValueError("choose 2.4 GHz channel 1, 6 or 11")
    uid=str(uuid.UUID(uid)) if uid is not None else str(uuid.uuid4())
    return f"""[connection]
id=FM1-LINK
uuid={uid}
type=wifi
interface-name={interface}
autoconnect=false

[wifi]
mode=ap
ssid={SSID}
band=bg
channel={channel}

[wifi-security]
key-mgmt=wpa-psk
proto=rsn;
psk={psk}

[ipv4]
method=shared
address1={ADDRESS}/{PREFIX}
never-default=true

[ipv6]
method=disabled
"""

def generate(directory, interface="wlan0", channel=6):
    directory=Path(directory)
    directory.mkdir(mode=0o700,parents=False,exist_ok=False)
    psk=secrets.token_urlsafe(24)
    token=secrets.token_urlsafe(32)
    files={"FM1-LINK.nmconnection":render(psk,interface,channel),
           "web-token":token+"\n"}
    for name,value in files.items():
        fd=os.open(directory/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"w",encoding="ascii") as f:
            f.write(value)
    return directory

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path,help="new private output directory")
    parser.add_argument("--interface",default="wlan0")
    parser.add_argument("--channel",type=int,choices=(1,6,11),default=6)
    args=parser.parse_args()
    generate(args.directory,args.interface,args.channel)
    print(f"Generated private configuration only. SSID {SSID}; http://{ADDRESS}:{PORT}.")
    print("Inspect local files for passwords; do not publish them. No network changes made.")

if __name__=="__main__":
    main()
