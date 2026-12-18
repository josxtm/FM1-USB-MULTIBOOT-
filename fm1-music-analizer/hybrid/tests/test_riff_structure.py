import struct,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,soundfile as sf
from pipeline import check_wav

def data_offset(data):
 i=12
 while i<len(data):
  name=data[i:i+4];size=struct.unpack_from('<I',data,i+4)[0]
  if name==b'data':return i,size
  i+=8+size+(size&1)
 raise ValueError('data not found')

class RiffStructureTests(unittest.TestCase):
 def test_five_encodings_and_float_overs(self):
  with tempfile.TemporaryDirectory() as d:
   for fmt,subtype in [('WAV','PCM_16'),('WAV','FLOAT'),('WAV','DOUBLE'),('WAVEX','FLOAT'),('WAVEX','DOUBLE')]:
    with self.subTest(fmt=fmt,subtype=subtype):
     p=Path(d)/'audio.wav';a=np.zeros((41373,2));a[1]=[1.25,-1.25];sf.write(p,a,44100,format=fmt,subtype=subtype)
     self.assertEqual(check_wav(p),{'channels':2,'sample_rate':44100,'frames':41373})
     if subtype!='PCM_16':self.assertEqual(sf.read(p,dtype='float64')[0][1].tolist(),[1.25,-1.25])
 def test_data_overflow_and_partial_frame(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'audio.wav';sf.write(p,np.zeros((100,2)),44100,format='WAV',subtype='FLOAT');original=p.read_bytes();pos,n=data_offset(original)
   for delta in (16,-4):
    b=bytearray(original);struct.pack_into('<I',b,pos+4,n+delta);p.write_bytes(b)
    with self.subTest(delta=delta),self.assertRaises(ValueError):check_wav(p)
 def test_padding_and_extra_chunks(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'audio.wav';sf.write(p,np.zeros((100,2)),44100,format='WAV',subtype='FLOAT');original=p.read_bytes()
   data=b'JUNK'+struct.pack('<I',3)+b'abc\0';b=bytearray(original[:12]+data+original[12:]);struct.pack_into('<I',b,4,len(b)-8);p.write_bytes(b)
   self.assertEqual(check_wav(p)['frames'],100)
   p.write_bytes(b[:-1]);
   with self.assertRaises(ValueError):check_wav(p)
 def test_duplicate_data_and_invalid_alignment(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'audio.wav';sf.write(p,np.zeros((100,2)),44100,format='WAV',subtype='FLOAT');original=p.read_bytes();pos,n=data_offset(original)
   b=bytearray(original+original[pos:pos+8+n]);struct.pack_into('<I',b,4,len(b)-8);p.write_bytes(b)
   with self.assertRaisesRegex(ValueError,'duplicate data'):check_wav(p)
   b=bytearray(original);fmt=b.find(b'fmt ');struct.pack_into('<H',b,fmt+8+12,7);p.write_bytes(b)
   with self.assertRaises(ValueError):check_wav(p)
