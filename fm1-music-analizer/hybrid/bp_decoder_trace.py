"""Opt-in diagnostic observation of Basic Pitch 0.4.0 decoder; no correction.

Uses Python tracing on a pinned upstream function; not thread-safe. Outputs contain
raw activations and can reveal private source material; keep them local.
"""
import hashlib,inspect,sys

SOURCE_SHA256='85c55fb1f09b39179d388fba65c7becb9bf9f86276495405e067a566ca3dc248'

def trace_decoder(frames,onsets,*,onset_thresh=.5,frame_thresh=.3,min_note_len=11,melodia_trick=True):
    import numpy as np
    import scipy.signal
    from basic_pitch import note_creation as nc
    fn=nc.output_to_notes_polyphonic
    src=inspect.getsource(fn)
    if hashlib.sha256(src.encode()).hexdigest()!=SOURCE_SHA256:
        raise ValueError('unsupported Basic Pitch decoder source; trace refused')
    if sys.gettrace() is not None: raise RuntimeError('existing Python trace; cannot safely instrument')
    f=np.array(frames,copy=True); o=np.array(onsets,copy=True)
    if f.ndim!=2 or f.shape!=o.shape or f.shape[1]!=88 or not np.isfinite(f).all() or not np.isfinite(o).all():
        raise ValueError('expected finite matching activation matrices with 88 pitches')
    lines,first=inspect.getsourcelines(fn)
    def line_for(needle):
        found=[first+i for i,line in enumerate(lines) if line.strip()==needle]
        if len(found)!=1: raise ValueError('decoder layout mismatch')
        return found[0]
    candidate_line=line_for('if note_start_idx >= n_frames - 1:')
    length_line=line_for('if i - note_start_idx <= min_note_len:')
    mask_line=line_for('remaining_energy[note_start_idx:i, freq_idx] = 0')
    peak_line=line_for('onset_idx = np.where(peak_thresh_mat >= onset_thresh)')
    owner=np.full(f.shape,-1,dtype=np.int32); records=[]; masked_intervals=[]; pending=None
    combined_peaks=[]
    def finish():
        nonlocal pending
        if pending is not None: records.append(pending); pending=None
    def tracer(frame,event,arg):
        nonlocal pending,combined_peaks
        if frame.f_code is not fn.__code__: return tracer
        if event=='line':
            v=frame.f_locals
            if frame.f_lineno==peak_line:
                peak=v['peak_thresh_mat']; idx=np.where(peak>=onset_thresh)
                combined_peaks=[{'frame':int(t),'bin':int(b),'score':float(peak[t,b])} for t,b in zip(*idx)]
            elif frame.f_lineno==candidate_line:
                finish(); t=int(v['note_start_idx']); b=int(v['freq_idx']); onset_owner=int(owner[t,b]); remain=v['remaining_energy']
                support=0
                for val in f[t:,b]:
                    if val < frame_thresh: break
                    support+=1
                first_mask=next(((t+j,int(x)) for j,x in enumerate(owner[t:t+support,b]) if x>=0),None)
                pending={'frame':t,'bin':b,'pitch':b+int(nc.MIDI_OFFSET),'onset_mask_owner':None if onset_owner<0 else onset_owner,'first_mask_owner':first_mask[1] if first_mask else None,'first_mask_frame':first_mask[0] if first_mask else None,'raw_onset':float(o[t,b]),'raw_frame':float(f[t,b]),'remaining_frame':float(remain[t,b]),'unmasked_consecutive_frames':support,'decision':'at_last_frame'}
            elif frame.f_lineno==length_line and pending is not None:
                pending['end_frame']=int(v['i']);pending['decision']='discarded_short_or_masked'
            elif frame.f_lineno==mask_line and pending is not None:
                t=int(v['note_start_idx']); end=int(v['i']); b=int(v['freq_idx']); owner_id=len(v['note_events']); remain=v['remaining_energy']
                pending['decision']='accepted';pending['owner_id']=owner_id
                for col in (b-1,b,b+1):
                    if 0<=col<f.shape[1]:
                        target=owner[t:end,col]; target[(target<0)&(remain[t:end,col]>0)]=owner_id
                masked_intervals.append({'owner_id':owner_id,'start_frame':t,'end_frame':end,'pitch':b+int(nc.MIDI_OFFSET)})
        elif event=='return': finish()
        return tracer
    previous=sys.gettrace()
    try:
        sys.settrace(tracer)
        decoded=fn(f,o,onset_thresh,frame_thresh,min_note_len,True,None,None,melodia_trick=melodia_trick)
    finally: sys.settrace(previous)
    raw_idx=scipy.signal.argrelmax(o,axis=0)
    raw_peaks=[{'frame':int(t),'bin':int(b),'score':float(o[t,b])} for t,b in zip(*raw_idx)]
    return {'decoded_notes':[(int(t),int(end),int(p),float(a)) for t,end,p,a in decoded], 'raw_peaks':raw_peaks,'combined_peaks':combined_peaks,'candidates':records,'mask_owner':owner,'masked_intervals':masked_intervals,'frames':f,'onsets':o,'source_sha256':SOURCE_SHA256,'melodia_owner_tracking':'not instrumented','status':'diagnostic; no correction'}

def trace_wav(wav,model_path,expected_model_sha256):
    """Run pinned ONNX inference and return arrays and trace in memory; no export."""
    from pathlib import Path
    from basic_pitch.inference import run_inference
    from basic_pitch import note_creation as nc
    def sha(path):
        h=hashlib.sha256()
        with open(path,'rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
        return h.hexdigest()
    model_hash=sha(model_path)
    if model_hash!=expected_model_sha256: raise ValueError('model SHA-256 mismatch')
    wav_hash=sha(wav)
    outputs=run_inference(Path(wav),Path(model_path))
    trace=trace_decoder(outputs['note'],outputs['onset'])
    _,notes=nc.model_output_to_notes(outputs,onset_thresh=.5,frame_thresh=.3,min_note_len=11)
    trace.update({'wav_sha256':wav_hash,'model_sha256':model_hash,'activations':outputs,'original_note_events':[(float(a),float(b),int(c),float(d),None if e is None else list(map(int,e))) for a,b,c,d,e in notes]})
    return trace
