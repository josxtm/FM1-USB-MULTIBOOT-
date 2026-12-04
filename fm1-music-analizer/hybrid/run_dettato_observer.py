"""Run pinned Dettato stage diagnostics locally; no automatic corrections."""
import argparse,json,os,tempfile,zipfile
from pathlib import Path
from pipeline import check_wav,digest
from dettato_observer import observe

STAGES=('dettato','dettato-evidence','dettato-grouper','dettato-drums')

def compare_stock(tracks,archive,wav_sha,manifest_sha):
 with zipfile.ZipFile(archive) as z:
  if z.testzip() is not None:raise ValueError('corrupt stock archive')
  report=json.loads(z.read('report.json'));events=json.loads(z.read('events.json'))
 if report.get('engine')!='dettato' or report.get('wav_sha256')!=wav_sha or report.get('model_sha256')!=manifest_sha:raise ValueError('stock provenance mismatch')
 observed=[(float(v[0]),float(v[1]),int(v[2]),int(v[3]),bool(t['is_drum']),None if t['is_drum'] else int(t['program']),str(t['name'])) for t in tracks for v in t['notes']]
 expected=[(e['onset'],e['end'],e['pitch'],e['velocity'],e['role']=='percussion',e['gm_program'],e['instrument']) for e in events]
 return {'status':'PASS' if observed==expected else 'FAIL','exact_equal':observed==expected,'observed_count':len(observed),'stock_count':len(expected),'note':'exact values and ordering; no rounding'}

def run(wav,manifest,manifest_sha,output,stock=None):
 wav,manifest,output=map(Path,(wav,manifest,output))
 if output.exists():raise FileExistsError(output)
 meta=check_wav(wav);wav_sha=digest(wav)
 if digest(manifest)!=manifest_sha:raise ValueError('manifest SHA mismatch')
 expected=json.loads(manifest.read_text());needed={f'{stage}/{name}' for stage in STAGES for name in ('config.json','model.safetensors')}
 if set(expected)!=needed or any(digest(manifest.parent/name)!=expected[name] for name in needed):raise ValueError('incomplete or mismatched local weights')
 os.environ['DETTATO_WEIGHTS']=str(manifest.parent.resolve());os.environ['HF_HUB_OFFLINE']='1'
 from dettato import Dettato
 model=Dettato.from_pretrained('cpu');_,trace=observe(model,str(wav));trace.update({'wav_sha256':wav_sha,'wav':meta,'manifest_sha256':manifest_sha})
 trace['stock_comparison']=compare_stock(trace['stock_tracks'],stock,wav_sha,manifest_sha) if stock else {'status':'SKIPPED','reason':'no stock archive'}
 output.parent.mkdir(parents=True,exist_ok=True);fd,temp=tempfile.mkstemp(prefix='.fm1-observer-',dir=output.parent)
 try:
  with os.fdopen(fd,'w') as f:json.dump(trace,f,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
  os.link(temp,output)
 finally:os.unlink(temp)
 return {'status':trace['stock_comparison']['status'],'raw':len(trace['raw']),'repair':len(trace['repair']),'grouped':len(trace['grouped']),'repair_links':trace['repair_to_raw_identity'],'group_links':trace['group_to_repair_identity']}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('--manifest',required=True);p.add_argument('--sha256',required=True);p.add_argument('--out',required=True);p.add_argument('--stock');a=p.parse_args();result=run(a.wav,a.manifest,a.sha256,a.out,a.stock);print(json.dumps(result,indent=2));return 1 if result['status']=='FAIL' else 0
if __name__=='__main__':raise SystemExit(main())
