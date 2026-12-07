"""Fetch only two public Groove development members; do not commit outputs."""
import argparse,hashlib,json,os,tempfile,wave
from pathlib import Path
from remotezip import RemoteZip

def digest(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('out_dir');p.add_argument('--manifest',default=str(Path(__file__).with_name('GROOVE-DEV-MANIFEST.json')));a=p.parse_args()
 doc=json.loads(Path(a.manifest).read_text());root=Path(a.out_dir)
 if root.exists():raise FileExistsError(root)
 with tempfile.TemporaryDirectory(prefix='.groove-',dir=root.parent) as temp:
  staging=Path(temp)
  with RemoteZip(doc['archive_url']) as z:
   for key,out,sha in [('member_wav','source.wav','member_wav_sha256'),('member_midi','source.mid','member_midi_sha256')]:
    path=staging/out
    with z.open(doc[key]) as src,path.open('xb') as dst:
     for block in iter(lambda:src.read(1024*1024),b''):dst.write(block)
    if digest(path)!=doc[sha]:raise ValueError('member SHA mismatch')
  with wave.open(str(staging/'source.wav'),'rb') as r:
   if doc['crop']['start_s']!=0 or doc['crop']['end_s']!=8:raise ValueError('unsupported crop')
   params=r.getparams();audio=r.readframes(8*r.getframerate())
  with wave.open(str(staging/'clip.wav'),'wb') as w:w.setparams(params);w.writeframes(audio)
  if digest(staging/'clip.wav')!=doc['crop']['sha256']:raise ValueError('crop SHA mismatch')
  root.mkdir(exist_ok=False); published=[]
  try:
   for name in ('source.wav','source.mid','clip.wav'):
    os.link(staging/name,root/name);published.append(root/name)
  except Exception:
   for path in published:path.unlink()
   root.rmdir();raise
 print('verified development data at',root)
if __name__=='__main__':main()
