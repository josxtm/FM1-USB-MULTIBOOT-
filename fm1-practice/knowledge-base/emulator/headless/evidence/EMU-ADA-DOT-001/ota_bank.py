#!/usr/bin/env python3
"""Independent offline QA observer. No USB library, no native firmware execution.
Requires exact upstream GPL test sources privately; no upstream code bundled.
"""
import argparse, hashlib, io, json, os, pathlib, sys, tempfile, time
from pathlib import Path
REF="db1642b2b6fa5c2cccb11ffd13878068bb28601678d3644049f99dc40e7edb8a"
PINS={"FM-1_Flasher_Code/lib/fm1proto.py":"e98e2a75339d9de58771d85ed267b6d8913e7e3a",
"FM-1_Flasher_Code/lib/fm1update.py":"ca451e11680ec191f8acdd6552860b11ddaa2c28",
"FM-1_Flasher_Code/lib/fm1catalog.py":"1cfb21afe83a8c45fd51622ed4878b568b6bc390",
"tools/fake_fm1.py":"ba4d248f5d3d63e12025225c6b90d95a0c2cae64"}
def sha(b): return hashlib.sha256(b).hexdigest()
def require(ok, msg):
    if not ok: raise RuntimeError(msg)
def emit(f, record):
    f.write(json.dumps(record, sort_keys=True, separators=(",",":"))+"\n")
def decoded(msg):
    # Independent wire decoder used only for observing and hashing, not to send.
    if len(msg)<10 or len(msg)>608 or msg[:1]!=b'\xf0' or msg[-1:]!=b'\xf7': return None
    acc=bits=0; raw=bytearray()
    for x in msg[1:-1]:
        if x>127: return None
        acc |= x<<bits; bits+=7
        if bits>=8: raw.append(acc&255); acc>>=8; bits-=8
    if bits>=7 or acc or len(raw)<7 or raw[:2]!=b'\x00Y': return None
    if int.from_bytes(raw[3:6],"little")!=len(raw)-7 or sum(raw[6:])&255!=255: return None
    return raw[2],bytes(raw[6:-1])
def request(p):
    return p[0],int.from_bytes(p[1:5],"little"),int.from_bytes(p[5:8],"little")
def raw_image(raw):
    return b"".join(raw[i:i+47] for i in range(0,960,48))+raw[960:]
