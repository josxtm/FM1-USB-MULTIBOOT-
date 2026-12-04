import base64,hashlib,re,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fmp2 import decode_fmp2,decode_fvs1
from fmp2_render import render_pcm16,fvs_stage,render_fvs_stage_pcm,apply_fvs1_safe,pcm16_wav,render_fvs1_whole
class RendererTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  text=(Path(__file__).resolve().parents[2]/'docs'/'SCIENTIFIC-TRANSFER-CONTRACTS.md').read_text()
  cls.get=staticmethod(lambda n:base64.b64decode(re.search(r'\*\*'+n+r':\*\* `([^`]+)`',text).group(1)))
 def test_pcm_vectors_and_complex_checkpoints(self):
  for name,p,g,expected in [('base_minimum',53,.46,'4f7988030a00d082fe445e00a2ac5dab502300ff1b80e8592dd569867b60ef74'),('base_normal',53,.46,'7c6d23047c9f4e0b694a35792170201022fb7ed954255b2d585ed752f42ddc9e'),('base_valid',48,.19,'4f7988030a00d082fe445e00a2ac5dab502300ff1b80e8592dd569867b60ef74')]:
   pcm,_=render_pcm16(decode_fmp2(self.get(name)),p,g);self.assertEqual(hashlib.sha256(pcm).hexdigest(),expected)
  import numpy as np
  pcm,meta=render_pcm16(decode_fmp2(self.get('base_complex')),60,.72);a=np.frombuffer(pcm,dtype='<i2')
  self.assertEqual(a[[1762,2011,3201]].tolist(),[-11410,-373,2534]);self.assertEqual(max(abs(a.astype(int))),32275)
  self.assertEqual(hashlib.sha256(pcm).hexdigest(),'4d6a43ffce62319b2c60da5e256e1f14cb2672a2261ce424f92d04fe637d2d6b')
 def test_off_grid_gate_hashes(self):
  cases=[('base_complex',49,.197321,'8288b9540151a3c4577d4542f1fe0bd1630479af0b4cf48b2e097be6dbd23485'),('base_complex',55,.47123,'a9a271c7ddc9c35063aab1e911b10da5ebd0ccbfbfc2867ed72503a6be57022a'),('base_complex',64,.897123,'f30a4c430ae01d17555cb56db89a6e62d3462799a474c1c5417b045cb0f0bb67'),('base_normal',52,.421875,'f8ab04875cc893a7704e030b8456c0958a6442468f603fa0530676ec9737e8cd')]
  for name,pitch,gate,expected in cases:
   with self.subTest(name=name,pitch=pitch,gate=gate):
    pcm,_=render_pcm16(decode_fmp2(self.get(name)),pitch,gate)
    self.assertEqual(hashlib.sha256(pcm).hexdigest(),expected)
 def test_fvs_stage_and_fallback(self):
  raw=self.get('velocity_valid');base=self.get('base_valid');sha=lambda x:hashlib.sha256(x).hexdigest()
  supp=decode_fvs1(raw,profile_bytes=base,profile_sha256=sha(base),supplement_sha256=sha(raw)); amplitudes=[.3,.4]+[0]*10
  out,status=fvs_stage(supp,amplitudes,48,25,0,chain_verified=True,calibration_norm=.1,max_cosine_change=.01)
  self.assertEqual(status,'shape_and_level');self.assertEqual(sha(render_fvs_stage_pcm(out,48,0)),'28b4c12cb149b2f3fe1ccf0e252542d9f9f6e6f80234e2b295375e8f5d1d798c')
  fallback,status=fvs_stage(supp,amplitudes,48,25,0);self.assertEqual(status,'abstained');self.assertEqual(list(fallback),amplitudes)
  disabled=raw[:4]+b'\0'+raw[5:];supp=decode_fvs1(disabled,profile_bytes=base,profile_sha256=sha(base),supplement_sha256=sha(disabled));out,status=fvs_stage(supp,amplitudes,48,25,0,chain_verified=True,calibration_norm=.1,max_cosine_change=.01)
  self.assertEqual(status,'scalar_only');self.assertEqual(sha(render_fvs_stage_pcm(out,48,0)),'49f619aa3d78793373affaaa9f2eace27a1fe16da67e7bc3d65417872ba0d894')
 def test_transfer_fvs_stage_vectors(self):
  raw=self.get('velocity_valid');base=self.get('base_valid');sha=lambda x:hashlib.sha256(x).hexdigest();amplitudes=[.3,.4]+[0]*10
  def sup(payload):return decode_fvs1(payload,profile_bytes=base,profile_sha256=sha(base),supplement_sha256=sha(payload))
  active=sup(raw);disabled=sup(raw[:4]+b'\0'+raw[5:]);allow={'chain_verified':True,'calibration_norm':.1,'max_cosine_change':.01}
  cases=[(active,48,25,0,allow,'28b4c12cb149b2f3fe1ccf0e252542d9f9f6e6f80234e2b295375e8f5d1d798c'),(active,54,37,0,allow,'78031df905721ed9aa2cbd6613a8e0f73c9ae409dc302f20a39562007ea5debb'),(active,60,124,1,allow,'3ea41f4fee6bb95ded3e57460bff0968f3b9551805be9040d266e5b0cc8e5b44'),(disabled,48,25,0,allow,'49f619aa3d78793373affaaa9f2eace27a1fe16da67e7bc3d65417872ba0d894'),(active,48,25,0,{},'bfb06b64b3e21f5ab9d87f01ccb88fdf3e246636fbc6cd7abee925e2e198c899'),(active,47,25,0,allow,'3b10e8bb9311b880515b8393d9408fd78f6bf37154a01354fbe389b94a0264d2'),(active,48,125,0,allow,'bfb06b64b3e21f5ab9d87f01ccb88fdf3e246636fbc6cd7abee925e2e198c899')]
  for supplement,pitch,velocity,stage,conditions,expected in cases:
   with self.subTest(pitch=pitch,velocity=velocity,stage=stage):
    out,_=fvs_stage(supplement,amplitudes,pitch,velocity,stage,**conditions)
    self.assertEqual(sha(render_fvs_stage_pcm(out,pitch,stage)),expected)
  with self.assertRaises(ValueError):decode_fvs1(raw,profile_bytes=base,profile_sha256='0'*64,supplement_sha256=sha(raw))
  out,status=apply_fvs1_safe(raw,base,'0'*64,sha(raw),amplitudes,48,25,0,base_velocity=80,**allow)
  self.assertEqual(status,'abstained');self.assertEqual(sha(render_fvs_stage_pcm(out,48,0)),'bfb06b64b3e21f5ab9d87f01ccb88fdf3e246636fbc6cd7abee925e2e198c899')
  for payload,base_velocity in [(raw,100),(b'bad',80)]:
   out,status=apply_fvs1_safe(payload,base,sha(base),sha(payload),amplitudes,48,25,0,base_velocity=base_velocity,**allow)
   self.assertEqual(status,'abstained');self.assertEqual(list(out),amplitudes)
 def test_wav_roundtrip(self):
  import io,wave
  pcm,_=render_pcm16(decode_fmp2(self.get('base_normal')),53,.46)
  with wave.open(io.BytesIO(pcm16_wav(pcm)),'rb') as wav:
   self.assertEqual((wav.getnchannels(),wav.getsampwidth(),wav.getframerate()),(1,2,16000));self.assertEqual(wav.readframes(32000),pcm)
  with self.assertRaises(ValueError):pcm16_wav(pcm[:-1])
 def test_whole_fvs1_vectors(self):
  base=self.get('base_complex');raw=self.get('velocity_valid');disabled=raw[:4]+b'\0'+raw[5:];sha=lambda x:hashlib.sha256(x).hexdigest()
  allow={'supplement_bytes':raw,'profile_sha256':sha(base),'supplement_sha256':sha(raw),'voice_verified':True,'chain_verified':True,'base_velocity':80,'calibration_norm':.5,'max_cosine_change':.01}
  basehash='6e149695aa4c026fd1687b698eb9cd078169db365f90001505b4cd61ebfdf4ba'
  cases=[(48,25,.46,{},'09219e5764839b3c1d14f31e23522b23c4776ca564dcac6ebb35c86c0e8f5471'),(48,25,.46,{'supplement_bytes':disabled,'supplement_sha256':sha(disabled)},'0f34760f4404e74774d621098add92396966eb77ae98e0145d27995ec9c4bee4'),(48,25,.46,{'supplement_bytes':None},basehash),(54,37,.50,{},'781d765ad04dda3072190c505ef676a86196c5984df6c3eb25fbf5b0a8dc98b3'),(60,124,.72,{},'92122a72a7057847e22748426675aded27df779889bddd5a63a6fde074f45ba0'),(48,25,.46,{'voice_verified':False},basehash),(48,25,.46,{'chain_verified':False},basehash),(48,25,.46,{'profile_sha256':'0'*64},basehash),(48,25,.46,{'supplement_sha256':'0'*64},basehash),(48,125,.46,{},basehash),(48,None,.46,{},basehash),(48,25,.46,{'base_velocity':100},basehash),(47,25,.46,{},'7d3b7809cb951d2a93e391cbbf718e67f51b27da340dde15ae6c025b2f640ffb'),(48,25,.19,{},'e8e5620eaa1561c76bcad8ec46e121e447e1c095f42359c4b48fcf710a61eebd')]
  for pitch,velocity,gate,changes,expected in cases:
   with self.subTest(pitch=pitch,velocity=velocity,gate=gate,changes=changes):
    pcm,_=render_fvs1_whole(base,pitch,gate,velocity,**{**allow,**changes})
    self.assertEqual(len(pcm),64000);self.assertEqual(sha(pcm),expected)
  import numpy as np
  for changes,expected in [({},[3551,297,6649,-143,-11176,-19673]),({'supplement_bytes':disabled,'supplement_sha256':sha(disabled)},[3551,-1537,6649,-143,-11176,-19673]),({'supplement_bytes':None},[3644,521,6824,-147,-7041,-20189])]:
   pcm,_=render_fvs1_whole(base,48,.46,25,**{**allow,**changes})
   self.assertEqual(np.frombuffer(pcm,dtype='<i2')[[2496,2656,3456,4352,4512,5632]].tolist(),expected)
