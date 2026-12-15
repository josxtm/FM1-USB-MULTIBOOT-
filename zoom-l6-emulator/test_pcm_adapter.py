import tempfile,unittest,hashlib,wave
from pathlib import Path
import numpy as np
from pcm_adapter import prepare,convert

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.spec=self.source('tone',1,44100,'s16le',1)
    def source(self,name,ch,rate,fmt,lanes):
        path=self.root/name
        x=(np.sin(2*np.pi*300*np.arange(rate)/rate)*0.1)
        x=np.tile(x[:,None],(1,lanes))
        if fmt=='s16le': b=(x*32768).astype('<i2').tobytes()
        elif fmt=='s24le':
            v=(x.flatten()*8388608).astype(np.int32)
            b=np.column_stack([v&255,(v>>8)&255,(v>>16)&255]).astype(np.uint8).tobytes()
        elif fmt=='s32le': b=(x*2147483648).astype('<i4').tobytes()
        else:b=x.astype('<f4').tobytes()
        path.write_bytes(b)
        return dict(channel=ch,path=str(path),sha256=hashlib.sha256(b).hexdigest(),container='raw',format=fmt,rate=rate,lanes=lanes,frames=rate,map=[0] if ch<=2 else [0,lanes-1],gain=.5,offset_frames=0)
    def test_formats(self):
        for i,fmt in enumerate(('s16le','s24le','s32le','f32le'),1):
            s=self.source(fmt,i,44100,fmt,2)
            _,b,r=convert(s);x=np.frombuffer(b,dtype='<f4').reshape(-1,2)
            self.assertEqual(len(x),48000); self.assertTrue(np.allclose(x[:,0],x[:,1]));self.assertAlmostEqual(float(np.max(np.abs(x))),.05,places=3)
    def test_wav(self):
        s=self.spec; path=self.root/'wav';raw=Path(s['path']).read_bytes()
        with wave.open(str(path),'wb') as w:w.setparams((1,2,44100,44100,'NONE',''));w.writeframes(raw)
        s.update(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),container='wav'); self.assertEqual(convert(s)[2]['output_frames'],48000)
    def test_receipt(self):
        o=self.root/'out';r=prepare([self.spec],o);self.assertEqual(r['status'],'PREPARED_NOT_EXECUTED');self.assertEqual(hashlib.sha256((o/'channel-1.f32').read_bytes()).hexdigest(),r['sources'][0]['output_sha256'])
    def test_bad_hash(self):
        self.spec['sha256']='0'*64
        with self.assertRaises(ValueError):prepare([self.spec],self.root/'out')
        self.assertFalse((self.root/'out').exists())
    def test_bad_length(self):
        self.spec['frames']-=1
        with self.assertRaises(ValueError):convert(self.spec)
    def test_bad_mapping(self):
        self.spec['map']=[0,0]
        with self.assertRaises(ValueError):convert(self.spec)
    def test_duplicate(self):
        with self.assertRaises(ValueError):prepare([self.spec,self.spec],self.root/'out')
    def test_offset(self):
        self.spec['offset_frames']=240;_,b,r=convert(self.spec);self.assertEqual(r['output_frames'],48240);self.assertTrue(np.all(np.frombuffer(b,dtype='<f4')[:480]==0))
    def test_existing(self):
        with self.assertRaises(FileExistsError):prepare([self.spec],self.root)
    def test_nonfinite(self):
        s=self.source('f32',3,48000,'f32le',2);p=Path(s['path']);b=bytearray(p.read_bytes());b[:4]=np.array([np.nan],dtype='<f4').tobytes();p.write_bytes(b);s['sha256']=hashlib.sha256(b).hexdigest()
        with self.assertRaises(ValueError):convert(s)

if __name__=='__main__':unittest.main()
