import json
import threading
import unittest
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from enroll_usb import describe,enroll,EnrollmentGateway

TOKEN="x"*40
SELECT={"minilab":"20:0","fm1_a":"21:0","fm1_b":"22:0"}
def sample():
    return ({ep:dict(slot="1-1."+str(i),vid="1234",pid="5678",port="MIDI 1",generation="1")
             for i,ep in enumerate(SELECT.values(),1)},set(),{"20:0"},{"21:0","22:0"})
def payload(snap):
    return {"fingerprint":describe(snap)["fingerprint"],"selection":dict(SELECT)}

class EnrollmentTests(unittest.TestCase):
    def test_valid(self):
        snap=sample();result=enroll(payload(snap),snap)
        self.assertEqual(result["fm1_b"]["slot"],"1-1.3")
        self.assertEqual(set(result["minilab"]),{"slot","vid","pid","port"})
    def test_generation_changed(self):
        snap=sample();p=payload(snap);snap[0]["22:0"]["generation"]="2"
        with self.assertRaisesRegex(ValueError,"topology changed"):enroll(p,snap)
    def test_wrong_direction(self):
        snap=sample();p=payload(snap);p["selection"]["minilab"]="21:0"
        with self.assertRaisesRegex(ValueError,"direction"):enroll(p,snap)
    def test_duplicate_slot(self):
        snap=sample();snap[0]["22:0"]["slot"]="1-1.2"
        with self.assertRaises(ValueError):enroll(payload(snap),snap)
    def test_ambiguous_endpoint(self):
        snap=sample();snap[0]["23:0"]=dict(snap[0]["21:0"])
        with self.assertRaises(ValueError):enroll(payload(snap),snap)
    def test_existing_subscription(self):
        snap=sample();snap[1].add(("99:0","21:0"))
        with self.assertRaisesRegex(ValueError,"subscriptions"):enroll(payload(snap),snap)
    def test_auth_and_export(self):
        snap=sample()
        with EnrollmentGateway(("127.0.0.1",0),TOKEN,lambda:snap) as server:
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            base="http://127.0.0.1:"+str(server.server_port)
            try:
                with self.assertRaises(HTTPError) as e:urlopen(base+"/api/scan",timeout=3)
                self.assertEqual(e.exception.code,401)
                headers={"Authorization":"Bearer "+TOKEN,"Content-Type":"application/json"}
                with urlopen(Request(base+"/api/scan",headers=headers),timeout=3) as response:
                    self.assertEqual(json.load(response)["fingerprint"],describe(snap)["fingerprint"])
                with urlopen(Request(base+"/api/enroll",data=json.dumps(payload(snap)).encode(),headers=headers),timeout=3) as response:
                    self.assertEqual(json.load(response)["bindings"],enroll(payload(snap),snap))
                with self.assertRaises(HTTPError) as e:
                    urlopen(Request(base+"/api/command",data=b"{}",headers=headers),timeout=3)
                self.assertEqual(e.exception.code,404)
            finally:server.shutdown();thread.join(timeout=3)

if __name__=="__main__":unittest.main()
