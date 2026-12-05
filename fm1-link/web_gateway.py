#!/usr/bin/env python3
"""FM1 LINK lightweight authenticated HTTP gateway; no external dependencies."""
import argparse
import hmac
import ipaddress
import json
import os
import re
import stat
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from control import request
from profile_store import DraftStore, MAX_PROFILE, normalize_profile

ROOT=Path(__file__).resolve().parent/"web"
STATIC={"/":("index.html","text/html; charset=utf-8"),
        "/app.js":("app.js","text/javascript; charset=utf-8"),
        "/style.css":("style.css","text/css; charset=utf-8")}
ACTIONS={"start","stop","continue","bpm","panic"}
CSP="default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"

def read_token(path):
    path=Path(path)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"r",encoding="ascii") as f:
        info=os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode&0o077:
            raise PermissionError("token file must be private and owned by current user")
        token=f.read(256).strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]{32,128}",token):
        raise ValueError("use a random URL-safe token of 32–128 characters")
    return token

def validate_command(data):
    if not isinstance(data,dict) or not isinstance(data.get("action"),str):
        raise ValueError("invalid command")
    action=data["action"]
    if action=="arm":
        if set(data)!={"action","expected_revision"} or type(data["expected_revision"]) is not int or data["expected_revision"]<0:
            raise ValueError("invalid arm request")
        return data
    if action=="apply_profile":
        if set(data)!={"action","profile","expected_revision"} or type(data["expected_revision"]) is not int or data["expected_revision"]<0:
            raise ValueError("invalid activation request")
        return dict(action=action,profile=normalize_profile(data["profile"]),expected_revision=data["expected_revision"])
    if action not in ACTIONS or set(data)!=({"action","bpm"} if action=="bpm" else {"action"}):
        raise ValueError("unsupported command")
    if action=="bpm" and (type(data["bpm"]) not in (int,float) or not 40<=data["bpm"]<=240):
        raise ValueError("BPM must be 40–240")
    return data

