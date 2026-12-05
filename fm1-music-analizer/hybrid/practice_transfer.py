"""Exportación documental FM1-PRACTICE-TRANSFER/0; no escribe en ningún dispositivo."""
import argparse,hashlib,json,math,os,tempfile,zipfile
from pathlib import Path
from evaluate_neon import validate_archive
from pipeline import check_wav,digest


def build_events(rows,sample_rate,archive_sha):
 if type(sample_rate) is not int or sample_rate<=0:raise ValueError('frecuencia inválida')
 events=[]
 for index,row in enumerate(rows):
  onset=float(row['onset']);end=float(row['end'])
  if not math.isfinite(onset) or not math.isfinite(end) or onset<0 or end<=onset:raise ValueError('evento inválido')
  # Los tiempos de entrada se conservan; las muestras son una aproximación documentada.
  events.append({'id':f'{archive_sha}:{index}','detected_pitch_midi':row['pitch'],'detected_start_seconds':onset,'detected_end_seconds':end,'detected_start_sample_approx':round(onset*sample_rate),'detected_end_sample_approx':round(end*sample_rate),'command_start':None,'command_end':None,'acoustic_start':None,'acoustic_end':row.get('audible_end'),'midi_note_off':row.get('note_off'),'velocity':row.get('velocity'),'velocity_source':row.get('velocity_source'),'instrument':row.get('instrument'),'instrument_family':row.get('family'),'role':row.get('role'),'role_status':'estimated_or_unknown','confidence':None,'engine':row.get('engine'),'track_id':row.get('track_id')})
 return events


def export(wav,archive,output):
 wav=Path(wav);archive=Path(archive);wav_sha=digest(wav);meta=check_wav(wav);archive_sha=digest(archive)
 if archive.stat().st_size>256*1024*1024:raise ValueError('archivo demasiado grande')
 with zipfile.ZipFile(archive) as z:
  names=z.namelist();allowed={'events.json','events.csv','events.mid','midi-provenance.json','rejected-events.json','consensus.json','report.json'}
  if len(names)!=len(set(names)) or set(names)!=allowed or any(i.file_size>64*1024*1024 for i in z.infolist()) or sum(i.file_size for i in z.infolist())>128*1024*1024:raise ValueError('estructura ZIP inválida o demasiado grande')
  report,rows,quarantined=validate_archive(z,wav_sha,meta)
 events=build_events(rows,meta['sample_rate'],archive_sha)
 payload=(json.dumps({'schema':'FM1-PRACTICE-TRANSFER/0','sample_rate':meta['sample_rate'],'events':events},ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
 manifest={'schema':'FM1-PRACTICE-TRANSFER/0','source':{'wav_sha256':wav_sha,'archive_sha256':archive_sha,'engine':report['engine'],'model_sha256':report.get('model_sha256'),'license':None},'files':{'events.json':{'sha256':hashlib.sha256(payload).hexdigest(),'bytes':len(payload)}},'tempo_map':None,'patterns':None,'acoustic_parameters':None,'quarantined_count':quarantined,'limitations':['detecciones sin corrección automática; fuente y rol pueden ser desconocidos','muestras aproximadas por redondeo; conservar segundos originales','no certifica firmware, preset ni precisión musical'],'confidence':None}
 output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-practice-',delete=False) as f:
  temp=Path(f.name)
  try:
   with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('manifest.json',json.dumps(manifest,ensure_ascii=False,indent=2,allow_nan=False)+'\n');z.writestr('events.json',payload)
   f.flush();os.fsync(f.fileno());os.link(temp,output)
  finally:temp.unlink(missing_ok=True)
 return manifest

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('archive');p.add_argument('--out',required=True);a=p.parse_args();export(a.wav,a.archive,a.out)
