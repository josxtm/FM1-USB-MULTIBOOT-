"""Evaluate a pipeline archive against Neon Skyline's frozen tonal commands.

Uses the original pinned demo and exact frozen mix PCM; no reference or audio is
published. Drum commands are excluded because this demo has no assigned kit.
"""
import argparse,hashlib,json,zipfile
from pathlib import Path

DEMO_SHA='6bfb9b3715c311f0d5ae522fe276dc6297b97f996c90dfe6cb290944b9eb7e02'
MIX_PCM_SHA='88f3271a590de0bd18673e361df8f9fa0dd5a8aa312fee5faf5d8fb040464e6a'
REFERENCE_SHA={'bass':'34d1e9d891faeb2855c0d76173ad48b20289f34115974aebb28fcc3d672d89ac',
 'chords':'8421e01bb27d93ddaefee8a07043a67a0f6cb8ed2ebe87a1e14cd6cfc0ca95c5',
 'lead':'d6c5668cad996938ca1b16415028b7619fc0feb7d7ef39c615b5031e05dd023c',
 'drums':'59eed81e7c58665d3e645be7eee81947615c02768c4e6614d6d3c45eb2ea0253'}

def sha(data):return hashlib.sha256(data).hexdigest()

def references(project):
 data=Path(project).read_bytes()
 if sha(data)!=DEMO_SHA:raise ValueError('demo SHA mismatch')
 project=json.loads(data);tracks={t['id']:t['name'].lower() for t in project['tracks']};out={name:[] for name in tracks.values()}
 if set(out)!=set(REFERENCE_SHA) or project['bpm']!=124:raise ValueError('unexpected tracks or tempo')
 for clip in project['note_clips']:
  if clip.get('loop_enabled',False):raise ValueError('looped reference unsupported')
  for i,n in enumerate(clip['notes']):
   out[tracks[clip['track_id']]].append({'index':i,'clip':clip['id'],'p':n['pitch'],'velocity':n['velocity'],'on':(clip['position_beats']+n['start_beat'])*60/124.0,'off':(clip['position_beats']+(n['start_beat']+n['duration_beats']))*60/124.0})
 for name,rows in out.items():
  rows.sort(key=lambda x:(x['on'],x['p'],x['clip'],x['index']))
  data=(json.dumps(rows,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
  if sha(data)!=REFERENCE_SHA[name]:raise ValueError('reference SHA mismatch: '+name)
 return [x for name in ('bass','chords','lead') for x in out[name]]

def evaluate(project,wav,archive):
 import numpy as np, soundfile as sf, mir_eval
 ref=references(project);audio,rate=sf.read(str(wav),dtype='float32',always_2d=True)
 if rate!=48000 or audio.shape!=(1486451,2) or sha(audio.astype('<f4',copy=False).tobytes())!=MIX_PCM_SHA:raise ValueError('frozen mix PCM mismatch')
 wav_sha=sha(Path(wav).read_bytes())
 with zipfile.ZipFile(archive) as z:
  if z.testzip() is not None:raise ValueError('corrupt result archive')
  report=json.loads(z.read('report.json'));events=json.loads(z.read('events.json'))
 if report.get('wav_sha256')!=wav_sha or report.get('audio_support_gate')!='RAW-END-OUTSIDE-AUDIO-72/v1':raise ValueError('WAV provenance or temporal gate mismatch')
 events=[e for e in events if e.get('role')!='percussion']
 def arrays(rows,is_ref):
  intervals=np.array([([r['on'],r['off']] if is_ref else [r['onset'],r['end']]) for r in rows],dtype=float).reshape(-1,2)
  pitch=np.array([440*2**(((r['p'] if is_ref else r['pitch'])-69)/12) for r in rows],dtype=float)
  return intervals,pitch
 ri,rp=arrays(ref,True);ei,ep=arrays(events,False)
 result={}
 for name,offset in [('onset',None),('complete',.2)]:
  tp=len(mir_eval.transcription.match_notes(ri,rp,ei,ep,onset_tolerance=.05,pitch_tolerance=50,offset_ratio=offset,offset_min_tolerance=.05)) if len(events) else 0
  fp=len(events)-tp;fn=len(ref)-tp;precision=tp/(tp+fp) if tp+fp else 0;recall=tp/(tp+fn) if tp+fn else 0
  result[name]={'tp':tp,'fp':fp,'fn':fn,'precision':precision,'recall':recall,'f1':2*precision*recall/(precision+recall) if precision+recall else 0}
 return {'dataset':'Neon Skyline synthetic demo, diagnostic; drums not assigned','reference_type':'project command gates, not audible ends','wav_sha256':wav_sha,'pcm_sha256':MIX_PCM_SHA,'engine':report['engine'],'model_sha256':report['model_sha256'],'rejected_temporal_events':report.get('rejected_temporal_events'),'tonal_events':len(events),'metrics':result}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('project');p.add_argument('wav');p.add_argument('archive');a=p.parse_args();print(json.dumps(evaluate(a.project,a.wav,a.archive),indent=2,allow_nan=False))
if __name__=='__main__':main()
