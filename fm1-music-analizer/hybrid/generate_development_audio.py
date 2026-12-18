"""Generate a small original electronic-style development fixture, never a holdout."""
import argparse, json, math, wave, hashlib
from pathlib import Path
import numpy as np
import fluidsynth
from hybrid import Event

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--soundfont',required=True); p.add_argument('--out-dir',required=True); a=p.parse_args()
    root=Path(a.out_dir); root.mkdir(parents=False,exist_ok=False)
    sr=22050; synth=fluidsynth.Synth(samplerate=sr,gain=0.3); sf=synth.sfload(a.soundfont)
    if sf < 0: raise ValueError('soundfont unavailable')
    synth.program_select(0,sf,0,38); synth.program_select(1,sf,0,81); synth.program_select(2,sf,0,89)
    # Fixed composed note-on and MIDI note-off references; percussion is excluded from melodic score.
    notes=[]
    for i in range(16):
        start=.5+i*.25; pitch=[36,36,43,41,36,39,43,46][i%8]
        notes.append((0,pitch,start,start+.18,92))
    for i in range(8):
        start=.5+i*.5; pitch=[60,64,67,72,67,64,62,60][i]
        notes.append((1,pitch,start,start+.35,82))
    for pitch in (48,55,60): notes.append((2,pitch,.5,2.4,65))
    for i in range(8): notes.append((9,36,.5+i*.5,.55+i*.5,100))
    schedule=[]
    for ch,pitch,start,end,velocity in notes:
        schedule.extend([(round(start*sr),1,ch,pitch,velocity),(round(end*sr),0,ch,pitch,velocity)])
    schedule.sort(); chunks=[]; cursor=0
    for frame,on,ch,pitch,velocity in schedule:
        if frame>cursor: chunks.append(synth.get_samples(frame-cursor)); cursor=frame
        if on: synth.noteon(ch,pitch,velocity)
        else: synth.noteoff(ch,pitch)
    chunks.append(synth.get_samples(sr)); synth.delete()
    samples=np.concatenate(chunks).astype('<i2')
    with wave.open(str(root/'development.wav'),'wb') as w: w.setparams((2,2,sr,0,'NONE','not compressed')); w.writeframes(samples.tobytes())
    refs=[Event(pitch,start,end,'known-synth-schedule',note_off=end,velocity=velocity,velocity_source='scheduled',gm_program={0:38,1:81,2:89}[ch],program_source='scheduled',track_id=str(ch)).export() for ch,pitch,start,end,velocity in notes if ch!=9]
    (root/'reference.json').write_text(json.dumps(refs,indent=2)+'\n')
    h=lambda x: hashlib.sha256(Path(x).read_bytes()).hexdigest()
    print(json.dumps({'wav_sha256':h(root/'development.wav'),'reference_sha256':h(root/'reference.json'),'soundfont_sha256':h(a.soundfont),'notes':len(refs),'description':'original development synthesis with bass, lead, pad and kick; reference end is MIDI Note Off'},indent=2))
if __name__=='__main__': main()
