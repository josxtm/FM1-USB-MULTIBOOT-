"""Evaluate output ZIP against both original Vocadito note annotations in Hz."""
import csv, io, json, zipfile, argparse
import numpy as np
import mir_eval

def evaluate(dataset, result, track):
    with zipfile.ZipFile(result) as z:
        events=[e for e in json.loads(z.read('events.json')) if e.get('role') != 'percussion']
    if not events: raise ValueError('empty predictions: handle silence separately')
    intervals=np.array([[e['onset'],e['end']] for e in events])
    pitch=mir_eval.util.midi_to_hz(np.array([e['pitch'] for e in events]))
    summary={}
    with zipfile.ZipFile(dataset) as z:
        for annotator in ('A1','A2'):
            rows=list(csv.reader(io.StringIO(z.read(f'Annotations/Notes/vocadito_{int(track)}_notes{annotator}.csv').decode())))
            ref=np.array([[float(r[0]),float(r[0])+float(r[2])] for r in rows])
            hz=np.array([float(r[1]) for r in rows])
            measures={}
            for name,ratio in [('onset',None),('complete',.2)]:
                tp=len(mir_eval.transcription.match_notes(ref,hz,intervals,pitch,offset_ratio=ratio))
                fp=len(events)-tp; fn=len(rows)-tp
                measures[name]={'tp':tp,'fp':fp,'fn':fn,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None}
            summary[annotator]=measures
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('dataset'); p.add_argument('result'); p.add_argument('--track',type=int,required=True)
    a=p.parse_args(); print(json.dumps(evaluate(a.dataset,a.result,a.track),indent=2))
