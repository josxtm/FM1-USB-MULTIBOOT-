import ctypes as C, struct as S, unittest, wave, io, os
B=512; N=66583; NAME=b'TEST    WAV'
def fixture(start=0):
 b=bytearray((start+N)*B); o=start*B
 def p(i,v,fmt='I'): S.pack_into('<'+fmt,b,o+i,v)
 p(11,512,'H');p(13,1,'B');p(14,32,'H');p(16,2,'B');p(32,N);p(36,513);p(44,2);p(510,0xaa55,'H');b[o+6*B:o+7*B]=b[o:o+B]
 if start: b[450]=12;S.pack_into('<II',b,454,start,N);S.pack_into('<H',b,510,0xaa55)
 stream=io.BytesIO()
 with wave.open(stream,'wb') as w: w.setparams((1,2,44100,0,'NONE',''));w.writeframes(bytes(range(256))*3)
 data=stream.getvalue(); f=o+32*B;g=f+513*B;r=g+513*B
 for off in (f,g):
  for c,v in [(2,0xfffffff),(3,7),(7,0xfffffff)]: S.pack_into('<I',b,off+4*c,v)
 b[r:r+11]=NAME;b[r+11]=32;S.pack_into('<H',b,r+26,3);S.pack_into('<I',b,r+28,len(data));b[r+B:r+2*B]=data[:B];b[r+5*B:r+5*B+len(data)-B]=data[B:];return b,data
lib=C.CDLL(os.environ.get('FAT_LIB','/tmp/fat_read.so')); read=lib.read_root;read.argtypes=[C.c_void_p,C.c_size_t,C.c_uint,C.c_char_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
def call(b,start=0,cap=4096):
 out=C.create_string_buffer(4096);n=C.c_size_t(999);rc=read((C.c_ubyte*len(b)).from_buffer(b),len(b),start,NAME,out,cap,C.byref(n));return rc,n.value,out.raw[:n.value]
class Tests(unittest.TestCase):
 def test_valid(self):
  for s in (0,2048):
   b,d=fixture(s);self.assertEqual(call(b,s),(0,len(d),d))
 def test_mirror(self):
  b,d=fixture();b[32*B+12]^=1;self.assertEqual(call(b)[:2],(-3,0))
 def test_cycle(self):
  b,d=fixture();
  for f in (32,545): S.pack_into('<I',b,f*B+12,3)
  self.assertEqual(call(b)[:2],(-6,0))
 def test_capacity(self):
  b,d=fixture();self.assertEqual(call(b,cap=10)[:2],(-5,0))
 def test_truncated(self):
  b,d=fixture();self.assertEqual(call(b[:-1])[:2],(-1,0))
 def test_duplicate(self):
  b,d=fixture();r=1058*B;b[r+32:r+64]=b[r:r+32];self.assertEqual(call(b)[:2],(-4,0))
if __name__=='__main__':unittest.main(verbosity=2)
