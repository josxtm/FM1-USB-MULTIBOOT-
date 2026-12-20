"""Pruebas de documentos únicamente; los ejemplos son ilustrativos, no recibos reales."""
import copy
import json
import unittest
from conform import ROOT, digest, verify

D = ROOT / "examples"
def raw(x):
    return json.dumps(x, sort_keys=True).encode()

def case(n):
    q = (D / (n+".request.json")).read_bytes()
    r = (D / (n+".result.json")).read_bytes()
    return json.loads(q), json.loads(r)

def check(q, r, *args):
    a = raw(q)
    r = dict(r, request_sha256=digest(a))
    return verify(a, raw(r), *args)

class F07(unittest.TestCase):
    def test_examples(self):
        for p in sorted(D.glob("*.request.json")):
            n = p.name.split(".")[0]
            with self.subTest(n=n):
                r = (D / (n+".result.json")).read_bytes()
                self.assertEqual(verify(p.read_bytes(), r, bytes(512) if n=="read" else None),
                                 json.loads(r)["status"])

    def test_reject(self):
        examples = [
            ("describe","q","schema","fm1.usb-storage.request/v2","SCHEMA"),
            ("describe","q","direct_path","/tmp/disk","SCHEMA"),
            ("describe","r","status","DURABLE","SCHEMA"),
            ("describe","r","effective",{"profile":"SYNTHETIC_RW_A","family":"OLD"},"NO_FALLBACK"),
            ("describe","r","capabilities",["usb.storage.synthetic.rw.a"],"CAPABILITY_ESCALATION"),
            ("csw","r","receipt",case("durable")[1]["receipt"],"SCHEMA"),
            ("staged","r","status","READ_VERIFIED","SCHEMA"),
            ("staged","q","profile","staged","SCHEMA"),
            ("hardware","r","error","DENIED","RESERVED"),
            ("original","r","error","DENIED","RESERVED"),
            ("unknown","r","error","DENIED","IDENTITY"),
            ("read","r","request_id","foreign","REQUEST_BINDING"),
            ("recover","r","error","TIMEOUT","SCHEMA"),
        ]
        for n,s,k,val,error in examples:
            with self.subTest(n=n,k=k,val=val):
                q,r=case(n)
                (q if s=="q" else r)[k]=val
                with self.assertRaisesRegex(ValueError,error):
                    check(q,r)

    def test_capture(self):
        q,r=case("read")
        for data in (None,bytes(511),b"x"+bytes(511)):
            with self.subTest(length=None if data is None else len(data)):
                with self.assertRaisesRegex(ValueError,"CAPTURE"):
                    check(q,r,data)

    def test_bounds_and_geometry(self):
        q,r=case("read")
        q["params"]["lba"]=q["medium"]["bytes"]//512
        with self.assertRaisesRegex(ValueError,"OUT_OF_RANGE"):
            check(q,r,bytes(512))
        q["medium"]["bytes"]+=1
        with self.assertRaisesRegex(ValueError,"GEOMETRY"):
            check(q,r,bytes(512))

    def test_readonly(self):
        q,r=case("staged")
        q["profile"]=r["effective"]["profile"]="SYNTHETIC_RO"
        with self.assertRaisesRegex(ValueError,"RO_FENCE"):
            check(q,r)

    def test_conflict_precedence(self):
        q,r=case("unknown")
        q["identity"]["evidence"]="CONFLICT"
        r["error"]="IDENTITY_CONFLICT"
        self.assertEqual(check(q,r),"REJECTED")

    def test_receipt_pins(self):
        q,r=case("durable")
        for key in ("transaction_id","payload_sha256","plan_sha256","view_sha256","medium_sha256","generation"):
            rr=copy.deepcopy(r)
            rr["receipt"][key]={"transaction_id":"foreign","generation":2}.get(key,"0"*64)
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError,"RECEIPT_BINDING"):
                    check(q,rr)

    def test_recover_requires_original_context(self):
        q,_=case("recover")
        w,r=case("durable")
        r["request_id"]=q["request_id"]
        with self.assertRaisesRegex(ValueError,"MISSING_ORIGINAL_CONTEXT"):
            check(q,r)
        self.assertEqual(check(q,r,None,w),"DURABLE")
        w["params"]["transaction_id"]="different"
        with self.assertRaisesRegex(ValueError,"RECEIPT_BINDING"):
            check(q,r,None,w)

    def test_duplicate_keys_nonfinite_and_limits(self):
        for a, err in [(b'{"schema":"x","schema":"y"}',"DUPLICATE_KEY"),(b'{"x":NaN}',"NONFINITE"),(b' '*32769,"DOCUMENT_TOO_LARGE")]:
            with self.subTest(err=err):
                with self.assertRaisesRegex(ValueError,err):
                    verify(a,b"{}")

    def test_hash_does_not_ignore_reserialization(self):
        q=(D/"describe.request.json").read_bytes()
        r=(D/"describe.result.json").read_bytes()
        with self.assertRaisesRegex(ValueError,"REQUEST_BINDING"):
            verify(q+b" ",r)

if __name__ == "__main__":
    unittest.main(verbosity=2)
