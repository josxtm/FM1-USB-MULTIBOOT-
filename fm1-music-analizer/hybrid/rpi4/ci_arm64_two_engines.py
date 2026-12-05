"""Diagnóstico offline: Basic Pitch, Dettato y Basic Pitch en un único servidor."""
import io,json,math,struct,sys,tempfile,threading,time,wave
from pathlib import Path
from server import Jobs,diagnostics

bp_python,bp_model,det_python,det_manifest,result=sys.argv[1:]
engines={'basic-pitch':{'model':bp_model,'sha256':'2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec','python':bp_python},'dettato':{'model':det_manifest,'sha256':'0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52','python':det_python}}
with tempfile.TemporaryDirectory() as d:
 root=Path(d);buf=io.BytesIO();sr=22050
 with wave.open(buf,'wb') as w:
  w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(b''.join(struct.pack('<h',int(5000*math.sin(2*math.pi*220*i/sr)) if sr//4<i<sr*5//4 else 0) for i in range(sr*2)))
 jobs=Jobs(root/'jobs',engines,min_disk=0,min_available=0,max_temp_c=100)
 rows=[]
 for name in ('basic-pitch','dettato','basic-pitch'):
  start=time.monotonic();jid=jobs.submit(name,io.BytesIO(buf.getvalue()),len(buf.getvalue()));jobs.queue.join();row=jobs.items[jid]
  if row['state']!='completed':
   log=(jobs.root/jid/'engine.log').read_text(errors='replace')[-6000:]
   raise RuntimeError(f'{name}: {row["state"]}: {log}')
  if jobs.processes:raise RuntimeError('quedan procesos activos')
  summary=row.get('resumen',{});health=diagnostics(root)
  rows.append({'engine':name,'state':row['state'],'elapsed_seconds':round(time.monotonic()-start,3),'events':summary.get('notas'),'quarantines':summary.get('cuarentenas'),'cgroup_v2':health.get('cgroup_v2')})
 Path(result).write_text(json.dumps({'status':'PASS','conditions':'WAV sintético; procesos secuenciales; inferencia sin red','jobs':rows},indent=2))