class Gateway(HTTPServer):
    allow_reuse_address=True
    def __init__(self,address,token,call,root=ROOT,drafts=None,rebind=None):
        super().__init__(address,Handler)
        self.token,self.call,self.root=token,call,root
        self.drafts=drafts
        self.rebind=rebind
        host,port=self.server_address
        self.hosts={f"{host}:{port}"}
        if host=="127.0.0.1": self.hosts.add(f"localhost:{port}")

    def get_request(self):
        sock,address=super().get_request()
        sock.settimeout(3)
        return sock,address

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,status,body,mime="application/json; charset=utf-8"):
        if isinstance(body,dict): body=json.dumps(body,allow_nan=False).encode()
        self.send_response(status)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Security-Policy",CSP)
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Connection","close")
        self.end_headers()
        self.wfile.write(body)
    def guard(self,auth=False):
        host=self.headers.get("Host","")
        origin=self.headers.get("Origin")
        if host not in self.server.hosts or (origin is not None and origin!="http://"+host):
            self.reply(403,{"ok":False,"error":"origin/host rejected"})
            return False
        if auth and not hmac.compare_digest(self.headers.get("Authorization","").encode("utf-8"),
                           ("Bearer "+self.server.token).encode("ascii")):
            self.reply(401,{"ok":False,"error":"token required"})
            return False
        return True
    def forward(self,data):
        try:
            result=self.server.call(data)
            if not isinstance(result,dict) or type(result.get("ok")) is not bool:
                raise ValueError("invalid session response")
        except (OSError,ValueError,RuntimeError):
            self.reply(503,{"ok":False,"error":"Sesión no disponible; consulta el estado antes de repetir"})
            return
        self.reply(200 if result["ok"] else 409,result)
    def do_GET(self):
        if not self.guard(self.path.startswith("/api/")): return
        if self.path=="/api/status":
            self.forward({"action":"status"})
        elif self.path=="/api/capabilities":
            self.reply(200,{"ok":True,"reassignment":self.server.rebind is not None})
        elif self.path=="/api/draft":
            if self.server.drafts is None:
                self.reply(503,{"ok":False,"error":"Almacenamiento de borradores no configurado"}); return
            try:
                self.reply(200,{"ok":True,"profile":self.server.drafts.read()})
            except (OSError,ValueError):
                self.reply(503,{"ok":False,"error":"Borrador no disponible"})
        elif self.path in STATIC:
            name,mime=STATIC[self.path]
            try: body=(self.server.root/name).read_bytes()
            except OSError:
                self.reply(404,{"ok":False,"error":"asset unavailable"})
                return
            self.reply(200,body,mime)
        else: self.reply(404,{"ok":False,"error":"not found"})
    def do_POST(self):
        if not self.guard(True): return
        if self.path=="/api/rebind" and self.server.rebind is not None:
            try:
                if self.headers.get("Transfer-Encoding") or self.headers.get_content_type()!="application/json":
                    raise ValueError("JSON required")
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=256:raise ValueError("invalid body length")
                data=json.loads(self.rfile.read(size))
                if (not isinstance(data,dict) or set(data)!={"expected_revision"} or
                    type(data["expected_revision"]) is not int or data["expected_revision"]<0):
                    raise ValueError("invalid revision")
                result=self.server.rebind(data["expected_revision"])
                if not isinstance(result,dict) or type(result.get("ok")) is not bool:
                    raise ValueError("invalid reply")
            except (OSError,ValueError,RuntimeError,UnicodeError):
                self.reply(503,{"ok":False,"error":"Reasignación no confirmada; consulta el estado y no reinicies la reproducción"});return
            self.reply(200 if result["ok"] else 409,result);return
        if self.path not in ("/api/command","/api/draft"):
            self.reply(404,{"ok":False,"error":"not found"}); return
        try:
            if self.headers.get("Transfer-Encoding") or self.headers.get_content_type()!="application/json":
                raise ValueError("JSON required")
            size=int(self.headers.get("Content-Length","0"))
            limit=MAX_PROFILE if self.path=="/api/draft" else MAX_PROFILE+1024
            if not 0<size<=limit: raise ValueError("invalid body length")
            data=json.loads(self.rfile.read(size))
            if self.path=="/api/command" and size>1024 and (not isinstance(data,dict) or data.get("action")!="apply_profile"):
                raise ValueError("invalid body length")
            data=normalize_profile(data) if self.path=="/api/draft" else validate_command(data)
        except (ValueError,UnicodeError):
            self.reply(400,{"ok":False,"error":"invalid command"}); return
        if self.path=="/api/draft":
            if self.server.drafts is None:
                self.reply(503,{"ok":False,"error":"Almacenamiento de borradores no configurado"}); return
            try:
                profile=self.server.drafts.write(data)
                self.reply(200,{"ok":True,"profile":profile})
            except (OSError,ValueError):
                self.reply(503,{"ok":False,"error":"No se pudo guardar el borrador"})
        else:
            self.forward(data)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control_dir",type=Path)
    parser.add_argument("token_file",type=Path)
    parser.add_argument("--draft-dir",type=Path,help="existing private directory for staged profile only")
    parser.add_argument("--bind",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=8080)
    parser.add_argument("--allow-private-http",action="store_true")
    args=parser.parse_args()
    address=ipaddress.IPv4Address(args.bind)
    if not address.is_loopback and (not args.allow_private_http or not any(address in ipaddress.IPv4Network(n) for n in ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16"))):
        parser.error("non-loopback requires explicit RFC1918 address and --allow-private-http; isolated trusted network only")
    if address.is_loopback and args.bind!="127.0.0.1": parser.error("use 127.0.0.1")
    if not 1024<=args.port<=65535: parser.error("port must be 1024–65535")
    with Gateway((args.bind,args.port),read_token(args.token_file),lambda data:request(args.control_dir,data),drafts=DraftStore(args.draft_dir) if args.draft_dir else None) as server:
        print("FM1 LINK HTTP: "+args.bind+":"+str(args.port),flush=True)
        server.serve_forever()

if __name__=="__main__":
    main()
