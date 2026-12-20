"""Exporta candidatos observados, sin etiquetas ni decisiones; propuesta local para Dot."""
import argparse,json,os,tempfile,zipfile
from pathlib import Path
from evaluate_neon import validate_archive
from pipeline import check_wav,digest
from exact_time import accepted_times, payload as exact_payload


def export(wav,archive,output,*,exact_time=False):
 wav=Path(wav);archive=Path(archive);wav_sha=digest(wav);metadata=check_wav(wav);archive_sha=digest(archive)
 if archive.stat().st_size>256*1024*1024:raise ValueError('archivo demasiado grande')
 with zipfile.ZipFile(archive) as z:
  names=z.namelist();allowed={'events.json','events.csv','events.mid','midi-provenance.json','rejected-events.json','consensus.json','report.json'}
  if len(names)!=len(set(names)) or set(names)!=allowed or any(i.file_size>64*1024*1024 for i in z.infolist()) or sum(i.file_size for i in z.infolist())>128*1024*1024:raise ValueError('estructura ZIP inválida o demasiado grande')
  times=accepted_times(z.read('events.json'),metadata['frames'],metadata['sample_rate']) if exact_time else None
  report,rows,count=validate_archive(z,wav_sha,metadata);quarantine=json.loads(z.read('rejected-events.json'))
 candidates=[]
 for index,row in enumerate(rows):
  candidates.append({'candidate_id':f'{archive_sha}:accepted:{index}','archive_row':index,'wav_sha256':wav_sha,'archive_sha256':archive_sha,'engine':report['engine'],'model_sha256':report.get('model_sha256'),'model_family':row.get('model_family'),'model_id':row.get('model_id'),'model_revision':row.get('model_revision'),'pitch':row.get('pitch'),'onset':row.get('onset'),'end':row.get('end'),'duration':row.get('duration'),'raw_score':row.get('raw_score'),'track_id':row.get('track_id'),'role':row.get('role'),'stage':'unknown_stock_output','quarantine':False,'reason':None,'relations':None,'reference_scope':None,'confidence':None})
 for row in quarantine:
  raw=row['raw'];idx=row['event_index']
  candidates.append({'candidate_id':f'{archive_sha}:quarantine:{idx}','archive_row':idx,'wav_sha256':wav_sha,'archive_sha256':archive_sha,'engine':report['engine'],'model_sha256':report.get('model_sha256'),'model_family':raw.get('model_family'),'model_id':raw.get('model_id'),'model_revision':raw.get('model_revision'),'pitch':raw.get('pitch'),'onset':raw.get('onset'),'end':raw.get('end'),'duration':raw.get('duration'),'raw_score':raw.get('raw_score'),'track_id':raw.get('track_id'),'role':raw.get('role'),'stage':'unknown_stock_output','quarantine':True,'reason':row['reason'],'relations':None,'reference_scope':None,'confidence':None})
 result={'schema':'FM1-CANDIDATE-EXPORT-PROPOSAL/0','status':'propuesta de ingeniería; no es contrato científico aceptado ni etiqueta de verdad','source':{'wav_sha256':wav_sha,'archive_sha256':archive_sha,'quarantine_count':count},'candidates':candidates}
 # Exact mode is opt-in. The output bytes, not this legacy Python result, are authoritative.
 payload=exact_payload(result,times) if exact_time else (json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
 if exact_time and (digest(wav)!=wav_sha or digest(archive)!=archive_sha):raise ValueError('source changed during export')
 output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-candidates-',delete=False) as f:
  temp=Path(f.name)
  try:f.write(payload);f.flush();os.fsync(f.fileno());os.link(temp,output)
  finally:temp.unlink(missing_ok=True)
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('archive');p.add_argument('--out',required=True);p.add_argument('--exact-time',action='store_true',help='experimental D02.1 guard; synthetic review only');a=p.parse_args();export(a.wav,a.archive,a.out,exact_time=a.exact_time)
