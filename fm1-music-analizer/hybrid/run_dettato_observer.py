"""Run pinned Dettato stage diagnostics locally; no automatic corrections."""
import argparse,json,math,os,tempfile,zipfile
from pathlib import Path
from pipeline import check_wav,digest,filter_audio_support
from dettato_observer import observe

STAGES=('dettato','dettato-evidence','dettato-grouper','dettato-drums')

def compare_stock(tracks,archive,wav_sha,manifest_sha,*,wav_path):
 physical=check_wav(wav_path)
 if digest(wav_path)!=wav_sha:raise ValueError('physical WAV hash mismatch')
 with zipfile.ZipFile(archive) as z:
  if len(z.namelist())!=len(set(z.namelist())) or z.testzip() is not None:raise ValueError('corrupt stock archive')
  report=json.loads(z.read('report.json'));events=json.loads(z.read('events.json'));quarantine=json.loads(z.read('rejected-events.json'))
 if report.get('engine')!='dettato' or report.get('wav_sha256')!=wav_sha or report.get('model_sha256')!=manifest_sha:raise ValueError('stock provenance mismatch')
 raw=[]
 for idx,t in enumerate(tracks):
  for v in t['notes']:
   raw.append(dict(pitch=int(v[2]),onset=float(v[0]),end=float(v[1]),engine='dettato',velocity=int(v[3]),velocity_source='engine_estimated',gm_program=None if t['is_drum'] else int(t['program']),program_source=None if t['is_drum'] else 'engine_predicted',instrument=str(t['name']),role='percussion' if t['is_drum'] else None,track_id=str(idx),model_family='dettato',model_id='dettato-pipeline',model_revision=manifest_sha))
 wav=report.get('wav')
 if not isinstance(wav,dict) or type(wav.get('frames')) is not int or type(wav.get('sample_rate')) is not int:raise ValueError('missing physical WAV metadata')
 if wav!=physical:raise ValueError('declared WAV metadata differs from physical WAV')
 valid,rejected=filter_audio_support(raw,physical['frames'],physical['sample_rate']);observed=[e.export() for e in valid]
 counts=(type(report.get('events')) is int and report['events']==len(events) and type(report.get('rejected_temporal_events')) is int and report['rejected_temporal_events']==len(quarantine))
 valid_equal=observed==events;quarantine_equal=rejected==quarantine;equal=bool(counts and valid_equal and quarantine_equal)
 return {'status':'PASS' if equal else 'FAIL','exact_equal':equal,'raw_count':len(raw),'valid_count':len(valid),'quarantine_count':len(rejected),'stock_count':len(events),'stock_quarantine_count':len(quarantine),'valid_equal':valid_equal,'quarantine_equal':quarantine_equal,'counts_consistent':counts,'note':'exact values, order, original indices and quarantine reasons; no rounding'}

def json_safe(value):
 if isinstance(value,float) and not math.isfinite(value):return repr(value)
 if isinstance(value,dict):return {k:json_safe(v) for k,v in value.items()}
 if isinstance(value,list):return [json_safe(v) for v in value]
 return value

def run(wav,manifest,manifest_sha,output,stock=None):
 wav,manifest,output=map(Path,(wav,manifest,output))
 if output.exists():raise FileExistsError(output)
 meta=check_wav(wav);wav_sha=digest(wav)
 if digest(manifest)!=manifest_sha:raise ValueError('manifest SHA mismatch')
 expected=json.loads(manifest.read_text());needed={f'{stage}/{name}' for stage in STAGES for name in ('config.json','model.safetensors')}
 if set(expected)!=needed or any(digest(manifest.parent/name)!=expected[name] for name in needed):raise ValueError('incomplete or mismatched local weights')
 os.environ['DETTATO_WEIGHTS']=str(manifest.parent.resolve());os.environ['HF_HUB_OFFLINE']='1'
 from dettato import Dettato
 model=Dettato.from_pretrained('cpu');_,trace=observe(model,str(wav))
 if digest(wav)!=wav_sha or check_wav(wav)!=meta:raise ValueError('WAV changed during inference')
 trace.update({'wav_sha256':wav_sha,'wav':meta,'manifest_sha256':manifest_sha})
 trace['stock_comparison']=compare_stock(trace['stock_tracks'],stock,wav_sha,manifest_sha,wav_path=wav) if stock else {'status':'SKIPPED','reason':'no stock archive'}
 output.parent.mkdir(parents=True,exist_ok=True);fd,temp=tempfile.mkstemp(prefix='.fm1-observer-',dir=output.parent)
 try:
  with os.fdopen(fd,'w') as f:json.dump(json_safe(trace),f,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
  os.link(temp,output)
 finally:os.unlink(temp)
 return {'status':trace['stock_comparison']['status'],'raw':len(trace['raw']),'repair':len(trace['repair']),'grouped':len(trace['grouped']),'repair_links':trace['repair_to_raw_identity'],'group_links':trace['group_to_repair_identity']}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('--manifest',required=True);p.add_argument('--sha256',required=True);p.add_argument('--out',required=True);p.add_argument('--stock');a=p.parse_args();result=run(a.wav,a.manifest,a.sha256,a.out,a.stock);print(json.dumps(result,indent=2));return 1 if result['status']=='FAIL' else 0
if __name__=='__main__':raise SystemExit(main())
