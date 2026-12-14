import json
import tempfile
import unittest
import wave
from pathlib import Path
from td3mo.run import execute, digest

class SessionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.req = self.root/'request.json'
        self.data = {'steps':[{'time':'note','note':36,'slide':True},{'time':'note','note':43,'accent':True},{'time':'tie'},{'time':'rest'}], 'sample_rate':8000, 'bars':2, 'bpm':120, 'sync_ppq':48}
        self.req.write_text(json.dumps(self.data))
    def test_end_to_end(self):
        out = self.root/'session'
        r = execute(self.req,out)
        self.assertEqual(r['samples'],8000)
        self.assertGreater(r['peak_pcm16'],0)
        self.assertFalse(r['hardware_access'])
        self.assertFalse(r['backend']['calibrated'])
        for n,sha in r['artifacts'].items(): self.assertEqual(digest((out/n).read_bytes()),sha)
        t=json.loads((out/'trace.json').read_text())
        self.assertEqual(t['midi_transport'][-1],[8000,252])
        self.assertEqual(len(t['sync_pulse_samples']),96)
        self.assertFalse(t['logical_controls'][-1]['gate'])
        with wave.open(str(out/'audio.wav')) as w: self.assertEqual((w.getnchannels(),w.getframerate(),w.getnframes()),(1,8000,8000))
    def test_repeat_deterministic(self):
        a=execute(self.req,self.root/'a'); b=execute(self.req,self.root/'b')
        self.assertEqual(a,b)
    def test_no_overwrite(self):
        out=self.root/'session'; out.mkdir(); keep=out/'keep'; keep.write_text('original')
        with self.assertRaises(FileExistsError): execute(self.req,out)
        self.assertEqual(keep.read_text(),'original')
    def test_native_no_fallback(self):
        out=self.root/'session'
        with self.assertRaises(FileNotFoundError): execute(self.req,out,'native',self.root/'missing')
        self.assertFalse(out.exists())
    def test_invalid_no_output(self):
        out=self.root/'session'; self.data['steps'][0]['slide']='yes'; self.req.write_text(json.dumps(self.data))
        with self.assertRaises(ValueError): execute(self.req,out)
        self.assertFalse(out.exists())
    def test_sysex_end_to_end(self):
        from td3mo.vendor.commander_protocol import Pattern, Step, Time, encode_pattern, msg_pattern, hexstr
        from td3mo.virtual import VirtualBank, frame, ACK
        pattern=Pattern(steps=[Step(note=0,slide=True),Step(note=7,accent=True),Step(time=Time.TIE),Step(time=Time.REST)]+[Step(time=Time.REST)]*12,length=4)
        msg=bytes(msg_pattern(1,2,encode_pattern(pattern)))
        bank=VirtualBank()
        self.assertEqual(bank.exchange(msg),ACK)
        dump=bank.exchange(frame(0x77,bytes([1,2])))
        self.assertEqual(dump,msg)
        a=execute(self.req,self.root/'a')
        del self.data['steps']; self.data['pattern_message_hex']=hexstr(dump)
        self.req.write_text(json.dumps(self.data))
        b=execute(self.req,self.root/'b')
        self.assertEqual(a['artifacts'],b['artifacts'])
        self.assertEqual(b['pattern_source'],dict(kind='sysex_pattern_message',group=1,slot=2,message_sha256=digest(dump)))
    def test_sysex_invalid(self):
        self.data['pattern_message_hex']='F0F7'; self.req.write_text(json.dumps(self.data))
        with self.assertRaises(ValueError): execute(self.req,self.root/'a')
        del self.data['steps']; self.req.write_text(json.dumps(self.data))
        with self.assertRaises(ValueError): execute(self.req,self.root/'b')
        self.assertFalse((self.root/'a').exists() or (self.root/'b').exists())
