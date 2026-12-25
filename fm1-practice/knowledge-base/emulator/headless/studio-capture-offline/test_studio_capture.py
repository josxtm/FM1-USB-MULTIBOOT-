import ast
import json
from pathlib import Path
import struct
import unittest
import zlib
import studio_capture as s

class OfflineTests(unittest.TestCase):
    def setUp(self):
        self.rgb=b'\x11\x55\x99'*(240*240);self.ppm=s.PPM_HEAD+self.rgb;self.png=s.png_rgb(self.rgb)
        self.h=s.digest(self.ppm);self.q=s.digest(self.png)
        self.timeline=f'0\t0\t0\t{self.h}\t{self.q}\n1\t16\t0\t{self.h}\t{self.q}\n'.encode()
        self.log=b'fixture only';self.m={'name':'fixture','engine_sha256':s.ENGINE,'firmware_sha256':s.FIRMWARE,'filter_sha256':s.HISTORICAL_FILTER,'exit':0,'duration':32,'frames':2,'unique_frames':1,'log_sha256':s.digest(self.log),'marks':{'test':16},'command':['INERT NOT AN EXECUTION']}
        self.marks={'test':[1,16,'0',self.h,self.q]}
    def validate(self,m=None, marks=None, timeline=None, log=None,pins=None):
        vals={'receipt':json.dumps(self.m if m is None else m).encode(),'timeline':self.timeline if timeline is None else timeline,'marks':json.dumps(self.marks if marks is None else marks).encode(),'log':self.log if log is None else log};return s.validate_record(vals['receipt'],vals['timeline'],vals['marks'],vals['log'],pins or {k:s.digest(v) for k,v in vals.items()})
    def test_F01_imports_static(self):
        allowed={'hashlib','json','re','struct','zlib','argparse','pathlib','zipfile','studio_capture','io'}
        for name in ['studio_capture.py','historical_parity.py']:
            t=ast.parse(Path(__file__).with_name(name).read_text()); roots=set()
            for node in ast.walk(t):
                if isinstance(node,ast.Import):roots.update(n.name.split('.')[0] for n in node.names)
                if isinstance(node,ast.ImportFrom): roots.add(node.module.split('.')[0])
                if isinstance(node,ast.Call) and isinstance(node.func,ast.Name): self.assertNotIn(node.func.id,{'exec','eval','compile','__import__','getattr'})
            self.assertLessEqual(roots,allowed)
    def test_F02_roundtrip(self): self.assertEqual(s.decode_png(self.png),self.rgb);self.assertEqual(s.check_pair(self.ppm,self.png,self.h,self.q)['rgb_sha256'],s.digest(self.rgb))
    def test_F02_ppm_header(self):
        with self.assertRaises(s.Invalid): s.ppm_rgb(b'P3'+self.ppm[2:])
    def test_F02_ppm_truncated(self):
        with self.assertRaises(s.Invalid): s.ppm_rgb(self.ppm[:-1])
    def test_F02_ppm_trailing(self):
        with self.assertRaises(s.Invalid): s.ppm_rgb(self.ppm+b'x')
    def test_F02_png_crc(self):
        with self.assertRaises(s.Invalid): s.decode_png(self.png[:-1]+bytes([self.png[-1]^1]))
    def test_F02_png_trailing(self):
        with self.assertRaises(s.Invalid): s.decode_png(self.png+b'x')
    def test_F02_png_dimensions(self):
        b=s.PNG_SIG+s.chunk(b'IHDR',struct.pack('>IIBBBBB',241,240,8,2,0,0,0))+self.png[33:]
        with self.assertRaises(s.Invalid): s.decode_png(b)
    def test_F02_png_excess_decoded(self):
        b=s.PNG_SIG+self.png[8:33]+s.chunk(b'IDAT',zlib.compress(b'\0'*(240*721+1)))+s.chunk(b'IEND',b'')
        with self.assertRaises(s.Invalid): s.decode_png(b)
    def test_F02_wrong_pixels(self):
        p=s.png_rgb(b'\0'*s.RGB_BYTES)
        with self.assertRaises(s.Invalid): s.check_pair(self.ppm,p,self.h,s.digest(p))
    def test_F02_wrong_pin(self):
        with self.assertRaises(s.Invalid): s.check_pair(self.ppm,self.png,'0'*64,self.q)
    def test_F02_missing_pin(self):
        with self.assertRaises(s.Invalid): s.check_pin(self.ppm,None)
    def test_F03_timeline_alias(self):
        rows,refs=s.timeline(self.timeline,32,2);self.assertEqual(len(rows),2);self.assertEqual(len(refs),1);self.assertEqual(s.marks_from_times(rows,{'test':16},32),self.marks)
    def test_F03_nonconsecutive_same_rgb(self):
        alt='0'*64; data=f'0\t0\t0\t{self.h}\t{self.q}\n1\t16\t1\t{alt}\t{alt}\n2\t32\t2\t{self.h}\t{self.q}\n'.encode();rows,refs=s.timeline(data,48,3);self.assertEqual(len(refs),3);self.assertEqual(len({r[3] for r in rows}),2)
    def test_F03_bad_ref(self):
        with self.assertRaises(s.Invalid):s.timeline(self.timeline.replace(b'1\t16\t0',b'1\t16\t1'),32,2)
    def test_F03_bad_time(self):
        with self.assertRaises(s.Invalid):s.timeline(self.timeline.replace(b'1\t16',b'1\t17'),32,2)
    def test_F03_missing_frame(self):
        with self.assertRaises(s.Invalid):s.timeline(self.timeline.splitlines()[0]+b'\n',32,2)
    def test_F03_excess_frames(self):
        with self.assertRaises(s.Invalid):s.timeline(self.timeline,40001,2501)
    def test_F03_mark_outside(self):
        rows,_=s.timeline(self.timeline,32,2)
        for t in [-1,32,33,True]:
            with self.subTest(t=t), self.assertRaises(s.Invalid):s.marks_from_times(rows,{'test':t},32)
    def test_F03_event_positive(self):
        b=b'0:HOME,1:HOME^,2:e0:1,3:e0:-1';r=s.inspect_panel_events(b,s.digest(b),32);self.assertEqual(r['event_count'],4);self.assertEqual(r['presses'],1);self.assertEqual(r['releases'],1);self.assertFalse(r['execution_allowed'])
    def test_F03_event_rejections(self):
        for b in (b'4:HOME,2:HOME^',b'0:HOME^',b'0:HOME',b'0:unsupported',b'0:e0:0',b'32:HOME,33:HOME^',b'0:HOME,1:HOME,2:HOME^'):
            with self.subTest(b=b), self.assertRaises(s.Invalid): s.inspect_panel_events(b,s.digest(b),32)
    def test_F03_supplemental(self):
        m={**self.marks,'extra':[0,0,'0',self.h,self.q]};result,_,_=self.validate(marks=m);self.assertEqual(result['supplemental_marks'],1)
    def test_F03_supplemental_invalid(self):
        m={**self.marks,'extra':[0,0,'incorrect',self.h,self.q]}
        with self.assertRaises(s.Invalid):self.validate(marks=m)
    def test_F05_receipt_never_authorizes(self):
        m={**self.m,'admission':'GRANTED','execution_allowed':True,'live_status':'LIVE'};r,_,_=self.validate(m=m);self.assertFalse(r['execution_allowed']);self.assertEqual(r['admission'],'NOT_GRANTED');self.assertEqual(r['live_status'],'UNKNOWN');self.assertFalse(r['runtime_executed']);self.assertEqual(r['provenance'],'NOT_ATTESTED')
    def test_F05_wrong_firmware(self):
        with self.assertRaises(s.Invalid):self.validate(m={**self.m,'firmware_sha256':'0'*64})
    def test_F05_wrong_engine(self):
        with self.assertRaises(s.Invalid):self.validate(m={**self.m,'engine_sha256':'0'*64})
    def test_F05_missing_filter(self):
        m=dict(self.m);del m['filter_sha256']
        with self.assertRaises(s.Invalid):self.validate(m=m)
    def test_F05_failed_exit(self):
        with self.assertRaises(s.Invalid):self.validate(m={**self.m,'exit':1})
    def test_F05_forged_log(self):
        with self.assertRaises(s.Invalid):self.validate(log=b'altered')
    def test_F05_wrong_pin(self):
        with self.assertRaises(s.Invalid):self.validate(pins={k:'0'*64 for k in ('receipt','timeline','marks','log')})
    def test_F05_missing_all_pins(self):
        with self.assertRaises(s.Invalid): self.validate(pins={'receipt':'0'*64})
    def test_F05_duplicate_json(self):
        with self.assertRaises(s.Invalid):s.json_object(b'{"exit":0,"exit":1}')
    def test_F05_missing_mark(self):
        with self.assertRaises(s.Invalid):self.validate(marks={})
    def test_F05_wrong_mark(self):
        with self.assertRaises(s.Invalid):self.validate(marks={'test':[0,0,'0',self.h,self.q]})
    def test_F05_invalid_transition_count(self):
        with self.assertRaises(s.Invalid):self.validate(m={**self.m,'unique_frames':2})
    def test_F05_oversize_log(self):
        with self.assertRaises(s.Invalid): self.validate(log=b"x"*(s.MAX_TEXT+1))
    def test_F05_bool_exit(self):
        with self.assertRaises(s.Invalid):self.validate(m={**self.m,'exit':False})

if __name__=='__main__':unittest.main()
