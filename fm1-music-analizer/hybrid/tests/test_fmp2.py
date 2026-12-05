import base64,hashlib,math,sys,unittest,zlib,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fmp2 import decode_fmp2,encode_fmp2,decode_fvs1
BASE='Rk1QMnja7di5DYBADATAhcKAzrjSqIuf9NCJkGhGcmBZTjZw4KSMV5dKP9f9UV7zq+7z2gcAAPgwigCg6XxqEgNA05GUQQwAAMBP9mTxywZo25LJjQRoW29mSAxn'
MINIMUM='Rk1QMnja7ddBDQAACAOxOcMa0ueCB2lFXHLJTgAAAM54EACNBNBIAADAgwBoJMA/BTeqBHs='
class FMP2Tests(unittest.TestCase):
 def test_transfer_vector_and_roundtrip(self):
  raw=base64.b64decode(BASE);self.assertEqual(hashlib.sha256(raw).hexdigest(),'487d083b90f224fc52c3b4e11e3817263b8ff8e8fa2a91c9ea23fd877bf5fe59')
  m=decode_fmp2(raw);self.assertAlmostEqual(m[0][0][0],1);self.assertAlmostEqual(m[0][0][1],.000251188643151,places=10)
  self.assertAlmostEqual(m[0][2][0],.967891713376021,places=10);self.assertEqual(m[0][3][0],0)
  again=decode_fmp2(encode_fmp2(m))
  self.assertLess(max(abs(a-b) for mat1,mat2 in zip(m,again) for row1,row2 in zip(mat1,mat2) for a,b in zip(row1,row2)),1e-6)
  zeros=decode_fmp2(base64.b64decode(MINIMUM));self.assertTrue(all(v==0 for mat in zeros for row in mat for v in row))
 def test_documented_normal_and_complex(self):
  import re
  path=Path(__file__).resolve().parents[2]/'docs'/'SCIENTIFIC-TRANSFER-CONTRACTS.md';text=path.read_text()
  def vector(name):
   match=re.search(r'\*\*'+name+r':\*\* `([^`]+)`',text);self.assertIsNotNone(match);return base64.b64decode(match.group(1))
  normal=vector('base_normal');self.assertEqual(hashlib.sha256(normal).hexdigest(),'8608635f7d23c547eaa1b33538defb7dda983a4574c50aa6e13dd48dc2266770')
  for matrix in decode_fmp2(normal):
   self.assertAlmostEqual(matrix[10][0],1,places=10);self.assertAlmostEqual(matrix[10][1],.015848931924611134,places=10);self.assertEqual(matrix[9][0],0)
  complex_data=vector('base_complex');self.assertEqual(hashlib.sha256(complex_data).hexdigest(),'2921c1dd13d1fd6e087573ca51b0c8ddf7914a78005c039bd14624447a1fc7a2')
  self.assertAlmostEqual(decode_fmp2(complex_data)[2][3][4],.48774067657986764,places=10)
 def test_documented_fvs_vector(self):
  import re
  path=Path(__file__).resolve().parents[2]/'docs'/'SCIENTIFIC-TRANSFER-CONTRACTS.md'
  match=re.search(r'\*\*velocity_valid:\*\* `([^`]+)`',path.read_text())
  self.assertIsNotNone(match)
  raw=base64.b64decode(match.group(1));self.assertEqual(hashlib.sha256(raw).hexdigest(),'4698cb1531405390020b5038d905762ee431ef58a84ed91a0b3284c5926ac6b2')
  profile=base64.b64decode(BASE);r=decode_fvs1(raw,profile_bytes=profile,profile_sha256=hashlib.sha256(profile).hexdigest(),supplement_sha256=hashlib.sha256(raw).hexdigest())
  self.assertEqual(r['shape_log'][:2],[-4,4]);self.assertEqual(r['level_log'][:2],[-1,.5]);self.assertEqual(r['level_log'][-1],2)
  disabled=raw[:4]+b'\x00'+raw[5:];r=decode_fvs1(disabled,profile_bytes=profile,profile_sha256=hashlib.sha256(profile).hexdigest(),supplement_sha256=hashlib.sha256(disabled).hexdigest());self.assertFalse(r['enabled'])
  with self.assertRaises(ValueError):decode_fvs1(raw,profile_bytes=profile,profile_sha256='0'*64,supplement_sha256=hashlib.sha256(raw).hexdigest())
 def test_malformed_streams(self):
  raw=base64.b64decode(BASE);body=zlib.decompress(raw[4:]);badscale=struct.pack('<I',0x7fc00000)+body[4:]
  invalid=[b'BAD2'+raw[4:],raw[:-1],raw+b'\0',raw[:-1]+bytes([raw[-1]^1]),b'FMP2'+zlib.compress(body+b'\0'),b'FMP2'+zlib.compress(body[:-16]),b'FMP2'+zlib.compress(badscale)]
  for data in invalid:
   with self.subTest(length=len(data)),self.assertRaises(ValueError):decode_fmp2(data)
 def test_supplement_requires_hash_and_rejects_reserved(self):
  x=bytearray(285);x[:4]=b'FVS1';x[4]=1;x[5]=129;x[6]=127;struct.pack_into('<h',x,245,-2048)
  sha=hashlib.sha256(x).hexdigest(); profile=base64.b64decode(BASE); profile_sha=hashlib.sha256(profile).hexdigest();r=decode_fvs1(bytes(x),profile_bytes=profile,profile_sha256=profile_sha,supplement_sha256=sha)
  self.assertEqual(r['shape_log'][:2],[-4,4]);self.assertEqual(r['level_log'][0],-1)
  with self.assertRaises(ValueError):decode_fvs1(bytes(x))
  x[5]=128
  with self.assertRaises(ValueError):decode_fvs1(bytes(x),profile_bytes=profile,profile_sha256=profile_sha,supplement_sha256=hashlib.sha256(x).hexdigest())
