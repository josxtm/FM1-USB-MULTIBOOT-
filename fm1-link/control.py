"""Local command protocol and asynchronous route health monitor."""
import json
import os
import socket
import stat
import tempfile
import threading
import time
from pathlib import Path

class RouteMonitor:
    def __init__(self, check, interval=.25, max_age_ns=1_000_000_000, now=time.monotonic_ns):
        self.check,self.interval,self.max_age_ns,self.now=check,interval,max_age_ns,now
        self.last_good=now()
        self.error=None
        self.samples=0
        self.last_duration_ns=0
        self.max_duration_ns=0
        self.lock=threading.Lock()
        self.stop_event=threading.Event()
        self.thread=None

    def sample(self):
        started=self.now()
        try:
            self.check()
        except Exception as exc:
            with self.lock:
                self.error=str(exc) or type(exc).__name__
            return False
        with self.lock:
            self.last_good=started
            self.samples+=1
            self.last_duration_ns=max(0,self.now()-started)
            self.max_duration_ns=max(self.max_duration_ns,self.last_duration_ns)
        return True

    def diagnostics(self):
        with self.lock:
            return {"successful_samples":self.samples,"last_duration_ns":self.last_duration_ns if self.samples else None,
                    "max_duration_ns":self.max_duration_ns if self.samples else None,
                    "interval_ms":1000*self.interval,"freshness_limit_ms":self.max_age_ns/1e6}

    def assert_healthy(self):
        with self.lock:
            if self.error is not None:
                raise RuntimeError("route monitor: "+self.error)
            if self.now()-self.last_good>self.max_age_ns:
                raise RuntimeError("route monitor stale")

    def start(self):
        if self.thread is not None:
            raise RuntimeError("monitor already started")
        def loop():
            while not self.stop_event.is_set():
                if not self.sample():
                    break
                self.stop_event.wait(self.interval)
        self.thread=threading.Thread(target=loop,daemon=True,name="fm1-link-monitor")
        self.thread.start()

    def close(self):
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=.1)

def private_directory(path):
    path=Path(path)
    path.mkdir(mode=0o700,parents=False,exist_ok=True)
    s=path.lstat()
    if not stat.S_ISDIR(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode & 0o077:
        raise PermissionError("control directory must be owned by user and mode 0700")
    return path

class ControlSocket:
    """Bounded, nonblocking datagrams; only same-user local access via private dir."""
    def __init__(self,directory):
        self.path=private_directory(directory)/"control.sock"
        self.sock=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM)
        self.sock.setblocking(False)
        try:
            self.sock.bind(str(self.path))
        except BaseException:
            self.sock.close()
            raise
        self.identity=self.path.stat().st_ino

    def poll(self,handle,limit=4):
        for _ in range(limit):
            try:
                payload,peer=self.sock.recvfrom(17409)
            except BlockingIOError:
                break
            if not peer:
                continue
            try:
                if len(payload)>17408:
                    raise ValueError("request too large")
                command=json.loads(payload)
                if len(payload)>1024 and (not isinstance(command,dict) or command.get('action')!='apply_profile'):
                    raise ValueError('request too large')
                result={"ok":True,"state":handle(command)}
            except (ValueError,TypeError,UnicodeError) as exc:
                result={"ok":False,"error":str(exc)}
            # Transport failures (RuntimeError/OSError) propagate to stop the session.
            try:
                self.sock.sendto(json.dumps(result).encode(),peer)
            except OSError:
                pass

    def close(self):
        self.sock.close()
        try:
            if self.path.lstat().st_ino==self.identity:
                self.path.unlink()
        except FileNotFoundError:
            pass

def request(directory,command,timeout=2):
    directory=private_directory(directory)
    with tempfile.TemporaryDirectory(prefix="c-",dir=directory) as temp:
        with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as sock:
            sock.bind(str(Path(temp)/"reply"))
            sock.settimeout(timeout)
            sock.connect(str(directory/"control.sock"))
            sock.send(json.dumps(command).encode())
            return json.loads(sock.recv(65536))

def main():
    import argparse
    parser=argparse.ArgumentParser(description="FM1 LINK local control")
    parser.add_argument("directory",type=Path)
    parser.add_argument("action",choices=("status","start","stop","continue","bpm","panic"))
    parser.add_argument("bpm",type=float,nargs="?")
    args=parser.parse_args()
    command={"action":args.action}
    if args.action=="bpm":
        if args.bpm is None:
            parser.error("bpm value required")
        command["bpm"]=args.bpm
    elif args.bpm is not None:
        parser.error("unexpected bpm value")
    response=request(args.directory,command)
    print(json.dumps(response,indent=2))
    return 0 if response.get("ok") else 1

if __name__=="__main__":
    raise SystemExit(main())
