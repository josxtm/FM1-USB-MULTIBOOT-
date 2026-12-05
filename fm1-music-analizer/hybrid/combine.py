"""Combine two completed runs for the same WAV, retaining a baseline unchanged."""
import argparse, io, json, os, tempfile, zipfile
from pathlib import Path
from hybrid import consensus, event_from_dict

def combine(baseline, secondary, output):
    output=Path(output)
    if output.exists(): raise FileExistsError(output)
    archives=[]
    for path in (baseline,secondary):
        with zipfile.ZipFile(path) as z:
            if z.testzip() is not None: raise ValueError('corrupt result archive')
            files={name:z.read(name) for name in ('report.json','events.json','events.csv','events.mid','rejected-events.json')}
            if 'midi-provenance.json' in z.namelist(): files['midi-provenance.json']=z.read('midi-provenance.json')
        archives.append(files)
    reports=[json.loads(a['report.json']) for a in archives]
    if reports[0]['wav_sha256'] != reports[1]['wav_sha256']:
        raise ValueError('input WAV hashes do not match')
    if reports[0]['engine'] == reports[1]['engine']:
        raise ValueError('different engines required')
    if any(r.get('audio_support_gate') != 'RAW-END-OUTSIDE-AUDIO-72/v1' for r in reports):
        raise ValueError('input archive lacks verified audio-support gate; rerun the pipeline')
    events=[event_from_dict(e) for a in archives for e in json.loads(a['events.json'])]
    result=consensus(events)
    report={'wav_sha256':reports[0]['wav_sha256'],'engine':'hybrid-reference-preserved','model_sha256':reports[0].get('model_sha256'),'audio_support_gate':'RAW-END-OUTSIDE-AUDIO-72/v1','rejected_temporal_events':reports[0].get('rejected_temporal_events'),'midi_exported':reports[0].get('midi_exported'),'midi_abstained':reports[0].get('midi_abstained'),'baseline_engine':reports[0]['engine'],'secondary_engine':reports[1]['engine'],'policy':'baseline unchanged; consensus proposals are experimental and never promoted','accepted_proposals':len(result['accepted']),'abstentions':len(result['abstained'])}
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=None
    try:
        with tempfile.NamedTemporaryFile(dir=output.parent,prefix='.fm1-',suffix='.tmp',delete=False) as f:
            temp=Path(f.name)
            with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED) as z:
                for name,data in archives[0].items(): z.writestr('baseline/'+name,data)
                for name,data in archives[1].items(): z.writestr('secondary/'+name,data)
                for name in ('events.json','events.csv','events.mid','midi-provenance.json','rejected-events.json'):
                    if name in archives[0]: z.writestr(name,archives[0][name])
                z.writestr('consensus.json',json.dumps(result,indent=2,allow_nan=False))
                z.writestr('report.json',json.dumps(report,indent=2,allow_nan=False))
            f.flush(); os.fsync(f.fileno())
        os.link(temp,output)
    finally:
        if temp is not None: temp.unlink(missing_ok=True)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('baseline'); p.add_argument('secondary'); p.add_argument('--out',required=True)
    a=p.parse_args(); print(json.dumps(combine(a.baseline,a.secondary,a.out),indent=2))
