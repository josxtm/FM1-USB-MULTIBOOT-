"""Score Tectonic's frozen tonal command subset, not global mix precision."""
import argparse,json,zipfile
from pathlib import Path
from evaluate_neon import sha,validate_archive
from pipeline import check_wav
from realization import verify_realization

PROJECT_SHA='77e2dd014b7dfa38e387fa2ae8124fe305aafc89233f14be9e6cfbeeb55d05c9'
REF_SHA='84c2c7a60ed73e096b4d1545a1f16e2b2e6a0f2834264a4a81f9acc957b76386'

def scoped_score(reference,events,duration):
 import numpy as np,mir_eval
 selected=[r for r in reference if .5<=r[1]<duration-.5 and r[2]<=duration-.1]
 excluded=[r for r in reference if not (.5<=r[1]<duration-.5 and r[2]<=duration-.1)]
 def near(e,r):return e['pitch']==r[0] and abs(e['onset']-r[1])<=.05
 in_guard=[e for e in events if .5<=e['onset']<duration-.5 and e.get('role')!='percussion']
 scored=[e for e in in_guard if not (any(near(e,r) for r in excluded) and not any(near(e,r) for r in selected))]
 def arr(rows,refs):
  times=np.array([([x[1],x[2]] if refs else [x['onset'],x['end']]) for x in rows],dtype=float).reshape(-1,2)
  freq=np.array([440*2**(((x[0] if refs else x['pitch'])-69)/12) for x in rows],dtype=float)
  return times,freq
 ri,rp=arr(selected,True);ei,ep=arr(scored,False);metrics={}
 for name,ratio in (('onset',None),('complete',.2)):
  tp=len(mir_eval.transcription.match_notes(ri,rp,ei,ep,onset_tolerance=.05,pitch_tolerance=1,offset_ratio=ratio,offset_min_tolerance=.05)) if len(selected) and len(scored) else 0
  fp=len(scored)-tp;fn=len(selected)-tp;precision=tp/(tp+fp) if tp+fp else 0;recall=tp/(tp+fn) if tp+fn else 0
  metrics[name]={'tp':tp,'fp':fp,'fn':fn,'precision':precision,'recall':recall,'f1':2*precision*recall/(precision+recall) if precision+recall else 0}
 return {'reference_total':len(reference),'reference_scored':len(selected),'events_total':len(events),'tonal_events_in_guard':len(in_guard),'events_scored':len(scored),'excluded_reference_only_matches':len(in_guard)-len(scored),'percussion_labeled_events':sum(x.get('role')=='percussion' for x in events),'metrics':metrics}

def evaluate(project,wav,refs,archive,*,realization=None,realization_sha=None,baseline=None,baseline_sha=None):
 project=Path(project);wav=Path(wav);refs=Path(refs)
 if sha(project.read_bytes())!=PROJECT_SHA or sha(refs.read_bytes())!=REF_SHA:raise ValueError('project or frozen reference SHA mismatch')
 metadata=check_wav(wav)
 if metadata!={'channels':2,'sample_rate':44100,'frames':604800}:raise ValueError('unexpected frozen WAV format')
 identity=verify_realization(realization,realization_sha,project,refs,wav,baseline_path=baseline,baseline_sha=baseline_sha) if realization is not None else {'declared_kind':'unknown','verified_pcm_relation':'unverified','authentication':'not established by hashes'}
 if realization is None and (realization_sha is not None or baseline is not None or baseline_sha is not None):raise ValueError('realization manifest required')
 wav_sha=sha(wav.read_bytes());reference=json.loads(refs.read_bytes())
 with zipfile.ZipFile(archive) as z:report,events,quarantined=validate_archive(z,wav_sha,metadata)
 result=scoped_score(reference,events,metadata['frames']/metadata['sample_rate'])
 return {'realization_identity':identity,'dataset':'Tectonic synthesized mix; scoped tonal command tracks 7/8/9','scope':'partial reference; percussion and other unannotated emissions not evaluated globally','reference_type':'project command gates, not audible ends','wav_sha256':wav_sha,'reference_sha256':REF_SHA,'engine':report['engine'],'model_sha256':report['model_sha256'],'rejected_temporal_events':quarantined,**result}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('project');p.add_argument('wav');p.add_argument('refs');p.add_argument('archive');p.add_argument('--realization');p.add_argument('--realization-sha');p.add_argument('--baseline');p.add_argument('--baseline-sha');a=p.parse_args();print(json.dumps(evaluate(a.project,a.wav,a.refs,a.archive,realization=a.realization,realization_sha=a.realization_sha,baseline=a.baseline,baseline_sha=a.baseline_sha),indent=2,allow_nan=False))
if __name__=='__main__':main()
