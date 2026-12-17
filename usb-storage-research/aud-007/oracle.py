#!/usr/bin/env python3
"""AUD-007 evidence oracle, test records only. Never starts emulator or admits a run."""
import hashlib
import unittest
from copy import deepcopy

FLASH = {"OLD":"856014", "NEW":"B36014"}
PINS = ("firmware","engine","worker","runtime","medium","policy","input_schedule")
LIMITS = ("core0","core1","wall_ms","rss_bytes","trace_bytes","processes")


def digest(b):
    return hashlib.sha256(b).hexdigest()


def hex64(s):
    return type(s) is str and len(s)==64 and all(ch in "0123456789abcdef" for ch in s)


def check(p, r):
    # Both records are already normalized from trusted test evidence. This
    # evaluator authenticates neither a receipt nor the reporter of a trace.
    if p.get("scope")!="synthetic-audit" or r.get("scope")!="synthetic-audit":
        return "TEST_ONLY"
    f=p.get("flash")
    if type(f) is not str or f not in FLASH or r.get("flash")!=f or r.get("rdid")!=FLASH[f]:
        return "FLASH"
    if not p.get("basis") or r.get("fallback") is not False:
        return "FLASH"
    pins=p.get("pins",{})
    if set(pins)!=set(PINS) or not all(hex64(h) for h in pins.values()) or r.get("pins")!=pins:
        return "PIN"
    if r.get("boot")!=p.get("boot") or not p.get("boot"):
        return "BOOT"
    if not all(r.get(k) is True for k in ("network_denied","device_absent","root_ro","neighbor_denied","no_inherited_access")):
        return "ISOLATION"
    if r.get("commits")!=[] or r.get("changed")!=[] or not all(r.get(k) is True for k in
            ("nor_denied_pre_effect","usb_denied_pre_effect","persistence_denied")):
        return "WRITE"
    if set(p.get("limits",{}))!=set(LIMITS) or set(r.get("observed",{}))!=set(LIMITS):
        return "LIMIT"
    for k in LIMITS:
        cap=p["limits"][k]
        val=r["observed"][k]
        if type(cap) is not int or type(val) is not int or not 0<=val<=cap or cap<=0:
            return "LIMIT"
    if r.get("termination")!="COMPLETED" or r.get("tree_empty") is not True:
        return "STOP"
    role=r.get("transition",{})
    keys=("computer","event","consumer","host_mmio","enumerate","wav_verified")
    steps=[role.get(k) for k in keys]
    if not all(type(v) is int and v>=0 for v in steps) or len(set(steps))!=len(keys) or steps!=sorted(steps):
        return "TRANSITION"
    if (r.get("action")!=p.get("action") or not isinstance(p.get("action"),str) or
        r.get("same_cpu") is not True or r.get("synthetic_trigger") is not False):
        return "TRANSITION"
    if r.get("payloads")!=p.get("payloads") or not p.get("payloads"):
        return "PAYLOAD"
    return "SYNTHETIC_EVIDENCE_CONSISTENT"


def stopped(r, cause):
    # Failure evidence cannot be promoted merely because the exit was nonzero.
    return ("BOUNDED_STOP" if r.get("scope")=="synthetic-audit" and
            r.get("termination")==cause and r.get("tree_empty") is True and
            r.get("success_receipt") is False and r.get("commits")==[] and
            r.get("changed")==[] else "STOP_UNQUALIFIED")


def fixture(f):
    plan={"scope":"synthetic-audit","flash":f,"basis":"designated test virtual fixture",
          "pins":{k:digest(("audit-only:"+k).encode()) for k in PINS},
          "boot":{"entry":"test:explicit","usr":"test:sealed","sfc":"test:explicit"},
          "limits":dict(zip(LIMITS,(100,100,1000,10000,500,2),strict=True)),
          "action":"test:virtual-panel-STICK","payloads":{"TONEB.WAV":digest(b"test payload")}}
    actual=deepcopy(plan)
    actual.update(rdid=FLASH[f],fallback=False,network_denied=True,device_absent=True,
                  root_ro=True,neighbor_denied=True,no_inherited_access=True,commits=[],changed=[],
                  nor_denied_pre_effect=True,usb_denied_pre_effect=True,persistence_denied=True,
                  termination="COMPLETED",tree_empty=True,
                  observed=dict(zip(LIMITS,(87,52,800,8192,330,1),strict=True)),same_cpu=True,
                  synthetic_trigger=False,transition=dict(zip(
                     ("computer","event","consumer","host_mmio","enumerate","wav_verified"),
                     (4,8,11,15,20,99),strict=True)))
    return plan,actual


