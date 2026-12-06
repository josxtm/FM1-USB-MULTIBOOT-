"""Informe de actividad temporal sin inventar referencias ni secciones musicales."""
import argparse,json,math,os,tempfile,zipfile
from pathlib import Path
from evaluate_neon import validate_archive
from pipeline import check_wav,digest

def event_histogram(rows,duration,seconds=30):
 if not math.isfinite(duration) or duration<=0 or type(seconds) is not int or seconds<=0:raise ValueError('duración o intervalo inválido')
 count=math.ceil(duration/seconds)
 if count>100000:raise ValueError('demasiados intervalos')
 bins=[{'start_seconds':i*seconds,'end_seconds':min((i+1)*seconds,duration),'events':0} for i in range(count)]
 for row in rows:
  onset=row['onset']
  if not math.isfinite(onset) or onset<0 or onset>=duration:raise ValueError('evento fuera de WAV')
  bins[min(int(onset//seconds),count-1)]['events']+=1
 return bins

def summarize(wav,archive):
 metadata=check_wav(wav);sha=digest(wav);archive_sha=digest(archive);duration=metadata['frames']/metadata['sample_rate']
 if Path(archive).stat().st_size>256*1024*1024:raise ValueError('archivo demasiado grande')
 with zipfile.ZipFile(archive) as z:
  names=z.namelist();allowed={'events.json','events.csv','events.mid','midi-provenance.json','rejected-events.json','consensus.json','report.json'}
  if len(names)!=len(set(names)) or set(names)!=allowed or any(i.file_size>64*1024*1024 for i in z.infolist()) or sum(i.file_size for i in z.infolist())>128*1024*1024:raise ValueError('estructura ZIP inválida')
  report,rows,quarantine=validate_archive(z,sha,metadata)
 return {'schema':'FM1-FULL-TRACK-SUMMARY/16E','wav_sha256':sha,'archive_sha256':archive_sha,'wav':metadata,'duration_seconds':duration,'engine':report['engine'],'model_sha256':report.get('model_sha256'),'events':len(rows),'quarantines':quarantine,'midi_exported':report['midi_exported'],'midi_abstained':report['midi_abstained'],'interval_seconds':30,'intervals':event_histogram(rows,duration),'scope':'conteo de emisiones en intervalos cronológicos; no son secciones musicales, aciertos, falsos positivos ni precisión'}

def write_atomic(output,result):
 output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
 tmp=None
 try:
  with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-full-',suffix='.tmp',delete=False) as f:
   tmp=Path(f.name)
   f.write((json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())
   f.flush()
   os.fsync(f.fileno())
  os.link(tmp,output)
 finally:
  if tmp is not None:tmp.unlink(missing_ok=True)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('archive');p.add_argument('--out',required=True);a=p.parse_args();write_atomic(a.out,summarize(a.wav,a.archive))
