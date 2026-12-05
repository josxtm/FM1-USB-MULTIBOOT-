"""Build a reproducible RPi4 prototype ZIP from tracked public sources."""
import argparse,hashlib,json,os,subprocess,tempfile,zipfile
from pathlib import Path

DOCS=('SCIENTIFIC-TRANSFER-CONTRACTS.md','ATOMIC-RELATED-EDITS-QA-202.json','CALIBRATION-PROVENANCE-DIAGNOSTIC.json','NEON-SKYLINE-RENDER-REPRODUCTION.md','DETTATO-REPAIR-CAUSAL-96-VECTORS.json')
ALLOWED={'.py','.md','.json','.txt','.sha256','.html','.sh','.service'}

def build(output):
 root=Path(__file__).resolve().parents[2];module='fm1-music-analizer/hybrid/'
 manifest_path=root/'CANDIDATE-MANIFEST.json'
 if (root/'.git').exists():
  commit=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
  listed=subprocess.check_output(['git','-C',str(root),'ls-files','-z','--',module]).decode().split('\0')
 elif manifest_path.is_file():
  old=json.loads(manifest_path.read_text());commit=old['source_commit']
  for name,meta in old['files'].items():
   path=Path(name)
   if path.is_absolute() or '..' in path.parts or (root/path).is_symlink() or not (root/path).is_file():raise ValueError('unsafe package manifest entry')
   data=(root/path).read_bytes()
   if len(data)!=meta['bytes'] or hashlib.sha256(data).hexdigest()!=meta['sha256']:raise ValueError('package manifest integrity failure')
  listed=[name for name in old['files'] if name.startswith(module)]
 else:raise ValueError('source checkout or verified RPi4 manifest required')
 paths=[]
 for name in filter(None,listed):
  path=Path(name);relative=path.relative_to(module)
  if path.suffix not in ALLOWED or len(relative.parts)>2 or (len(relative.parts)==2 and relative.parts[0] not in ('tests','tests_heavy','rpi4')):continue
  if (root/path).is_symlink() or not (root/path).is_file():raise ValueError('unsafe or missing tracked file: '+name)
  paths.append(name)
 for name in DOCS:
  path=Path('fm1-music-analizer/docs')/name
  if (root/path).is_symlink() or not (root/path).is_file():raise ValueError('missing fixture: '+str(path))
  paths.append(str(path))
 payload={name:(root/name).read_bytes() for name in sorted(set(paths))}
 if module+'rpi4/server.py' not in payload or module+'rpi4/index.html' not in payload:raise ValueError('RPi4 sources must be tracked')
 manifest={'name':'FM1-MUSIC-ANALIZER-RPI4-ARM64','version':'0.4.0-RC2','source_commit':commit,'status':'experimental_arm64_generic_only_no_physical_pi','private_master_included':False,'models_included':False,'automatic_recovery_enabled':False,'files':{name:{'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)} for name,data in payload.items()}}
 payload['CANDIDATE-MANIFEST.json']=(json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
 output=Path(output)
 if output.exists():raise FileExistsError(output)
 output.parent.mkdir(parents=True,exist_ok=True);temp=None
 try:
  with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-rpi4-',delete=False) as f:
   temp=Path(f.name)
   with zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for name,data in sorted(payload.items()):
     info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(0o100755 if name.endswith('.sh') else 0o100644)<<16;z.writestr(info,data)
   f.flush();os.fsync(f.fileno())
  os.link(temp,output)
 finally:
  if temp is not None:temp.unlink(missing_ok=True)
 return hashlib.sha256(output.read_bytes()).hexdigest()

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('output');a=p.parse_args();print(build(a.output))
