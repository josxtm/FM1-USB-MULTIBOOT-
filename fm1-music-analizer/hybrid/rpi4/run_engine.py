"""Run one engine and verify its ZIP before publishing a job summary."""
import json,os,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from pipeline import run,check_wav,digest
from evaluate_neon import validate_archive

wav,engine,model,sha,output=map(str,sys.argv[1:]);run(wav,model,sha,output,engine=engine)
with zipfile.ZipFile(output) as z:
 names=z.namelist();allowed={'events.json','rejected-events.json','events.csv','events.mid','midi-provenance.json','consensus.json','report.json'}
 if len(names)!=len(set(names)) or set(names)!=allowed or any(i.file_size>64*1024*1024 for i in z.infolist()) or sum(i.file_size for i in z.infolist())>128*1024*1024:raise ValueError('invalid ZIP structure or size')
 report,events,rejected=validate_archive(z,digest(wav),check_wav(wav))
summary={'duracion_segundos':report['wav']['frames']/report['wav']['sample_rate'],'motor':engine,'notas':sum(e.get('role')!='percussion' for e in events),'percusion':sum(e.get('role')=='percussion' for e in events),'cuarentenas':rejected,'abstenciones_midi':report['midi_abstained'],'tiempo_inferencia_segundos':report['inference_seconds'],'wav_sha256':report['wav_sha256'],'modelo_sha256':report['model_sha256'],'estado_cientifico':'Sin referencia: precisión no medida; selección automática bloqueada'}
path=Path(output).with_name('summary.json');tmp=path.with_suffix('.tmp')
with tmp.open('x',encoding='utf8') as f:json.dump(summary,f,ensure_ascii=False,allow_nan=False);f.flush();os.fsync(f.fileno())
os.chmod(tmp,0o600);os.replace(tmp,path)
