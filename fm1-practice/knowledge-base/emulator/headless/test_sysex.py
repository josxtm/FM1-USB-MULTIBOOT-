"""Read-only Felucca editor descriptor over the emulated USB MIDI bus."""
import os, re, unittest
from pathlib import Path
from fm1_lab import shot, FELUCCA_SHA, sha

ROOT=Path(os.environ.get('FM1_LAB_ROOT','/mnt/data/fm1-lab-runtime'))
ENGINE=ROOT/'fm1-emu-0.6.0-linux-x86_64/fm1-live'
FW=Path(os.environ.get('FM1_LAB_FIRMWARE','/mnt/data/felucca-1.8.4.fwsc'))
OUT=ROOT/'evidence'; OUT.mkdir(exist_ok=True)
DESC=bytes.fromhex('f07d464c05001df7')
UNKNOWN=bytes.fromhex('f07d0102f7')
EXPECTED=bytes.fromhex('f07d464c05001d0d0140404010404c454e0000f7')

class SysExTests(unittest.TestCase):
    def test_descriptor_after_unknown(self):
        d,rc=shot(ENGINE,FW,FELUCCA_SHA,OUT,duration=2200,usb=True,keys='',usb_events=((1000,UNKNOWN),(1200,DESC)))
        self.assertEqual(rc,0)
        log=(d/'engine.log').read_text()
        replies=[bytes.fromhex(m) for m in re.findall(r'usb in:\s+([0-9a-f ]+)',log)]
        self.assertEqual(replies,[EXPECTED])
        self.assertIn('2 packets out, 1 in',log)
        self.assertEqual(sha(FW),FELUCCA_SHA)
        print('SysEx evidence:',d, 'response:',replies[0].hex())
if __name__=='__main__': unittest.main(verbosity=2)
