"""Comparación diagnóstica de motores: nunca edita ni selecciona una transcripción."""
import argparse,bisect,json,math,os,tempfile,zipfile
from pathlib import Path
from evaluate_neon import validate_archive
from pipeline import check_wav,digest


def compare_rows(left,right,left_id,right_id,onset_tolerance=.05):
 """Emparejamiento máximo uno a uno; la pareja elegida no prueba identidad musical."""
 import numpy as np
 from scipy.sparse import csr_matrix
 from scipy.sparse.csgraph import maximum_bipartite_matching
 if not math.isfinite(onset_tolerance) or not 0<onset_tolerance<=.5:raise ValueError('tolerancia inválida')
 if len(left)>10000 or len(right)>10000:raise ValueError('demasiados eventos para esta comparación')
 def event_id(run,index):return f'{run}:{index}'
 edges=[];octaves=[];overlaps=[];counts_l=[0]*len(left);counts_r=[0]*len(right)
 # La indexación por altura evita materializar una matriz densa para canciones largas.
 pitches={}
 for j,e in enumerate(right):pitches.setdefault(e['pitch'],[]).append((e['onset'],j,e))
 for values in pitches.values():values.sort(key=lambda item:(item[0],item[1]))
 for i,a in enumerate(left):
  same_pitch=pitches.get(a['pitch'],[])
  stop=bisect.bisect_left(same_pitch,a['end'],key=lambda item:item[0])
  for _,j,b in same_pitch[:stop]:
   if b['end']<=a['onset'] or (a.get('role')=='percussion') != (b.get('role')=='percussion'):continue
   overlaps.append({'left_id':event_id(left_id,i),'right_id':event_id(right_id,j),'seconds':min(a['end'],b['end'])-max(a['onset'],b['onset'])})
   if len(overlaps)>1000000:raise ValueError('demasiados solapamientos')
  for pitch in (a['pitch']-12,a['pitch'],a['pitch']+12):
   values=pitches.get(pitch,[])
   start=bisect.bisect_left(values,a['onset']-onset_tolerance,key=lambda item:item[0]);stop=bisect.bisect_right(values,a['onset']+onset_tolerance,key=lambda item:item[0])
   for _,j,b in values[start:stop]:
    if (a.get('role')=='percussion') != (b.get('role')=='percussion'):continue
    if pitch==a['pitch']:
     edges.append((i,j));counts_l[i]+=1;counts_r[j]+=1
    else:octaves.append({'left_id':event_id(left_id,i),'right_id':event_id(right_id,j),'semitones':pitch-a['pitch']})
    if len(edges)+len(octaves)>1000000:raise ValueError('demasiadas relaciones ambiguas')
 matrix=csr_matrix((np.ones(len(edges),dtype=np.int8),([i for i,j in edges],[j for i,j in edges])),shape=(len(left),len(right)))
 matching=maximum_bipartite_matching(matrix,perm_type='column') if left and right else []
 cardinality=sum(1 for j in matching if j>=0);ambiguous_budget=128
 pairs=[];used=set()
 for i,j in enumerate(matching):
  if j<0:continue
  j=int(j);used.add(j);a=left[i];b=right[j]
  local_ambiguous=counts_l[i]>1 or counts_r[j]>1
  if not local_ambiguous:forced=True
  elif ambiguous_budget:
   reduced=matrix.copy();reduced[i,j]=0;reduced.eliminate_zeros()
   forced=sum(1 for k in maximum_bipartite_matching(reduced,perm_type='column') if k>=0)<cardinality
   ambiguous_budget-=1
  else:forced=None
  end_tolerance=max(.05,.2*max(a['end']-a['onset'],b['end']-b['onset']))
  pairs.append({'left_id':event_id(left_id,i),'right_id':event_id(right_id,j),'pitch':a['pitch'],'onset_delta_seconds':b['onset']-a['onset'],'end_delta_seconds':b['end']-a['end'],'duration_delta_seconds':(b['end']-b['onset'])-(a['end']-a['onset']),'end_alignment_tolerance_seconds':end_tolerance,'end_aligned':abs(b['end']-a['end'])<=end_tolerance,'ambiguous':local_ambiguous,'forced_in_all_maximum_matchings':forced})
 paired={int(p['left_id'].rsplit(':',1)[1]) for p in pairs}
 return {'schema':'FM1-ENGINE-COMPARISON/1','classification':'diagnóstico; coincidencia no confirma corrección; final alineado no es métrica de referencia','onset_tolerance_seconds':onset_tolerance,'confidence':None,'automatic_selection':'BLOCKED_FOR_SELECTION','left_events':{event_id(left_id,i):e for i,e in enumerate(left)},'right_events':{event_id(right_id,j):e for j,e in enumerate(right)},'pairs':pairs,'candidate_edges':[{'left_id':event_id(left_id,i),'right_id':event_id(right_id,j)} for i,j in edges],'overlaps':overlaps,'left_only':[event_id(left_id,i) for i in range(len(left)) if i not in paired],'right_only':[event_id(right_id,j) for j in range(len(right)) if j not in used],'octave_candidates':octaves}


def compare_archives(wav,left,right,output):
 wav=Path(wav);sha=digest(wav);metadata=check_wav(wav);data=[]
 for archive in (left,right):
  archive=Path(archive)
  if archive.stat().st_size>256*1024*1024:raise ValueError('archivo demasiado grande')
  with zipfile.ZipFile(archive) as z:
   names=z.namelist();allowed={'events.json','events.csv','events.mid','midi-provenance.json','rejected-events.json','consensus.json','report.json'}
   if len(names)!=len(set(names)) or set(names)!=allowed or any(i.file_size>64*1024*1024 for i in z.infolist()) or sum(i.file_size for i in z.infolist())>128*1024*1024:raise ValueError('estructura ZIP inválida o demasiado grande')
   report,rows,quarantine=validate_archive(z,sha,metadata)
  data.append((digest(archive),report,rows,quarantine))
 if data[0][1].get('engine')==data[1][1].get('engine'):raise ValueError('se requieren motores diferentes')
 result=compare_rows(data[0][2],data[1][2],data[0][0],data[1][0])
 result['wav_sha256']=sha;result['runs']=[{'archive_sha256':a,'engine':r.get('engine'),'model_sha256':r.get('model_sha256'),'quarantine_count':q} for a,r,_,q in data]
 output=Path(output);payload=(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
 output.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-compare-',delete=False) as f:
  temp=Path(f.name)
  try:f.write(payload);f.flush();os.fsync(f.fileno());os.link(temp,output)
  finally:temp.unlink(missing_ok=True)
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('left');p.add_argument('right');p.add_argument('--out',required=True);a=p.parse_args();compare_archives(a.wav,a.left,a.right,a.out)
