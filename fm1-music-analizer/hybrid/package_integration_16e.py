"""Empaqueta código rastreado de un commit exacto; sin maestro, audio ni modelos."""
import argparse,hashlib,json,os,re,subprocess,tempfile,zipfile
from pathlib import Path
PREFIX='fm1-music-analizer/hybrid/'
SUFFIXES={'.py','.json','.md','.txt','.sha256','.html'}
EXCLUDED={'package_rpi4.py'}
LOTS={
 'A':['stability.py','private_integrator.py'],
 'B':['pipeline.py','hybrid.py','event.schema.json'],
 'C':['midi_export.py','csv_run_status.py','practice_transfer.py'],
 'D':['realization.py','resample_audit.py','evaluate_neon.py'],
 'E':['adapters.py','fetch_dettato.py','requirements-dettato-lock.txt','requirements-onnx-lock.txt'],
 'F':['compare_engines.py','comparison_viewer.html','export_candidates.py'],
 'G':['activation_inference.py','bp_onset_owner.py','phase_coh_release.py','proposal_review.py','fmp2.py','fmp2_render.py']}
DOCS=('SCIENTIFIC-TRANSFER-CONTRACTS.md','ATOMIC-RELATED-EDITS-QA-202.json','CALIBRATION-PROVENANCE-DIAGNOSTIC.json','NEON-SKYLINE-RENDER-REPRODUCTION.md','DETTATO-REPAIR-CAUSAL-96-VECTORS.json')

def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args])

def build(commit,output):
 if not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError('se requiere SHA de commit completo')
 output=Path(output)
 if output.exists() or output.is_symlink():raise FileExistsError(output)
 root=Path(__file__).resolve().parents[2];resolved=git(root,'rev-parse','--verify',commit+'^{commit}').decode().strip()
 if resolved!=commit:raise ValueError('commit inválido')
 entries=git(root,'ls-tree','-r','-z',commit,'--',PREFIX).split(b'\0');paths=[]
 for entry in filter(None,entries):
  meta,name=entry.split(b'\t',1);mode,kind,_=meta.decode().split();name=name.decode();relative=Path(name).relative_to(PREFIX)
  if mode not in ('100644','100755') or kind!='blob':continue
  if len(relative.parts)>2 or (len(relative.parts)==2 and relative.parts[0] not in ('tests','tests_heavy')):continue
  if relative.suffix not in SUFFIXES or relative.name in EXCLUDED:continue
  paths.append(name)
 for name in DOCS:paths.append('fm1-music-analizer/docs/'+name)
 data={name:git(root,'show',commit+':'+name) for name in sorted(set(paths))}
 for files in LOTS.values():
  for name in files:
   if PREFIX+name not in data:raise ValueError('falta componente '+name)
 manifest={'schema':'FM1-PRIVATE-INTEGRATION-TRANSFER/16E','source_commit':commit,'master_included':False,'audio_included':False,'models_included':False,'repository_license':'UNSPECIFIED; revisar derechos antes de redistribuir','status':'propuesta; no integrada en maestro','lots':LOTS,'files':{name:{'sha256':hashlib.sha256(value).hexdigest(),'bytes':len(value)} for name,value in data.items()}}
 data['MANIFEST.json']=(json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
 output.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-integration-',delete=False) as f:
  temp=Path(f.name)
  try:
   with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
    for name,value in sorted(data.items()):
     info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,value)
   f.flush();os.fsync(f.fileno());os.link(temp,output)
  finally:temp.unlink(missing_ok=True)
 return hashlib.sha256(output.read_bytes()).hexdigest()

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--commit',required=True);p.add_argument('--out',required=True);a=p.parse_args();print(build(a.commit,a.out))
