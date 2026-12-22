"""Client boundary unit tests against pinned CODEX transport.py.
Scripted RPC replies, no network/USB, no firmware. NOT an emulator test.
"""
import json, hashlib, importlib.util, pathlib, sys, types
path=pathlib.Path(sys.argv[1])
expected="6761757395443352bd8b817a7a095989f443d253c04ed8b7ab1729b64ff969f2"
if hashlib.sha256(path.read_bytes()).hexdigest()!=expected: raise SystemExit("wrong adapter")
results=[]
class Socket:
    def __init__(self):
        self.g=3;self.dropped=0;self.replies=[];self.closed=False;self.calls=[];self.short=False;self.bad_id=False
    def settimeout(self,_): pass
    def close(self,timeout=1): self.closed=True
    def send(self,s):
        req=json.loads(s);self.calls.append(req["method"])
        meth=req["method"]; pa=req["params"]
        if meth=="FM1.getUsbMidiState": out={"state":"ready","generation":self.g,"dropped":self.dropped}
        elif meth=="FM1.sendUsbMidi": out={"accepted":len(pa["data"])-int(self.short)}
        else: out={"data":None}
        self.replies.append({"jsonrpc":"2.0","id":req["id"]+int(self.bad_id),"result":out})
    def recv(self): return json.dumps(self.replies.pop(0))
def load_module(sock):
    stub=types.ModuleType("websocket"); stub.create_connection=lambda *a,**kw:sock
    sys.modules["websocket"]=stub
    spec=importlib.util.spec_from_file_location("cx_transport",path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def record(name,ok,detail): results.append({"id":name,"status":"PASS" if ok else "FAIL","detail":detail})
s=Socket();m=load_module(s); t=m.Transport(); s.short=True
try: t.send(b"\xf0\x01\xf7")
except OSError: record("CX01_SHORT_ACCEPTED",True,"client rejected short admission")
else: record("CX01_SHORT_ACCEPTED",False,"client returned success silently when accepted=2 of 3; server contract promises whole-message admission, so this is robustness gap against contract violation, not observed real backend failure")
t.close()
s=Socket();m=load_module(s); t=m.Transport();s.g+=1
record("CX02_STALE_GENERATION",t.lost and s.closed,"client closed on generation change")
s=Socket();m=load_module(s);t=m.Transport();s.dropped+=1
record("CX03_DROPPED",t.lost and s.closed,"client closed on increased dropped")
s=Socket();m=load_module(s);t=m.Transport();s.bad_id=True
try:t.state()
except OSError:record("CX04_RPC_ID",t.closed and s.closed,"client rejects wrong RPC correlation and closes")
else:record("CX04_RPC_ID",False,"client accepted wrong correlation")
print(json.dumps({"scope":"SCRIPTED_RPC_CLIENT_UNIT_ONLY","candidate_sha":"e6c32973027866a4bc54ccd59838677801783f97","transport_sha256":expected,"cases":results,"native_execution":"BLOCKED_BINARY","ota":"NOT_EXECUTED"},sort_keys=True,indent=2))
