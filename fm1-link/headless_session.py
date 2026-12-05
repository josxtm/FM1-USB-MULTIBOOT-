#!/usr/bin/env python3
"""Unprivileged headless session: enrollment -> persistent, disarmed router.

The AP and its credentials remain under the existing root-owned setup service.
No sudo, systemctl, firmware writes, or network reconfiguration.
"""
import argparse
import fcntl
import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from control import private_directory, request
from enroll_usb import EnrollmentGateway
from profile_store import normalize_profile,DraftStore
from recovery import run_supervisor
from usb_router import validate_config
from web_gateway import Gateway,read_token

ROOT=Path(__file__).resolve().parent
LIMIT=32768
SESSION="session.json"

def checked_config(data):
    if not isinstance(data,dict) or set(data)!={"bindings","profile"}:
        raise ValueError("invalid session configuration")
    bindings=validate_config(data["bindings"])
    profile=normalize_profile(data["profile"])
    if profile["master"]!="internal":raise ValueError("internal master required")
    return {"bindings":bindings,"profile":profile}

def read_record(directory):
    directory=private_directory(directory)
    path=directory/SESSION
    try:fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    except FileNotFoundError:return None
    with os.fdopen(fd,"rb") as stream:
        s=os.fstat(stream.fileno())
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077:
            raise PermissionError("unsafe persisted session")
        raw=stream.read(LIMIT+1)
    if len(raw)>LIMIT:raise ValueError("session too large")
    data=json.loads(raw)
    if isinstance(data,dict) and set(data)=={"mode","previous"} and data["mode"]=="enrollment":
        return {"mode":"enrollment","previous":checked_config(data["previous"])}
    return checked_config(data)

def read_config(directory):
    record=read_record(directory)
    return None if record is None or record.get("mode")=="enrollment" else record

def save_config(directory,bindings,profile):
    directory=private_directory(directory)
    data=checked_config({"bindings":bindings,"profile":profile})
    raw=(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    if len(raw)>LIMIT:raise ValueError("session too large")
    fd,name=tempfile.mkstemp(prefix=".session-",dir=directory)
    try:
        with os.fdopen(fd,"wb") as stream:
            os.fchmod(stream.fileno(),0o600)
            stream.write(raw);stream.flush();os.fsync(stream.fileno())
        # No overwrite, even if a second process tries to enroll.
        os.link(name,directory/SESSION,follow_symlinks=False)
        fd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:os.unlink(name)
    return data

def replace_record(directory,expected,data):
    directory=private_directory(directory)
    if read_record(directory)!=expected:raise ValueError("configuration changed")
    raw=(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    if len(raw)>LIMIT:raise ValueError("session too large")
    fd,name=tempfile.mkstemp(prefix=".session-",dir=directory)
    try:
        with os.fdopen(fd,"wb") as stream:
            os.fchmod(stream.fileno(),0o600)
            stream.write(raw);stream.flush();os.fsync(stream.fileno())
        os.replace(name,directory/SESSION)
        fd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:
        if os.path.exists(name):os.unlink(name)

def begin_rebind(directory,status):
    record=read_record(directory)
    if record is None or record.get("mode")=="enrollment":
        raise ValueError("no operational session")
    if status.get("recovery_state")!="maintenance" or status.get("running") is not False:
        raise ValueError("MIDI must be detached first")
    previous=checked_config({"bindings":record["bindings"],
        "profile":{k:status[k] for k in ("master","bpm","routes")}})
    replace_record(directory,record,{"mode":"enrollment","previous":previous})

def finish_rebind(directory,bindings=None):
    record=read_record(directory)
    if record is None or record.get("mode")!="enrollment":
        raise ValueError("not in reassignment mode")
    previous=record["previous"]
    data=previous if bindings is None else checked_config({"bindings":bindings,"profile":previous["profile"]})
    replace_record(directory,record,data)
    return data

def wait_worker(child,runtime,stopping,timeout=12):
    until=time.monotonic()+timeout
    while not stopping() and time.monotonic()<until:
        if child.poll() is not None:raise RuntimeError("MIDI worker exited")
        try:reply=request(runtime,{"action":"status"},timeout=.2)
        except (OSError,ValueError):pass
        else:
            state=reply.get("state",{})
            if reply.get("ok") and state.get("recovery_state") in ("waiting","disarmed") and state.get("running") is False:
                return True
            raise RuntimeError("worker did not report safe startup state")
        time.sleep(.1)
    if stopping():return False
    raise RuntimeError("MIDI worker startup timed out")

def stop_worker(child):
    if child.poll() is None:
        child.terminate()
        try:child.wait(timeout=15)
        except subprocess.TimeoutExpired:
            child.kill();child.wait(timeout=5)

def serve_enrollment(address,token,state,stopping):
    config=None
    record=read_record(state)
    rebind=record is not None and record.get("mode")=="enrollment"
    profile=normalize_profile(json.loads((ROOT/"profile.example.json").read_text()))
    def activate(bindings):
        nonlocal config
        config=finish_rebind(state,bindings) if rebind else save_config(state,bindings,profile)
    def cancel():
        nonlocal config
        config=finish_rebind(state)
    with EnrollmentGateway(address,token,activate=activate,cancel=cancel if rebind else None) as server:
        server.timeout=.25
        while not stopping() and config is None:server.handle_request()
    return config

def serve_operation(address,token,state,runtime,stopping):
    drafts=private_directory(state/"drafts")
    switching=False
    def rebind(revision):
        nonlocal switching
        reply=request(runtime,{"action":"prepare_rebind","expected_revision":revision})
        if not reply.get("ok"):return reply
        begin_rebind(state,reply["state"])
        switching=True
        return {"ok":True,"reassignment":True}
    child=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),"--worker",
                            "--state-dir",str(state),"--runtime-dir",str(runtime)])
    try:
        if not wait_worker(child,runtime,stopping):return
        with Gateway(address,token,lambda data:request(runtime,data),drafts=DraftStore(drafts),rebind=rebind) as server:
            server.timeout=.25
            while not stopping() and not switching:
                if child.poll() is not None:raise RuntimeError("MIDI worker exited")
                server.handle_request()
    finally:stop_worker(child)
    return switching

def run_parent(state,runtime,token):
    fd=os.open(runtime/"supervisor.lock",os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        run_locked(state,runtime,token)
    finally:os.close(fd)

def run_locked(state,runtime,token):
    config=read_config(state)
    stop=False
    def on_stop(*_):
        nonlocal stop
        stop=True
    signal.signal(signal.SIGTERM,on_stop)
    signal.signal(signal.SIGINT,on_stop)
    address=("10.42.17.1",8080)
    while not stop:
        config=read_config(state)
        if config is None:config=serve_enrollment(address,token,state,lambda:stop)
        if config is None or stop:break
        if not serve_operation(address,token,state,runtime,lambda:stop):break

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir",type=Path,required=True)
    parser.add_argument("--runtime-dir",type=Path,required=True)
    parser.add_argument("--token-file",type=Path)
    parser.add_argument("--worker",action="store_true")
    args=parser.parse_args()
    if os.geteuid()==0:parser.error("run as the unprivileged fm1link user")
    state=private_directory(args.state_dir)
    runtime=private_directory(args.runtime_dir)
    config=read_config(state)
    if args.worker:
        if config is None:parser.error("no persisted session")
        run_supervisor(config["bindings"],config["profile"],runtime)
        return
    if args.token_file is None:parser.error("token file required")
    token=read_token(args.token_file)
    run_parent(state,runtime,token)

if __name__=="__main__":main()
