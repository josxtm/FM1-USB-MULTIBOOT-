import os
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock
from control import RouteMonitor, ControlSocket, request, private_directory
from alsa_bridge import Session
from midi_engine import Engine, Clock, Route

class ControlTests(unittest.TestCase):
    def setUp(self):
        self.out=[]
        self.s=Session(Engine([Route("minilab","fm1_a",1,1)]),Clock(125),
                       lambda d,m:self.out.append((d,m)))
        self.s.start(0,autoplay=False)
    def test_idle_default(self):
        self.s.tick(100)
        self.assertEqual(self.out,[])
        self.assertFalse(self.s.status()["running"])
    def test_start_stop_continue(self):
        self.s.command({"action":"start"},100)
        self.s.tick(100)
        self.assertIn(("fm1_a",(0xFA,)),self.out)
        self.assertIn(("fm1_b",(0xF8,)),self.out)
        with self.assertRaises(ValueError): self.s.command({"action":"start"},200)
        self.s.command({"action":"stop"},200)
        length=len(self.out)
        self.s.tick(100_000_000)
        self.assertEqual(len(self.out),length)
        self.s.command({"action":"stop"},300)
        self.assertEqual(len(self.out),length)
        self.s.command({"action":"continue"},400)
        self.assertIn(("fm1_b",(0xFB,)),self.out)
    def test_bpm_live(self):
        self.s.command({"action":"start"},0)
        self.s.tick(0)
        state=self.s.command({"action":"bpm","bpm":100},10_000_000)
        self.assertEqual(state["bpm"],100)
        self.assertEqual(self.s.clock.deadline(),20_000_000)
        self.s.tick(20_000_000)
        self.assertEqual(self.s.clock.deadline(),45_000_000)
    def test_bad_commands(self):
        for cmd in (None,[],{},{"action":[]},{"action":"shell"},
                    {"action":"start","extra":1},{"action":"bpm","bpm":True},
                    {"action":"bpm","bpm":241},{"action":"bpm","bpm":"125"}):
            with self.subTest(cmd=cmd),self.assertRaises(ValueError):
                self.s.command(cmd,0)
        self.assertEqual(self.out,[])
    def test_panic(self):
        self.s.command({"action":"panic"},0)
        self.assertEqual(self.out,[("fm1_a",(0xB0,64,0)),("fm1_a",(0xB0,123,0))])
    def test_external_master_guard(self):
        s=Session(Engine(master="fm1_a"),Clock(),Mock())
        s.start(0)
        self.assertIsNone(s.status()["bpm"])
        for action in ("start","stop","continue","bpm"):
            cmd={"action":action}
            if action=="bpm": cmd["bpm"]=130
            with self.assertRaises(ValueError): s.command(cmd,0)

class MonitorTests(unittest.TestCase):
    def test_good_then_stale(self):
        now=[0]
        monitor=RouteMonitor(lambda:None,now=lambda:now[0])
        monitor.assert_healthy()
        now[0]=1_000_000_001
        with self.assertRaisesRegex(RuntimeError,"stale"): monitor.assert_healthy()
    def test_fault_latched(self):
        check=Mock(side_effect=[RuntimeError("USB changed"),None])
        monitor=RouteMonitor(check)
        self.assertFalse(monitor.sample())
        self.assertTrue(monitor.sample())
        with self.assertRaisesRegex(RuntimeError,"USB changed"): monitor.assert_healthy()
    def test_background_scan_does_not_block_health(self):
        entered=threading.Event()
        release=threading.Event()
        def scan():
            entered.set()
            release.wait(2)
        monitor=RouteMonitor(scan)
        monitor.start()
        try:
            self.assertTrue(entered.wait(1))
            monitor.assert_healthy()
        finally:
            release.set()
            monitor.close()

@unittest.skipUnless(hasattr(socket,"AF_UNIX"),"requires local Unix sockets")
class SocketTests(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            server=ControlSocket(Path(tmp)/"run")
            result=[]
            t=threading.Thread(target=lambda:result.append(request(Path(tmp)/"run",{"action":"status"})))
            t.start()
            try:
                import time
                deadline=time.monotonic()+1.5
                while t.is_alive() and time.monotonic()<deadline:
                    server.poll(lambda cmd:cmd)
                    t.join(.005)
                self.assertEqual(result,[{"ok":True,"state":{"action":"status"}}])
            finally:
                t.join(2)
                server.close()
            self.assertFalse(server.path.exists())
    def test_second_listener_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            server=ControlSocket(Path(tmp)/"run")
            try:
                with self.assertRaises(OSError): ControlSocket(Path(tmp)/"run")
                self.assertTrue(server.path.exists())
            finally: server.close()
    def test_public_directory_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"run"
            path.mkdir(mode=0o755)
            path.chmod(0o755)
            with self.assertRaises(PermissionError): private_directory(path)
    def test_symlink_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"run"
            path.symlink_to(tmp,target_is_directory=True)
            with self.assertRaises(PermissionError): private_directory(path)

if __name__=="__main__":
    unittest.main()
