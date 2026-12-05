"""Evaluate a pipeline archive against Neon Skyline's frozen tonal commands.

Uses the original pinned demo and exact frozen mix PCM; no reference or audio is
published. Drum commands are excluded because this demo has no assigned kit.
"""
import argparse,csv,hashlib,io,json,zipfile
from pathlib import Path
from hybrid import event_from_dict
from pipeline import filter_audio_support,check_wav
from midi_export import export_midi

CSV_COLUMNS=['pitch','onset','end','note_off','audible_end','velocity','instrument','family','role','engine','model_family','model_id','model_revision','raw_score','gm_program','program_source','velocity_source']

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

def validate_midi(events,midi_bytes,provenance,duration):
 """Rebuild expected tick admission and independently reimport both MIDI views."""
 import mido,pretty_midi
 expected_bytes,expected_provenance=export_midi(events,duration)
 if provenance!=expected_provenance:raise ValueError('MIDI provenance or abstention mismatch')
 def messages(data):
  try:mid=mido.MidiFile(file=io.BytesIO(data))
  except Exception as exc:raise ValueError('invalid MIDI') from exc
  result=[]
  for ti,track in enumerate(mid.tracks):
   tick=0
   for m in track:
    tick+=m.time
    if m.type in ('note_on','note_off','program_change'):
     result.append((ti,tick,m.type,m.channel,getattr(m,'note',None),getattr(m,'velocity',None),getattr(m,'program',None)))
  return mid.ticks_per_beat,result
 if messages(midi_bytes)!=messages(expected_bytes):raise ValueError('MIDI messages differ from expected representable events')
 def notes(data):
  try:pm=pretty_midi.PrettyMIDI(io.BytesIO(data))
  except Exception as exc:raise ValueError('invalid MIDI reimport') from exc
  return sorted((t.program,t.is_drum,n.pitch,n.velocity,round(n.start,9),round(n.end,9)) for t in pm.instruments for n in t.notes)
 actual=notes(midi_bytes);expected=notes(expected_bytes)
 if actual!=expected or len(actual)!=sum(x['midi_status']=='exported' for x in provenance):raise ValueError('MIDI reimport identity mismatch')

