"""Explicit input ZIP, read-only, no extraction. Verify a bounded historical sample."""
import argparse
import io
import json
from pathlib import Path
import zipfile
from studio_capture import check_pair, check_pin, digest, validate_record, inspect_panel_events, Invalid, need

ORIGINAL_SHA = 'a8d91735e63b5a4dd9b71c6173deed8b9edd36d02fa5df6b5f299bf5eb9a3fff'
ORIGINAL_SIZE = 10649166
SAMPLE = {'nav': ('77','119','135','166','198','223'), 'final': ('11','410','516','726','1210','1824')}

def check_history(path):
    p=Path(path);need(p.is_file() and p.stat().st_size==ORIGINAL_SIZE,'wrong archive size')
    raw=p.read_bytes();check_pin(raw,ORIGINAL_SHA)
    results=[];pair_count=0
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist();need(len(names)==len(set(names)),'duplicate ZIP path')
        manifest={}
        for line in z.read('SHA256SUMS').decode('ascii').splitlines():
            h,n=line.split(maxsplit=1);need(n not in manifest,'duplicate manifest entry');manifest[n]=h
        def read_member(n,limit=1_000_000):
            need(n in manifest and n in names,'missing member');need(z.getinfo(n).file_size<=limit,'oversize member');b=z.read(n);check_pin(b,manifest[n]);return b
        for run, sample in SAMPLE.items():
            prefix='runs/'+run+'/'
            members={'receipt':'run.json','timeline':'frames.tsv','marks':'marks.json','log':'log'}
            inputs={k:read_member(prefix+n) for k,n in members.items()}
            pins={k:manifest[prefix+n] for k,n in members.items()}
            summary,rows,refs=validate_record(inputs['receipt'],inputs['timeline'],inputs['marks'],inputs['log'],pins)
            event_name=prefix+'events.txt'; event_metrics=inspect_panel_events(read_member(event_name),manifest[event_name],json.loads(inputs['receipt'])['duration'])
            checked=[]
            for ref in sample:
                need(ref in refs,'unknown sampled ref');ph,qh=refs[ref];ppm=read_member(prefix+ref+'.ppm');png=read_member(prefix+ref+'.png');data=check_pair(ppm,png,ph,qh);checked.append({'frame_ref':ref,**data});pair_count+=1
            results.append({'run':run,'summary':summary,'events':event_metrics,'samples':checked})
    return {'scope':'HISTORICAL_SAMPLE_ONLY','zip_sha256':ORIGINAL_SHA,'selected_pairs_verified':pair_count,'no_motor':True,'runs':results}

def main():
    a=argparse.ArgumentParser();a.add_argument('original_zip');args=a.parse_args()
    print(json.dumps(check_history(args.original_zip),indent=2,sort_keys=True))
if __name__=='__main__':main()
