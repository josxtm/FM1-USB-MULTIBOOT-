"""Score known-GM drum attacks against a Groove MIDI development reference."""
import argparse,hashlib,json,zipfile
import numpy as np
import pretty_midi,mir_eval

def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def evaluate(midi,archive,manifest):
 with open(manifest,encoding='utf-8') as f: doc=json.load(f)
 if sha(midi)!=doc['member_midi_sha256']:raise ValueError('MIDI hash mismatch')
 with zipfile.ZipFile(archive) as z: report=json.loads(z.read('report.json'));events=json.loads(z.read('events.json'))
 if report['wav_sha256']!=doc['crop']['sha256']:raise ValueError('WAV mismatch')
 cfg=doc['evaluation'];lo=cfg['boundary_start_s'];hi=cfg['boundary_end_s']
 reference=[n for t in pretty_midi.PrettyMIDI(str(midi)).instruments if t.is_drum for n in t.notes if lo<=n.start<hi]
 drums=[e for e in events if e['role']=='percussion' and lo<=e['onset']<hi]
 tonal=[e for e in events if e['role']!='percussion' and lo<=e['onset']<hi]
 if not reference: raise ValueError('empty reference')
 engine=report.get('engine',report.get('baseline_engine'))
 if engine != 'dettato':
  return {'engine':engine,'status':'SKIPPED','reason':'baseline does not provide a drum track','reference_drums':len(reference),'tonal_events_unscored':len(tonal)}
 if drums:
  refints=np.array([[n.start,n.start+.1] for n in reference]); estints=np.array([[e['onset'],e['onset']+.1] for e in drums])
  refhz=mir_eval.util.midi_to_hz(np.array([n.pitch for n in reference]));esthz=mir_eval.util.midi_to_hz(np.array([e['pitch'] for e in drums]))
  tp=len(mir_eval.transcription.match_notes(refints,refhz,estints,esthz,onset_tolerance=cfg['onset_tolerance_s'],offset_ratio=None))
 else: tp=0
 fp=len(drums)-tp;fn=len(reference)-tp
 return {'engine':engine,'reference_drums':len(reference),'predicted_drums':len(drums),'tonal_events_unscored':len(tonal),'tp':tp,'fp':fp,'fn':fn,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None,'limitations':'exact GM drum pitch and onset only; no tonal FP assertion or calibrated confidence'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('midi');p.add_argument('archive');p.add_argument('--manifest',required=True);a=p.parse_args();print(json.dumps(evaluate(a.midi,a.archive,a.manifest),indent=2))