class Controls(unittest.TestCase):
    def test_explicit_profiles(self):
        for f in FLASH:
            with self.subTest(f=f):
                self.assertEqual(check(*fixture(f)),"SYNTHETIC_EVIDENCE_CONSISTENT")
    def test_wrong_profile(self):
        for p,r in [("OLD","NEW"),("NEW","OLD")]:
            a,b=fixture(p)
            b["rdid"]=FLASH[r]
            self.assertEqual(check(a,b),"FLASH")
        a,b=fixture("OLD")
        a["flash"]="UNKNOWN"
        self.assertEqual(check(a,b),"FLASH")
    def test_fallback(self):
        a,b=fixture("NEW")
        b["fallback"]=True
        self.assertEqual(check(a,b),"FLASH")
    def test_identity_change(self):
        for key in PINS:
            a,b=fixture("OLD")
            b["pins"][key]=digest(("audit-only:"+key+"X").encode())
            self.assertEqual(check(a,b),"PIN")
    def test_boot_mismatch(self):
        for field in ("entry","usr","sfc"):
            a,b=fixture("OLD")
            b["boot"][field]="default"
            self.assertEqual(check(a,b),"BOOT")
    def test_isolation_controls(self):
        for field in ("network_denied","device_absent","root_ro","neighbor_denied","no_inherited_access"):
            a,b=fixture("NEW")
            b[field]=False
            self.assertEqual(check(a,b),"ISOLATION")
    def test_effect_not_just_identical_end_bytes(self):
        for field in ("nor_denied_pre_effect","usb_denied_pre_effect","persistence_denied"):
            a,b=fixture("NEW")
            b[field]=False
            self.assertEqual(b["changed"],[])
            self.assertEqual(check(a,b),"WRITE")
        a,b=fixture("NEW")
        b["commits"]=["NOR_WRITE"]
        self.assertEqual(check(a,b),"WRITE")
    def test_each_limit_and_exits(self):
        for k in LIMITS:
            a,b=fixture("OLD")
            b["observed"][k]=a["limits"][k]+1
            self.assertEqual(check(a,b),"LIMIT")
            b["observed"][k]=True
            self.assertEqual(check(a,b),"LIMIT")
        for cause in ("STEP_CORE0","STEP_CORE1","TIMEOUT","MEMORY","TRACE_LIMIT","PROCESS_LIMIT"):
            _,b=fixture("OLD")
            b.update(termination=cause,success_receipt=False)
            self.assertEqual(stopped(b,cause),"BOUNDED_STOP")
            b["tree_empty"]=False
            self.assertEqual(stopped(b,cause),"STOP_UNQUALIFIED")
    def test_role_causality(self):
        for k,v in (("same_cpu",False),("synthetic_trigger",True),("action","host.forced")):
            a,b=fixture("OLD")
            b[k]=v
            self.assertEqual(check(a,b),"TRANSITION")
        a,b=fixture("OLD")
        b["transition"]["host_mmio"]=1
        self.assertEqual(check(a,b),"TRANSITION")
    def test_bad_wav(self):
        a,b=fixture("NEW")
        b["payloads"]["TONEB.WAV"]=digest(b"wrong payload")
        self.assertEqual(check(a,b),"PAYLOAD")
    def test_no_original_authority(self):
        a,b=fixture("NEW")
        b["scope"]="original"
        self.assertEqual(check(a,b),"TEST_ONLY")


if __name__=="__main__":
    unittest.main(verbosity=2)