class AuditLink:
    """Observer adapter for public Link transport interface; not a USB transport.
    Wrap a finder-produced link; fault policy only mutates synthetic FakeFM1 tests.
    """
    def __init__(self, base, observe, mode, accepted, clock, fault, flags):
        self.base=base; self.observe=observe; self.mode=mode; self.accepted=accepted
        self.clock=clock; self.fault=fault; self.flags=flags
    @property
    def lost(self): return self.base.lost
    def close(self): self.base.close()
    def slow_down(self): return self.base.slow_down()
    def recv(self, ms):
        m=self.base.recv(ms)
        if m is None: return None
        m=bytes(m); p=decoded(m)
        if p and p[0]==P.CMD_READ and len(p[1])==8 and not self.flags.get("request_fault"):
            seq,a,n=request(p[1])
            if a not in (P.FINISH_STAGE1,P.FINISH_STAGE2):
                if self.fault=="wire_checksum":
                    tmp=bytearray(m); bit=(6+len(p[1]))*8; tmp[1+bit//7]^=1<<(bit%7); m=bytes(tmp)
                    require(decoded(m) is None and P.parse(m) is None,"checksum injection did not invalidate frame")
                elif self.fault=="truncated_request": m=m[:-2]+m[-1:]
                elif self.fault=="out_of_bounds": m=bytes(P.frame(P.CMD_READ,bytes([seq])+ (self.flags["image_len"]+1).to_bytes(4,"little")+n.to_bytes(3,"little")))
                elif self.fault=="length_513": m=bytes(P.frame(P.CMD_READ,bytes([seq])+a.to_bytes(4,"little")+(513).to_bytes(3,"little")))
                else: self.observe("RX",m,self.mode(),self.clock()); return m
                self.flags["request_fault"]=True
        self.observe("RX",m,self.mode(),self.clock()); return m
    def send(self,m):
        m=bytes(m); p=decoded(m); self.observe("TX",m,self.mode(),self.clock())
        data_reply=p and p[0]==P.CMD_READ and len(p[1])>8 and request(p[1])[1] not in (P.FINISH_STAGE1,P.FINISH_STAGE2)
        if data_reply:
            count=self.flags.get("data_tx",0)+1; self.flags["data_tx"]=count
            if self.fault=="drop_once" and count==1 or self.fault=="timeout":
                self.flags["injected"]=self.flags.get("injected",0)+1; return
            if self.fault=="interrupt" and count==2:
                self.flags["injected"]=1; self.base.close(); raise OSError("QA synthetic disconnect during transfer")
            if self.fault=="truncated_reply" and count==1:
                self.flags["injected"]=1; m=bytes(P.frame(P.CMD_READ,p[1][:-1])); self.observe("TX_FAULT",m,self.mode(),self.clock())
            if self.fault=="duplicate_reply" and count==2:
                self.flags["injected"]=1; m=self.flags["previous"]; self.observe("TX_FAULT",m,self.mode(),self.clock())
            self.flags["previous"]=m
        before=self.accepted(); self.base.send(m); after=self.accepted()
        if data_reply and after>before:
            self.observe("ACCEPTED",m,self.mode(),self.clock())
def main():
    global P
    ap=argparse.ArgumentParser()
    ap.add_argument("--upstream",type=Path,required=True); ap.add_argument("--firmware",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True); ap.add_argument("--only", choices=["N05_WIRE_CHECKSUM_RECOVERY"])
    a=ap.parse_args()
    require(sys.flags.optimize==0,"FakeFM1 uses assert; -O invalidates reference checks")
    require(not a.output.exists(),"new output only")
    a.output.mkdir(parents=True)
    root=a.upstream.resolve()
    sources={}
    for rel,expected in PINS.items():
        b=(root/rel).read_bytes(); blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
        require(blob==expected,"upstream identity mismatch "+rel); sources[rel]={"git_blob":blob,"sha256":sha(b),"bytes":len(b)}
    raw=a.firmware.read_bytes()
    require(sha(raw)==REF and len(raw)==699956,"wrong reference firmware")
    sys.path[:0]=[str(root/"FM-1_Flasher_Code/lib"),str(root/"tools")]
    import fm1proto as P
    import fm1update as U
    import fm1catalog as C
    from fake_fm1 import FakeClock, FakeFM1, FakeTransport
    def meta():
        return dict(schema=1,kind="stock",product="FM-1_015",family=7,bytes=len(raw),sha256=REF,build_id=REF,loader_sha256=P.VENDOR_LOADER_SHA256)
    pkg,md=P.prepare(meta(),io.BytesIO(raw))
    image=raw_image(raw)
    require(len(image)==pkg.image_len and image==pkg.read(0,pkg.image_len),"independent image mapping diverged")
    cases=[]
    def record(name,status,detail):
        item={"id":name,"status":status,"detail":detail};cases.append(item);print(name,status,json.dumps(detail,sort_keys=True),flush=True)
    def expect(name,fn,fragment,defect=False):
        try: fn()
        except Exception as e:
            good=fragment.casefold() in str(e).casefold()
            record(name,"PASS" if good else "FAIL",{"observed":type(e).__name__+": "+str(e),"expected":fragment})
        else: record(name,"FAIL" if not defect else "PASS",{"observed":"accepted","defect_reproduced":defect,"expected":fragment})
    if not a.only:
        # Input negatives, no changes to upstream validators.
        m=meta(); del m["sha256"]
        expect("N01_MISSING_METADATA_SHA",lambda:P.prepare(m,io.BytesIO(raw)),"invalid firmware metadata")
        m=meta();m["sha256"]="1"*64
        expect("N02_WRONG_METADATA_SHA",lambda:P.prepare(m,io.BytesIO(raw)),"stock firmware check failed")
        bad=bytearray(raw);off=pkg.flash["offset"]+P.ROWS;bad[off]^=1
        expect("N03_WRONG_CONTENT_SHA",lambda:P.prepare(meta(),io.BytesIO(bad)),"package SHA-256 check failed")
        expect("N04_CRC",lambda:P.Package(io.BytesIO(bad)).inspect(),"entry CRC failed")
        expect("ADA01_WRONG_COMPUTED_DIGEST",lambda:P.check_sha256(lambda:"0"*64,REF,"digest mismatch"),"digest mismatch")
        try:
            P.check_sha256(lambda:None,REF,"digest unavailable")
            record("ADA01_MISSING_COMPUTED_DIGEST","FAIL",{"defect_reproduced":True,"observed":"accepts unavailable digest","expected_security":"reject"})
        except P.FM1Error as e: record("ADA01_MISSING_COMPUTED_DIGEST","PASS",{"observed":str(e)})
        with tempfile.TemporaryDirectory() as d:
            dst=Path(d)/"old";dst.write_bytes(b"old fixture");before=sha(dst.read_bytes())
            try: C.replace(str(Path(d)/"absent"),str(dst))
            except OSError as e:
                record("ADA04_PERSISTENCE","FAIL" if not dst.exists() else "PASS",{"defect_reproduced":not dst.exists(),"before":before,"after_present":dst.exists(),"error":type(e).__name__,"errno":e.errno})
            else: record("ADA04_PERSISTENCE","FAIL",{"observed":"unexpected success"})
    def run(case,fault=None,expected_error=None):
        if a.only and a.only != case: return
        clock=FakeClock();dev=FakeFM1(pkg,clock,identity="FM-1_900",capability=False,loader_identity=md["loader_identity"])
        flags={"image_len":len(image)}; seen=bytearray(len(image));shadow=bytearray(b'\xff')*len(image)
        accepted={"app":0,"loader":0};identity=[];finishes=[];bad_wire=0;frames=0;last_rx={}
        other=FakeFM1(pkg,clock,identity="FM-1_901",capability=False,loader_identity=md["loader_identity"])
        trace_path=a.output/(case+".jsonl")
        initial_sha=sha(shadow)
        with trace_path.open("w") as log:
            def observe(direction,m,mode,now):
                nonlocal bad_wire,frames
                p=decoded(m);frames+=1
                row={"event":direction,"mode":mode,"virtual_ms":now,"bytes":len(m),"sha256":sha(m)}
                if p is None:
                    row["valid"]=m==P.KICK
                    if m!=P.KICK: bad_wire+=1
                else:
                    cmd,v=p;row.update(valid=True,command=cmd,payload_bytes=len(v))
                    if cmd==P.CMD_IDENTITY and direction=="RX":
                        ident=v.split(b"\0")[0].decode("ascii");identity.append(ident);row["identity"]=ident
                    if cmd==P.CMD_READ and len(v)>=8:
                        seq,addr,n=request(v); row.update(sequence=seq,address=addr,requested=n)
                        if direction=="RX" and len(v)==8: last_rx[mode]=(seq,addr,n)
                        if direction=="TX" and addr in (P.FINISH_STAGE1,P.FINISH_STAGE2): finishes.append((mode,addr))
                        if direction=="ACCEPTED":
                            payload=v[8:]
                            require(last_rx.get(mode)==(seq,addr,n),"request correlation mismatch")
                            require(len(payload)==n and payload==image[addr:addr+n],"independent accepted bytes mismatch")
                            accepted[mode]+=n
                            if mode=="loader":
                                shadow[addr:addr+n]=payload; seen[addr:addr+n]=b"\1"*n
                emit(log,row)
            def finder():
                ds=[dev,other] if fault=="two_devices" else [dev]
                return [AuditLink(FakeTransport(d),observe,lambda d=d:d.mode,lambda d=d:d.served,clock.now_ms,fault,flags) for d in ds if d.present()]
            up=U.Updater(finder,pkg,md,status=lambda ph,pct:emit(log,{"event":"progress","phase":ph,"percent":pct,"virtual_ms":clock.now_ms()}),clock=clock)
            up.trace=lambda e,*args:emit(log,{"event":"upstream_trace","kind":e,"args":args,"virtual_ms":clock.now_ms()})
            exception=None
            try:
                info=up.connect(force=fault not in ("incompatible","two_devices"))
                emit(log,{"event":"initial_identity","info":info})
                up.install(force=fault not in ("incompatible","two_devices"))
            except Exception as e: exception={"kind":type(e).__name__,"message":str(e)}
            finally: up.disconnect()
            for e in dev.log:
                emit(log,{"event":"fake_device","kind":e[0],"args":[x if not isinstance(x,bytes) else {"sha256":sha(x),"bytes":len(x)} for x in e[1:]]})
            if exception: emit(log,{"event":"exception",**exception})
        end=pkg.flash["offset"]+pkg.flash["size"]
        # Shadow is a *host wire reconstruction*, not flash from FakeFM1.
        # Factory-bank requests captured from fake device; it has no persistent bank model.
        bank=bytearray(16384);bank_seen=set()
        for cmd,p in dev.bank_writes:
            if cmd==P.CMD_BANK_WRITE:
                offset=int.from_bytes(p[1:3],"little"); chunk=p[8:];bank[offset:offset+len(chunk)]=chunk
                bank_seen.add(offset)
        coverage=sum(seen[:end])
        resets=[x[1] for x in dev.log if x[0]=="reset"]
        observed=dict(error=exception,frames=frames,virtual_ms=clock.now_ms(),accepted_bytes=accepted,wire_invalid=bad_wire,
          identities=identity,resets=resets,final_identity=dev.current_identity(),finish_markers=finishes,stage2_expected_bytes=end,
          reconstructed_covered_bytes=coverage,shadow_initial_sha256=initial_sha,shadow_final_sha256=sha(shadow),
          shadow_flash_entry_sha256=sha(shadow[pkg.flash["offset"]:end]),expected_flash_entry_sha256=sha(image[pkg.flash["offset"]:end]),
          factory_chunks=len(bank_seen),factory_received_sha256=sha(bank),expected_factory_sha256=sha(pkg.factory_bank()),
          actual_virtual_flash="NOT_EXECUTED",fault_injected=bool(flags.get("request_fault") or flags.get("injected")),
          trace_sha256=sha(trace_path.read_bytes()))
        if expected_error is None:
            ok=(exception is None and resets==["loader","app"] and dev.current_identity()=="FM-1_015" and coverage==end and shadow[:end]==image[:end] and len(bank_seen)==32 and bytes(bank)==pkg.factory_bank())
            if fault: ok=ok and observed["fault_injected"]
        else: ok=exception is not None and expected_error.casefold() in exception["message"].casefold()
        record(case,"PASS" if ok else "FAIL",observed)
    run("P01_TRANSFER_REFERENCE")
    run("N05_WIRE_CHECKSUM_RECOVERY","wire_checksum")
    run("N06_TRUNCATED_REQUEST_RECOVERY","truncated_request")
    run("N07_OUT_OF_RANGE","out_of_bounds","request outside package")
    run("N08_LENGTH_513","length_513","invalid request length")
    run("N09_TRUNCATED_REPLY","truncated_reply","served bytes differ")
    run("N10_DUPLICATE_OLD_REPLY","duplicate_reply","reply header does not echo")
    run("N11_LOST_REPLY_RECOVERY","drop_once")
    run("N12_TIMEOUT","timeout","device stopped requesting data")
    run("N13_INTERRUPTION","interrupt","synthetic disconnect")
    run("N14_INCOMPATIBLE_IDENTITY","incompatible","confirm the migration")
    run("N15_TWO_CANDIDATES","two_devices","more than one possible")
    require(sha(a.firmware.read_bytes())==REF,"input changed")
    result={"scope":"FAKEFM1_PROTOCOL_MODEL_ONLY","firmware":{"sha256":REF,"bytes":len(raw)},"inputs":sources,
       "cases":cases,"counts":{k:sum(c["status"]==k for c in cases) for k in ("PASS","FAIL","BLOCKED","NOT_EXECUTED")},
       "emulator_lab":{"reactive_transport":"BLOCKED_PENDING_CANDIDATE","complete_ota":"NOT_EXECUTED","flash_before_after":"NOT_EXECUTED"}}
    (a.output/"results.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    return 0 if all(c["status"]=="PASS" or c["detail"].get("defect_reproduced") for c in cases) else 1
if __name__=="__main__": raise SystemExit(main())