def validate_archive(z,wav_sha,metadata):
 """Revalidate all rows, including unscored percussion, and archive consistency."""
 if len(z.namelist())!=len(set(z.namelist())) or z.testzip() is not None:raise ValueError('archive integrity failure')
 def read_json(name):
  def reject_constant(value):raise ValueError('nonfinite JSON value: '+value)
  try:return json.loads(z.read(name),parse_constant=reject_constant)
  except (KeyError,UnicodeDecodeError,json.JSONDecodeError) as exc:raise ValueError('missing or malformed archive member: '+name) from exc
 report=read_json('report.json');rows=read_json('events.json')
 if not isinstance(report,dict) or not isinstance(rows,list):raise ValueError('invalid report or events')
 if report.get('engine')=='hybrid-reference-preserved':
  base=read_json('baseline/report.json')
  for name in ('events.json','events.csv','events.mid','rejected-events.json','midi-provenance.json'):
   try:
    if z.read(name)!=z.read('baseline/'+name):raise ValueError('hybrid baseline mismatch: '+name)
   except KeyError as exc:raise ValueError('missing hybrid baseline member: '+name) from exc
  if report.get('model_sha256')!=base.get('model_sha256') or report.get('baseline_engine')!=base.get('engine'):raise ValueError('hybrid baseline provenance mismatch')
  source=base
 else:source=report
 allowed={'basic-pitch':'2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec','dettato':'0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52'}
 engine=source.get('engine');model=source.get('model_sha256')
 if engine not in allowed or model!=allowed[engine]:raise ValueError('unverified model identity')
 if any(r.get('wav_sha256')!=wav_sha or r.get('audio_support_gate')!='RAW-END-OUTSIDE-AUDIO-72/v1' for r in (report,source)):raise ValueError('WAV provenance or temporal gate mismatch')
 if source.get('wav')!=metadata:raise ValueError('declared WAV metadata mismatch')
 if type(source.get('events')) is not int or source['events']!=len(rows):raise ValueError('event count mismatch')
 from jsonschema import Draft202012Validator
 schema=json.loads((Path(__file__).with_name('event.schema.json')).read_text(encoding='utf-8'));validator=Draft202012Validator(schema)
 if any(not isinstance(row,dict) or not validator.is_valid(row) for row in rows):raise ValueError('event schema invalid')
 try:
  events=[event_from_dict(row) for row in rows]
 except (ValueError,TypeError,KeyError) as exc:raise ValueError('event schema invalid') from exc
 accepted,rejected=filter_audio_support(events,metadata['frames'],metadata['sample_rate'])
 if rejected or len(accepted)!=len(rows):raise ValueError('event outside physical audio support')
 expected_engine={'basic-pitch':'basic-pitch-python','dettato':'dettato'}[engine]
 expected_id={'basic-pitch':'basic-pitch','dettato':'dettato-pipeline'}[engine]
 if any(e.engine!=expected_engine or e.model_family!=engine or e.model_id!=expected_id or e.model_revision!=model or e.confidence is not None for e in events):raise ValueError('event model provenance or confidence invalid')
 identities=[(e.engine,e.track_id,e.role,e.gm_program,e.instrument,e.pitch,e.onset,e.end) for e in events]
 try:
  if len(set(identities))!=len(identities):raise ValueError('duplicate event identity')
 except TypeError as exc:raise ValueError('invalid event identity fields') from exc
 quarantine=read_json('baseline/rejected-events.json' if source is not report else 'rejected-events.json')
 if not isinstance(quarantine,list) or type(source.get('rejected_temporal_events')) is not int or source['rejected_temporal_events']!=len(quarantine):raise ValueError('quarantine count mismatch')
 if report.get('rejected_temporal_events')!=len(quarantine):raise ValueError('hybrid quarantine count mismatch')
 if any(not isinstance(q,dict) or not isinstance(q.get('reason'),str) or not isinstance(q.get('raw'),dict) or q.get('status')!='abstained_out_of_support_or_invalid' for q in quarantine):raise ValueError('invalid quarantine record')
 indices=[q.get('event_index') for q in quarantine]
 if any(type(i) is not int or i<0 or i>=len(rows)+len(quarantine) for i in indices) or len(set(indices))!=len(indices):raise ValueError('invalid quarantine indices')
 for q in quarantine:
  if q.get('raw_end')!=q['raw'].get('end'):raise ValueError('quarantine raw end mismatch')
  _,invalid=filter_audio_support([q['raw']],metadata['frames'],metadata['sample_rate'])
  if not invalid:raise ValueError('valid event falsely marked quarantined')
 try:
  reader=csv.DictReader(io.StringIO(z.read('events.csv').decode('utf-8'),newline=''))
  if reader.fieldnames!=CSV_COLUMNS:raise ValueError('CSV schema mismatch')
  csv_rows=list(reader)
 except (KeyError,UnicodeDecodeError,csv.Error) as exc:raise ValueError('invalid CSV member') from exc
 if len(csv_rows)!=len(rows):raise ValueError('CSV event count mismatch')
 expected_csv=io.StringIO(newline='');writer=csv.DictWriter(expected_csv,fieldnames=CSV_COLUMNS,extrasaction='ignore');writer.writeheader();writer.writerows([e.export() for e in events])
 if csv_rows!=list(csv.DictReader(io.StringIO(expected_csv.getvalue(),newline=''))):raise ValueError('CSV and JSON event mismatch')
 try:midi=z.read('events.mid')
 except KeyError as exc:raise ValueError('missing MIDI member') from exc
 provenance=read_json('midi-provenance.json')
 if not isinstance(provenance,list):raise ValueError('invalid MIDI provenance')
 exported=sum(x.get('midi_status')=='exported' for x in provenance if isinstance(x,dict));abstained=sum(x.get('midi_status')=='abstained' for x in provenance if isinstance(x,dict))
 if any(type(r.get('midi_exported')) is not int or type(r.get('midi_abstained')) is not int or r['midi_exported']!=exported or r['midi_abstained']!=abstained for r in (report,source)) or exported+abstained!=len(events):raise ValueError('MIDI report count mismatch')
 validate_midi(events,midi,provenance,metadata['frames']/metadata['sample_rate'])
 return report,rows,len(quarantine)

def evaluate(project,wav,archive):
 import numpy as np, soundfile as sf, mir_eval
 ref=references(project);metadata=check_wav(wav);audio,rate=sf.read(str(wav),dtype='float32',always_2d=True)
 if rate!=48000 or audio.shape!=(1486451,2) or sha(audio.astype('<f4',copy=False).tobytes())!=MIX_PCM_SHA:raise ValueError('frozen mix PCM mismatch')
 wav_sha=sha(Path(wav).read_bytes())
 with zipfile.ZipFile(archive) as z:
  report,events,quarantined=validate_archive(z,wav_sha,metadata)
 total_events=len(events)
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
 all_metrics={}
 for name,m in result.items():
  tp=m['tp'];fp=m['fp']+total_events-len(events);fn=m['fn'];precision=tp/(tp+fp) if tp+fp else 0;recall=m['recall']
  all_metrics[name]={'tp':tp,'fp':fp,'fn':fn,'precision':precision,'recall':recall,'f1':2*precision*recall/(precision+recall) if precision+recall else 0}
 return {'dataset':'Neon Skyline synthetic demo, diagnostic; drums not assigned','reference_type':'project command gates, not audible ends','wav_sha256':wav_sha,'pcm_sha256':MIX_PCM_SHA,'engine':report['engine'],'model_sha256':report['model_sha256'],'rejected_temporal_events':quarantined,'total_events':total_events,'tonal_events':len(events),'excluded_percussion_events':total_events-len(events),'metrics':result,'all_emissions_metrics':all_metrics,'inference_completion':'not independently attested by archive'}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('project');p.add_argument('wav');p.add_argument('archive');a=p.parse_args();print(json.dumps(evaluate(a.project,a.wav,a.archive),indent=2,allow_nan=False))
if __name__=='__main__':main()
