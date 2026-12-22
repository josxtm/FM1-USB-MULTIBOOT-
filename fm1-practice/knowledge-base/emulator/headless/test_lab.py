import json, os, sys, time, unittest
from pathlib import Path
from fm1_lab import Session, shot, FELUCCA_SHA, sha
ROOT=Path(os.environ.get('FM1_LAB_ROOT','/mnt/data/fm1-lab-runtime'))
ENGINE=ROOT/'fm1-emu-0.6.0-linux-x86_64/fm1-live'
FW=Path(os.environ.get('FM1_LAB_FIRMWARE','/mnt/data/felucca-1.8.4.fwsc'))
OUT=ROOT/'evidence'; OUT.mkdir(exist_ok=True)
class LabTests(unittest.TestCase):
    def test_digest_gate(self):
        with self.assertRaises(ValueError): Session(ENGINE,FW,'0'*64,OUT)
    def test_sessions(self):
        with Session(ENGINE,FW,FELUCCA_SHA,OUT) as a, Session(ENGINE,FW,FELUCCA_SHA,OUT) as b:
            time.sleep(2)
            self.assertFalse(a.call('getInfo')['halted']); self.assertFalse(b.call('getInfo')['halted'])
            h1=a.call('lcdHash')['hash']; h2=b.call('lcdHash')['hash']
            a.lcd(); self.assertEqual((a.directory/'lcd.derived.rgb565').stat().st_size,115200)
            a.call('pressButton',id=7,ms=100); time.sleep(.5)
            self.assertNotEqual(a.call('lcdHash')['hash'],h1); self.assertEqual(b.call('lcdHash')['hash'],h2)
            with self.assertRaises(ValueError): a.call('hardwareTransmit')
            with self.assertRaises(RuntimeError): a.call('pressButton',id=999,ms=100)
        for s in (a,b):
            r=json.loads((s.directory/'rpc.json').read_text()); self.assertTrue(r['graceful']); self.assertEqual(r['exit'],0)
            self.assertEqual((s.directory/'flash.bin').stat().st_size,1048576)
        self.assertNotEqual(a.directory,b.directory)
    def test_usb(self):
        d,rc=shot(ENGINE,FW,FELUCCA_SHA,OUT,usb=True); self.assertEqual(rc,0)
        log=(d/'engine.log').read_text(); self.assertIn('configured: "Felucca"',log); self.assertIn('0 empty, 0 of them underruns',log); self.assertIn('2 packets out, 0 in',log)
        self.assertGreater((d/'usb.raw').stat().st_size,0); self.assertTrue((d/'work/lcd.ppm').is_file()); self.assertEqual(len(list((d/'frames').glob('*.ppm'))),175)
        self.assertEqual(sha(FW),FELUCCA_SHA)
if __name__=='__main__': unittest.main(verbosity=2)
