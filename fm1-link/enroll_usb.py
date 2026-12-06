#!/usr/bin/env python3
"""Read-only USB enrollment, independent of the MIDI engine."""
import argparse
import hashlib
import ipaddress
import json
import re
import subprocess
from pathlib import Path
from usb_router import ROLES, snapshot, validate_config, resolve
from web_gateway import Gateway, Handler, read_token

ROOT=Path(__file__).resolve().parent/"enrollment"
STATIC={"/":("index.html","text/html; charset=utf-8"),
        "/app.js":("app.js","text/javascript; charset=utf-8"),
        "/style.css":("style.css","text/css; charset=utf-8")}
KEYS=("slot","vid","pid","port")

def describe(snap):
    devices,edges,sources,sinks=snap
    if len(devices)>128:raise ValueError("too many USB ports")
    ports=[]
    for ep,d in sorted(devices.items()):
        row=dict(endpoint=ep,**{key:d[key] for key in (*KEYS,"generation")},
                 source=ep in sources,sink=ep in sinks)
        row["connected"]=any(a==ep or b==ep for a,b in edges)
        ports.append(row)
    body=json.dumps({"ports":ports,"edges":sorted(edges)},sort_keys=True,ensure_ascii=True).encode()
    return {"fingerprint":hashlib.sha256(body).hexdigest(),"ports":ports}

def enroll(data,snap):
    if not isinstance(data,dict) or set(data)!={"fingerprint","selection"}:
        raise ValueError("invalid enrollment request")
    view=describe(snap)
    if data["fingerprint"]!=view["fingerprint"]:
        raise ValueError("USB topology changed; scan again")
    selection=data["selection"]
    if not isinstance(selection,dict) or set(selection)!=set(ROLES):
        raise ValueError("select all three instruments")
    devices,edges,sources,sinks=snap
    if any(not isinstance(ep,str) or ep not in devices for ep in selection.values()):
        raise ValueError("unknown endpoint")
    if selection["minilab"] not in sources or any(selection[r] not in sinks for r in ("fm1_a","fm1_b")):
        raise ValueError("wrong MIDI direction")
    config=validate_config({r:{k:devices[ep][k] for k in KEYS} for r,ep in selection.items()})
    if resolve(config,devices)!=selection:
        raise ValueError("ambiguous device identity")
    slots={row["slot"] for row in config.values()}
    managed={ep for ep,d in devices.items() if d["slot"] in slots}
    if any(a in managed or b in managed for a,b in edges):
        raise ValueError("existing ALSA subscriptions; stop other routers first")
    return config

class EnrollmentGateway(Gateway):
    def __init__(self,address,token,scan=snapshot,activate=None,cancel=None):
        super().__init__(address,token,lambda _:None,root=ROOT)
        self.RequestHandlerClass=EnrollmentHandler
        self.scan=scan
        self.activate=activate
        self.cancel=cancel

class EnrollmentHandler(Handler):
    def do_GET(self):
        if not self.guard(self.path.startswith("/api/")):return
        if self.path=="/api/capabilities":
            self.reply(200,{"ok":True,"can_activate":self.server.activate is not None,"can_cancel":self.server.cancel is not None})
        elif self.path=="/api/scan":
            try:self.reply(200,{"ok":True,**describe(self.server.scan()),"can_activate":self.server.activate is not None,"can_cancel":self.server.cancel is not None})
            except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
                self.reply(503,{"ok":False,"error":"USB scan unavailable"})
        elif self.path in STATIC:
            name,mime=STATIC[self.path]
            self.reply(200,(ROOT/name).read_bytes(),mime)
        else:self.reply(404,{"ok":False,"error":"not found"})
    def do_POST(self):
        if not self.guard(True):return
        if self.path=="/api/cancel" and self.server.cancel is not None:
            try:
                if self.headers.get("Transfer-Encoding") or self.headers.get_content_type()!="application/json" or int(self.headers.get("Content-Length","0"))!=2 or self.rfile.read(2)!=b"{}":
                    raise ValueError("invalid cancel request")
                self.server.cancel()
            except (OSError,ValueError,RuntimeError):
                self.reply(503,{"ok":False,"error":"Cancelación no confirmada"});return
            self.reply(200,{"ok":True,"cancelled":True});return
        if self.path not in ("/api/enroll","/api/activate") or (self.path=="/api/activate" and self.server.activate is None):
            self.reply(404,{"ok":False,"error":"not found"});return
        try:
            if self.headers.get("Transfer-Encoding") or self.headers.get_content_type()!="application/json":
                raise ValueError("JSON required")
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=2048:raise ValueError("invalid body length")
            data=json.loads(self.rfile.read(size))
            config=enroll(data,self.server.scan())
            if self.path=="/api/activate":
                self.server.activate(config)
        except (ValueError,UnicodeError) as exc:
            self.reply(409,{"ok":False,"error":str(exc)[:160]});return
        except (OSError,RuntimeError,subprocess.SubprocessError):
            self.reply(503,{"ok":False,"error":"USB scan unavailable"});return
        self.reply(200,{"ok":True,"bindings":config,"committed":self.path=="/api/activate"})

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("token_file",type=Path)
    p.add_argument("--bind",default="127.0.0.1")
    p.add_argument("--port",type=int,default=8080)
    p.add_argument("--allow-private-http",action="store_true")
    args=p.parse_args()
    if args.bind!="127.0.0.1" and (args.bind!="10.42.17.1" or not args.allow_private_http):
        p.error("only loopback or the guarded dedicated AP is permitted")
    if not 1024<=args.port<=65535:p.error("invalid port")
    with EnrollmentGateway((args.bind,args.port),read_token(args.token_file)) as server:
        server.serve_forever()

if __name__=="__main__":main()
