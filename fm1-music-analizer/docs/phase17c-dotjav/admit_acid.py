"""17C input admission; references are written to separate private directory."""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zlib

import numpy as np
from scipy.io import wavfile

PROJECT_SHA='82b619add6c17a79a863be5622b4959115246ccf18ec2cd04716e2acd6f22d3f'
BPM, SR, TICKS = 141,44100,192
START, STOP = 24,32
MIN_WITNESS=1e-5
VERIFY_LIMIT=1e-6
BANDS={'grave':(28,47),'melodico':(48,84)}

def hashed(data):
    return hashlib.sha256(data).hexdigest()

def write_json(path,d):
    with path.open('x') as f:
        print(json.dumps(d,sort_keys=True,allow_nan=False),file=f)

def reference(source):
    raw=Path(source).read_bytes()
    if hashed(raw)!=PROJECT_SHA:
        raise ValueError('Acid Techno WIP project SHA mismatch')
    x=ET.fromstring(zlib.decompress(raw[4:]))
    h=x.find('head')
    if tuple(int(h.get(k)) for k in ('bpm','timesig_numerator','timesig_denominator','masterpitch'))!=(BPM,4,4,0):
        raise ValueError('Unexpected source clock or master pitch')
    tracks=x.findall('./song/trackcontainer/track')
    inside=tracks[0].find('bbtrack/trackcontainer').findall('track')
    if len(tracks)!=10 or len(inside)!=7 or [i for i,t in enumerate(inside) if t.find('.//lb302') is not None]!=[0,4]:
        raise ValueError('Unverified arrangement or tonal roles')
    result={}
    for role,ix,name,span,total in [('grave',0,'Bass',2,104),('melodico',4,'Lead',1,48)]:
        track=inside[ix]
        outer=tracks[ix]
        assert track.get('name')==outer.get('name')==name and track.get('muted')==outer.get('muted')=='0'
        it=track.find('instrumenttrack')
        assert it.get('basenote')=='57' and it.get('pitch')=='0'
        assert it.find('arpeggiator').get('arp-enabled')=='0' and it.find('chordcreator').get('chord-enabled')=='0'
        matches=[e for e in outer.findall('bbtco') if e.get('muted')=='0' and int(e.get('pos'))<=START*TICKS and
                 int(e.get('pos'))+int(e.get('len'))>=STOP*TICKS]
        clip,=matches
        outer_on=int(clip.get('pos'))
        assert (START*TICKS-outer_on)%(span*TICKS)==0
        notes=[]
        # The BBTrackContainer loop period is the maximum active pattern length in this slot.
        parts=[p for t in inside for p in t.findall('pattern') if int(p.get('pos','0'))==ix*TICKS]
        element,=[p for p in track.findall('pattern') if p in parts and p.get('muted')=='0']
        assert all(not p.findall('note') or p is element for p in parts)
        event_ticks=[(int(n.get('pos')),int(n.get('len')),12+int(n.get('key'))) for n in element.findall('note')
                     if int(n.get('vol','0'))>0]
        if max((a+b+TICKS-1)//TICKS for a,b,_ in event_ticks)!=span:
            raise ValueError('Pattern period does not match reconstructed BBT slot')
        for b in range(0,STOP-START,span):
            for onset,length,p in event_ticks:
                pos=b*TICKS+onset
                if not (0<=pos<pos+length<=(STOP-START)*TICKS and pos%12==0
                        and BANDS[role][0]<=p<=BANDS[role][1]):
                    raise ValueError('Unverifiable gate or grid')
                notes.append((p,float(Fraction(pos*240,TICKS*BPM)),float(Fraction((pos+length)*240,TICKS*BPM))))
        if len(notes)!=total or len({(p,a) for p,a,_ in notes})!=total:
            raise ValueError('Unexpected reference census or duplicate')
        result[role]=sorted(notes,key=lambda r:(r[1],r[0],r[2]))
    return result

def admission(args):
    project,full,replay,lead,out=(Path(a) for a in args)
    r=reference(project)
    fs,x=wavfile.read(full); fr,y=wavfile.read(replay); fl,z=wavfile.read(lead)
    if fs!=fr or fs!=fl or fs!=SR or x.shape!=y.shape or x.shape!=z.shape or x.dtype!=np.float32 or y.dtype!=x.dtype or z.dtype!=x.dtype:
        raise ValueError('Unexpected rendering geometry')
    lo,hi=(round(Fraction(bar*240*fs,BPM)) for bar in (START,STOP))
    x0=x[lo:hi]; y0=y[lo:hi]
    if x0.shape!=(hi-lo,2) or not np.isfinite(x0).all() or not np.isfinite(y0).all() or np.max(np.abs(x0))>1:
        raise ValueError('Input crop does not pass scale or size gate')
    rel=float(np.linalg.norm(x0.astype('float64')-y0)/np.linalg.norm(x0.astype('float64')))
    if not rel<=VERIFY_LIMIT:
        raise ValueError('Render repeat too different')
    first=int(np.flatnonzero(np.max(np.abs(z),axis=1)>MIN_WITNESS)[0])
    offset=(first-lo)/SR
    alt=first/SR-START*240/140
    if not abs(offset)<.01 or abs(alt)<.20:
        raise ValueError('Unable to verify 141 BPM against the old automation value')
    (out/'input').mkdir(parents=True,exist_ok=False)
    (out/'eval').mkdir()
    wav=out/'input/mix.wav'
    wavfile.write(wav,fs,x0)
    ref=out/'eval/reference.json'
    write_json(ref,{'bpm':BPM,'meter':[4,4],'roles':r})
    write_json(out/'eval/freeze.json',{'project_sha256':PROJECT_SHA,'wav_sha256':hashed(wav.read_bytes()),
        'pcm_sha256':hashed(x0.astype('<f4',copy=False).tobytes()),'reference_sha256':hashed(ref.read_bytes()),
        'original_render_pcm_sha256':hashed(x.astype('<f4',copy=False).tobytes()),
        'replay_render_pcm_sha256':hashed(y.astype('<f4',copy=False).tobytes()),
        'sr':SR,'frames':len(x0),'bounds_frames':[lo,hi],'bars_zero_based':[START,STOP],
        'reference_bpm':BPM,'isolated_lead_clock_delta_ms':offset*1000,
        'isolated_lead_clock_delta_if_140_ms':alt*1000,'repeat_relative_rms':rel,
        'crop_peak':float(np.max(np.abs(x0))),'command_counts':{k:len(v) for k,v in r.items()}})

if __name__=='__main__':
    admission(sys.argv[1:])
