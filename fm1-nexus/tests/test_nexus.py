"""Entry-point tests using public, synthetic fixtures only. No engine execution."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave

BASE=Path(__file__).resolve().parents[2]
CLI=BASE/"fm1-nexus/nexus.py"
HEAD=BASE/"fm1-practice/knowledge-base/emulator/headless"
PY=[sys.executable]+(["-O"] if not __debug__ else [])
def sha(b):return hashlib.sha256(b).hexdigest()

class NexusTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
    def cli(self, *args, status=None, code=0, script=CLI):
        r=subprocess.run(PY+[str(script),"--json","--workspace",str(self.root),*args],
                         cwd=self.root, capture_output=True,text=True,timeout=10)
        self.assertEqual(r.returncode,code,r.stderr+"\n"+r.stdout)
        self.assertEqual(r.stderr,"")
        v=json.loads(r.stdout)
        self.assertEqual(v["execution"],"NOT_EXECUTED")
        self.assertEqual(v["physical"],"NOT_EXECUTED")
        if status:self.assertEqual(v["status"],status)
        return v
    def direct(self, script, *args):
        r=subprocess.run(PY+[str(HEAD/script),*map(str,args)], cwd=self.root,
                         capture_output=True,text=True,timeout=10)
        self.assertEqual(r.returncode,0,r.stderr+"\n"+r.stdout)
        return json.loads(r.stdout)
    def request(self,name="workbench-v14"):
        r=self.cli("emu","example",name,status="PLANNED_NOT_EXECUTED")["request"]
        (self.root/"request.json").write_text(json.dumps(r))
        return r
    def lcd_receipt(self,name="workbench-v14"):
        r=self.request(name);r.update(duration_ms=100,capabilities=["lcd.rgb565.native"])
        (self.root/"request.json").write_text(json.dumps(r))
        p=self.direct("lab_contract.py","plan",self.root/"request.json")
        out=self.root/"run"/"artifacts";out.mkdir(parents=True)
        lcd=b"\x11\x92"+b"\x00"*115198
        (out/"lcd.rgb565le").write_bytes(lcd)
        m={k:p[k] for k in ("schema","profile","mode","request_sha256")}
        m.update({k:r[k] for k in ("engine_sha256","subject_sha256")})
        host=r["mode"]=="HOST_WASM"
        m.update(status="CAPTURE_VERIFIED",isolation="NOT_CERTIFIED",
                 limitation="Digital capture only; no physical or cross-tenant claim",
                 virtual_ms=4480*1000/44100 if host else 101,memory_bytes=4194304,
                 capabilities={"lcd.rgb565.native":{"status":"CAPTURE_VERIFIED","width":240,"height":240,
                   "format":"RGB565LE","nonuniform":True,"revision":8,
                   "artifact":{"path":"artifacts/lcd.rgb565le","bytes":len(lcd),"sha256":sha(lcd)}}},
                 timing="44.1 kHz render clock / 128-frame quantum" if host else
                 "Pocket emulator clock / render quantum; UART queues bytes at nominal serial rate")
        if host:m["kit_sha256"]="73f9b1ed91a4ce65b159c7293562f3332fbc28563c0a5d28fb17c362737879f1"
        receipt=self.root/"run"/"receipt.json";receipt.write_text(json.dumps(m))
        return sha(receipt.read_bytes())
    def verify(self,pin,code=0,status="RECEIPT_VERIFIED"):
        return self.cli("emu","verify","request.json","run","--receipt-sha256",pin,status=status,code=code)
    def test_info(self):
        info=self.cli("info",status="OK");self.assertTrue(info["no_engine_launch"])
        self.assertEqual(len(info["commands"]),7)
    def test_profiles_equivalence(self):
        got=self.cli("emu","profiles",status="DECLARED_NOT_EXECUTED")
        self.assertEqual(got["profiles"],self.direct("lab_contract.py","profiles"))
        self.assertEqual(len(got["profiles"]),9)
    def test_examples_all_profiles_equivalence(self):
        for name in self.direct("lab_contract.py","profiles"):
            with self.subTest(name=name):
                self.assertEqual(self.request(name),self.direct("lab_contract.py","example",name))
    def test_plan_all_profiles_equivalence(self):
        for name in self.direct("lab_contract.py","profiles"):
            with self.subTest(name=name):
                self.request(name)
                a=self.cli("emu","plan","request.json",status="PLANNED_NOT_EXECUTED")["plan"]
                b=self.direct("lab_contract.py","plan",self.root/"request.json");b.pop("request")
                self.assertEqual(a,b)
    def test_unknown_profile(self):
        self.cli("emu","example","unknown",status="REJECTED",code=2)
    def test_bad_request(self):
        r=self.request();r["duration_ms"]=10001
        (self.root/"request.json").write_text(json.dumps(r))
        self.cli("emu","plan","request.json",status="REJECTED",code=2)
    def test_duplicate_json(self):
        (self.root/"request.json").write_text('{"schema":"x","schema":"y"}')
        self.cli("emu","plan","request.json",status="REJECTED",code=2)
    def test_nonfinite_json(self):
        (self.root/"request.json").write_text('{"value":NaN}')
        self.cli("emu","plan","request.json",status="REJECTED",code=2)
    def test_oversized_request(self):
        (self.root/"request.json").write_bytes(b" "*65537)
        self.cli("emu","plan","request.json",status="REJECTED",code=2)
    def test_native_receipt_blocked(self):
        self.request("native-v15")
        self.verify("0"*64,code=3,status="BLOCKED")
    def test_native_launch_unsupported(self):
        self.cli("emu","run",status="REJECTED",code=2)
    def test_host_wasm_actual_dispatcher_equivalence(self):
        pin=self.lcd_receipt()
        before={p.relative_to(self.root):(p.stat().st_mtime_ns,sha(p.read_bytes())) for p in self.root.rglob("*") if p.is_file()}
        a=self.verify(pin)["verification"]
        b=self.direct("lab_dispatch.py",self.root/"request.json","--root",self.root/"run","--verify-only","--receipt-sha256",pin)
        self.assertEqual(a,b)
        self.assertEqual(a["artifact_count"],1)
        self.assertEqual(a["provenance"],"PIN_MATCHED_NOT_SIGNED")
        after={p.relative_to(self.root):(p.stat().st_mtime_ns,sha(p.read_bytes())) for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before,after)
    def test_full_system_wasm_actual_dispatcher_equivalence(self):
        pin=self.lcd_receipt("pocket-v15")
        a=self.verify(pin)["verification"]
        b=self.direct("lab_dispatch.py",self.root/"request.json","--root",self.root/"run","--verify-only","--receipt-sha256",pin)
        self.assertEqual(a,b);self.assertEqual(a["mode"],"FULL_SYSTEM_WASM")
    def test_receipt_pin_mismatch(self):
        self.lcd_receipt();self.verify("0"*64,code=2,status="REJECTED")
    def test_receipt_pin_mandatory(self):
        self.lcd_receipt();self.cli("emu","verify","request.json","run",status="REJECTED",code=2)
    def test_artifact_change_detected(self):
        pin=self.lcd_receipt();path=self.root/"run/artifacts/lcd.rgb565le"
        path.write_bytes(b"\x22"+path.read_bytes()[1:])
        self.verify(pin,code=2,status="REJECTED")
    def test_receipt_symlink_rejected(self):
        pin=self.lcd_receipt();(self.root/"alias").symlink_to(self.root/"run",target_is_directory=True)
        self.cli("emu","verify","request.json","alias","--receipt-sha256",pin,status="REJECTED",code=2)
    def test_guide_metadata_and_no_exec(self):
        data=b'<!doctype html><html><head><title>Test</title></head><body><h1>Leyenda gestos</h1><img src="data:image/png;base64,abc"><script>throw 1</script><img src="https://invalid.invalid/a.png"></body></html>'
        f=self.root/"guide.html";f.write_bytes(data)
        m=self.cli("guide","inspect","guide.html",status="INSPECTED")["metadata"]
        self.assertEqual(m["sha256"],sha(data));self.assertEqual(m["heading_count"],1)
        self.assertEqual(m["embedded_image_count"],1);self.assertEqual(m["external_attribute_refs"],1)
        self.assertEqual(m["script_tags"],1);self.assertTrue(m["gesture_legend_detected"])
        self.assertEqual(m["offline_compatibility"],"NOT_CERTIFIED")
        self.assertEqual(f.read_bytes(),data)
    def test_guide_incomplete(self):
        (self.root/"x.html").write_text("<h1>Test</h1>")
        self.cli("guide","inspect","x.html",status="REJECTED",code=2)
    def test_audio_metadata_exact_and_unchanged(self):
        # Silent diagnostic fixture: no original music or audio content.
        f=self.root/"fixture.wav"
        with wave.open(str(f),"wb") as w:
            w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(b"\x00"*400)
        before=f.read_bytes()
        m=self.cli("audio","inspect","fixture.wav",status="INSPECTED")["metadata"]
        self.assertEqual(m["duration_exact"],{"numerator":100,"denominator":48000})
        self.assertEqual(m["sha256"],sha(before));self.assertEqual(f.read_bytes(),before)
    def test_audio_truncated(self):
        f=self.root/"x.wav"
        with wave.open(str(f),"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(44100);w.writeframes(b"\x00"*40)
        f.write_bytes(f.read_bytes()[:-2])
        self.cli("audio","inspect","x.wav",status="REJECTED",code=2)
    def test_path_escape_and_absolute_rejected(self):
        self.cli("guide","inspect","../x.html",status="REJECTED",code=2)
        self.cli("guide","inspect","/etc/passwd",status="REJECTED",code=2)
    def test_input_symlink_and_fifo_rejected(self):
        f=self.root/"a";f.write_bytes(b"x");(self.root/"link").symlink_to(f)
        self.cli("guide","inspect","link",status="REJECTED",code=2)
        os.mkfifo(self.root/"fifo")
        self.cli("guide","inspect","fifo",status="REJECTED",code=2)
    def test_input_hardlink_rejected(self):
        f=self.root/"a";f.write_bytes(b"x");os.link(f,self.root/"hard")
        self.cli("guide","inspect","hard",status="REJECTED",code=2)
    def test_no_backend_fallback_or_unpinned_execution(self):
        # Isolated replica: deliberately change the contract before the CLI is invoked.
        rep=self.root/"replica";(rep/"fm1-nexus").mkdir(parents=True)
        h=rep/"fm1-practice/knowledge-base/emulator/headless";h.mkdir(parents=True)
        shutil.copyfile(CLI,rep/"fm1-nexus/nexus.py")
        (h/"lab_contract.py").write_text("raise RuntimeError('must never execute')")
        self.cli("emu","profiles",status="BLOCKED",code=3,script=rep/"fm1-nexus/nexus.py")
    def test_workspace_required(self):
        r=subprocess.run(PY+[str(CLI),"guide","inspect","x"],capture_output=True,text=True,timeout=10)
        self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)["status"],"REJECTED")

if __name__=="__main__":unittest.main()
