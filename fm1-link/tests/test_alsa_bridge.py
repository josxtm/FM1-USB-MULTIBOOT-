import unittest
from unittest.mock import Mock
from alsa_bridge import Session, bindings_state, verify_routes, AlsaBridge
from midi_engine import Engine, Route, Clock

def setup(master="internal"):
    return Engine([Route("minilab","fm1_a",1,1),Route("minilab","fm1_b",2,2)],master),Clock(125)

def fixture():
    cfg={r:dict(slot=s,vid="1234",pid="abcd",port="MIDI")
         for r,s in zip(("minilab","fm1_a","fm1_b"),("1-1.1","1-1.2","1-1.3"))}
    devices={ep:dict(cfg[r],generation="1") for r,ep in zip(cfg,("20:0","24:0","28:0"))}
    return cfg,devices

def snap(devices,edges=()):
    return devices,set(edges),set(devices),set(devices)

class SessionTests(unittest.TestCase):
    def test_internal_end_to_end(self):
        e,c=setup()
        messages=[]
        s=Session(e,c,lambda d,m:messages.append((d,m)))
        s.start(0)
        s.tick(0)
        s.receive("minilab",(0x90,60,90),1)
        s.receive("minilab",(0x91,40,90),2)
        s.receive("minilab",(0x80,60,0),3)
        s.tick(20_000_000)
        self.assertEqual(messages,[("fm1_a",(0xFA,)),("fm1_b",(0xFA,)),
            ("fm1_a",(0xF8,)),("fm1_b",(0xF8,)),("fm1_a",(0x90,60,90)),
            ("fm1_b",(0x91,40,90)),("fm1_a",(0x80,60,0)),
            ("fm1_a",(0xF8,)),("fm1_b",(0xF8,))])
        self.assertEqual(s.shutdown(),[])
        self.assertIn(("fm1_a",(0xFC,)),messages)
        self.assertIn(("fm1_b",(0xB1,123,0)),messages)
        length=len(messages)
        s.shutdown()
        s.tick(40_000_000)
        self.assertEqual(len(messages),length)
    def test_external_master_and_timeout(self):
        e,c=setup("fm1_a")
        messages=[]
        s=Session(e,c,lambda d,m:messages.append((d,m)))
        s.start(0)
        s.receive("minilab",(0xFA,),0)
        s.receive("fm1_a",(0xFA,),1)
        s.receive("fm1_a",(0xF8,),20_000_000)
        self.assertEqual(messages,[("fm1_b",(0xFA,)),("fm1_b",(0xF8,))])
        with self.assertRaises(RuntimeError): s.tick(1_020_000_001)
        s.shutdown()
        self.assertIn(("fm1_b",(0xFC,)),messages)
        self.assertNotIn(("fm1_a",(0xFC,)),messages)
    def test_shutdown_continues_after_failure(self):
        e,c=setup()
        out=[]
        def send(d,m):
            if d=="fm1_a" and m==(0xFC,):
                raise OSError("disconnected")
            out.append((d,m))
        s=Session(e,c,send)
        s.start(0)
        self.assertEqual(s.shutdown(),["disconnected"])
        self.assertIn(("fm1_b",(0xFC,)),out)
    def test_late_ticks_no_burst(self):
        e,c=setup()
        out=Mock()
        s=Session(e,c,out)
        s.start(0)
        s.tick(100_000_000)
        self.assertEqual(c.skipped,5)
        self.assertEqual(out.call_count,4)
        s.tick(100_000_000)
        self.assertEqual(out.call_count,4)
    def test_closed_session(self):
        e,c=setup()
        s=Session(e,c,Mock())
        s.shutdown()
        with self.assertRaises(RuntimeError): s.start(0)

class GuardTests(unittest.TestCase):
    def test_direct_path_refused(self):
        cfg,d=fixture()
        e,_=setup()
        state=bindings_state(cfg,snap(d),e)
        with self.assertRaises(RuntimeError):
            verify_routes(snap(d,[("20:0","24:0")]),state,(),set())
    def test_missing_device(self):
        cfg,d=fixture()
        d.pop("24:0")
        with self.assertRaises(ValueError): bindings_state(cfg,snap(d),setup()[0])
    def test_missing_or_changed_subscription(self):
        cfg,d=fixture()
        state=bindings_state(cfg,snap(d),setup()[0])
        expected={("20:0","130:0")}
        verify_routes(snap(d,expected),state,{"130:0"},expected)
        with self.assertRaises(RuntimeError): verify_routes(snap(d),state,{"130:0"},expected)
        with self.assertRaises(RuntimeError): verify_routes(snap(d,expected|{("130:0","99:0")}),state,{"130:0"},expected)
    def test_generation_change(self):
        cfg,d=fixture()
        state=bindings_state(cfg,snap(d),setup()[0])
        new=dict(d,**{"24:0":dict(d["24:0"],generation="2")})
        with self.assertRaises(RuntimeError): verify_routes(snap(new),state,(),set())

class MockAlsaTests(unittest.TestCase):
    def test_virtual_ports_and_messages(self):
        cfg,d=fixture()
        e,c=setup()
        edges=set()
        virtual={}
        class Port:
            def __init__(self,*args): self.sent=[];self.queue=[]
            def ignore_types(self,*args): pass
            def open_virtual_port(self,name):
                self.ep=str(130+len(virtual))+":0"
                virtual[self.ep]=name
            def send_message(self,msg): self.sent.append(msg)
            def get_message(self): return self.queue.pop(0) if self.queue else None
            def close_port(self): pass
        class FakeRtMidi:
            API_LINUX_ALSA=2
            MidiIn=Port
            MidiOut=Port
        def command(*args):
            if args==("-l",):
                return "".join("client "+ep.split(":")[0]+": 'FL' [type=user]\n    0 '"+name+"'\n" for ep,name in virtual.items())
            edges.add(tuple(args))
        bridge=AlsaBridge(cfg,e,FakeRtMidi,lambda:snap(d,edges),command)
        self.assertEqual(len(edges),3)
        bridge.ins["minilab"].queue.append(([0x90,60,100],0))
        s=Session(e,c,bridge.send)
        s.start(0)
        for role,msg in bridge.receive(): s.receive(role,msg,0)
        self.assertIn([0x90,60,100],bridge.outs["fm1_a"].sent)
        self.assertNotIn([0x90,60,100],bridge.outs["fm1_b"].sent)
        edges.add(("20:0","28:0"))
        with self.assertRaises(RuntimeError): bridge.check()
        with self.assertRaises(RuntimeError): bridge.send("fm1_a",(0xF8,))
        bridge.close()

if __name__=="__main__":
    unittest.main()
