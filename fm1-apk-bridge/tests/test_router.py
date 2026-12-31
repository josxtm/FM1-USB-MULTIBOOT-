import json
import unittest
from contract import ContractError
from router import Route, plan_batch
from test_trace_v2 import E

A=Route("A",0,"fm1-a","example-fm1","FM1")
B=Route("B",0,"fm1-b","example-fm1","FM1")
T=Route("T",0,"td3-a","example-td3","TD3")

class RouterTests(unittest.TestCase):
    def plan(self,*events,routes=(A,B,T),limit=64):
        return plan_batch(map(json.dumps,events),run_id="r",session_id="s",routes=routes,max_events=limit)
    def test_three_destinations(self):
        result=self.plan(E,dict(E,device_id="B",seq=2),dict(E,device_id="T",seq=3))
        self.assertEqual([x["instance_id"] for x in result],["fm1-a","fm1-b","td3-a"])
        self.assertEqual([x["backend"] for x in result],["FM1","FM1","TD3"])
    def test_raw_bytes(self):
        event=dict(E,bytes_hex="b07b00")
        self.assertEqual(self.plan(event)[0]["event"],event)
    def test_status(self):
        self.assertEqual(self.plan(E)[0]["status"],"PLANNED_SYNTHETIC_ONLY")
    def test_unknown_route(self):
        with self.assertRaises(ContractError): self.plan(dict(E,device_id="C"))
    def test_duplicate_route(self):
        with self.assertRaises(ContractError): self.plan(E,routes=(A,A))
    def test_duplicate_instance(self):
        with self.assertRaises(ContractError): self.plan(E,routes=(A,Route("B",0,"fm1-a","p","FM1")))
    def test_physical_backend(self):
        with self.assertRaises(ContractError): self.plan(E,routes=(Route("A",0,"physical","p","USB"),))
    def test_real_blocked(self):
        with self.assertRaises(ContractError): self.plan(dict(E,source="REAL_APK_VIRTUAL",transport="android_virtual"))
    def test_rx_blocked(self):
        with self.assertRaises(ContractError): self.plan(dict(E,direction="RX"))
    def test_session_mismatch(self):
        with self.assertRaises(ContractError): self.plan(dict(E,session_id="other"))
    def test_invalid_port(self):
        with self.assertRaises(ContractError): self.plan(E,routes=(Route("A",True,"a","p","FM1"),))
    def test_no_routes(self):
        with self.assertRaises(ContractError): self.plan(E,routes=())
    def test_batch_quota(self):
        with self.assertRaises(ContractError): self.plan(E,dict(E,seq=2),limit=1)
    def test_empty_batch(self):
        self.assertEqual(self.plan(),[])
