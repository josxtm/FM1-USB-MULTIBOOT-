"""Private acquisition worker. Never use a public CI runner or embed credentials."""
import argparse
import hashlib
import json
import os
import tempfile
import urllib.request
from urllib.parse import urlparse
from pathlib import Path
from firmware_intelligence import rank, safe_dir, sha_file, HEX, https, plan

MAX_BYTES = 64 * 1024 * 1024
TIMEOUT = 30

def allowed(url, hosts):
    if not https(url):
        return False
    p = urlparse(url)
    return p.hostname in hosts and p.port in (None,443)

class RedirectGuard(urllib.request.HTTPRedirectHandler):
    def __init__(self, hosts):
        self.hosts = hosts
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl,self.hosts):
            raise ValueError("BLOCKED_REDIRECT")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def acquire(row, root, hosts, opener=None):
    """Only for approved upstream hosts and independently verified manifests."""
    if (row.get("rights_verified") is not True or not row.get("license")
            or not isinstance(row.get("sha256"),str) or not HEX.fullmatch(row["sha256"])
            or type(row.get("size")) is not int or not 0 < row["size"] <= MAX_BYTES
            or not allowed(row.get("upstream_url",""),hosts)):
        return "BLOCKED_METADATA"
    root = Path(root).resolve(strict=True)
    originals = safe_dir(root,"01-ORIGINALS")
    quarantine = safe_dir(root,"02-QUARANTINE")
    dest = originals / (row["sha256"] + ".fwsc")
    if dest.is_symlink(): return "BLOCKED_PATH"
    if dest.exists():
        return "ALREADY_VERIFIED" if dest.is_file() and dest.stat().st_size==row["size"] and sha_file(dest)==row["sha256"] else "BLOCKED_HASH"
    opener = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}), RedirectGuard(hosts))
    request = urllib.request.Request(row["upstream_url"],headers={"User-Agent":"FM1-Firmware-Intelligence/0.1", "Accept-Encoding":"identity"})
    fd,tmp = tempfile.mkstemp(dir=quarantine,prefix=".fwi-")
    try:
        h = hashlib.sha256()
        n = 0
        with os.fdopen(fd,"wb") as target, opener.open(request,timeout=TIMEOUT) as src:
            if not allowed(src.geturl(),hosts): return "BLOCKED_REDIRECT"
            while True:
                block = src.read(65536)
                if not block: break
                n += len(block)
                if n>row["size"]: return "BLOCKED_SIZE"
                h.update(block); target.write(block)
            target.flush(); os.fsync(target.fileno())
        if n!=row["size"] or h.hexdigest()!=row["sha256"]: return "BLOCKED_HASH"
        try:
            os.link(tmp,dest)
        except FileExistsError:
            pass
        if dest.is_symlink() or not dest.is_file() or dest.stat().st_size!=n or sha_file(dest)!=row["sha256"]:
            return "BLOCKED_READBACK"
        return "LOCAL_VERIFIED"  # not remote Dropbox readback
    finally:
        os.unlink(tmp)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",required=True); p.add_argument("--root",required=True)
    p.add_argument("--approved-host",action="append",required=True)
    p.add_argument("--private-worker-approved",action="store_true",required=True)
    args=p.parse_args()
    with open(args.manifest,encoding="utf-8") as f: data=json.load(f)
    # Caller must independently check ranking, rights and official upstream identity.
    selected=rank(data)
    for row in selected:
        try: status=acquire(row,args.root,set(args.approved_host))
        except (OSError,ValueError) as e: status="BLOCKED_TRANSFER:"+type(e).__name__
        print(json.dumps({"firmware":row["firmware"],"status":status}))
    # Separate remote Dropbox readback is mandatory before dispatch to emulator.
    print(json.dumps({"queue":plan(data,args.root),"dispatch":"BLOCKED_PENDING_REMOTE_READBACK"}))

if __name__=="__main__": main()
