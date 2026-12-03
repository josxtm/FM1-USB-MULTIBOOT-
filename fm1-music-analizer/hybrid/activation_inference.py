"""Experimental Basic Pitch 0.4.0: global grid, disk-backed activations, one decode.

Uses upstream preprocessing and decoder, not a fully streaming audio loader.
Temporary activations are removed on exit. This is not a certified long-file mode.
"""
from pathlib import Path
import tempfile
import hashlib

def iter_native_wav(wav, *, sample_rate, window_samples, hop, prefix):
    """Read exact model windows from mono/stereo WAV already at model rate."""
    import numpy as np
    import soundfile as sf
    with sf.SoundFile(str(wav)) as f:
        if f.format != 'WAV' or f.samplerate != sample_rate or f.channels not in (1, 2):
            raise ValueError('native stream requires mono/stereo WAV at model sample rate')
        length=len(f)
        for position in range(0,length+prefix,hop):
            start=position-prefix
            lo=max(0,start); hi=min(length,start+window_samples)
            window=np.zeros(window_samples,dtype=np.float32)
            if hi>lo:
                f.seek(lo); data=f.read(hi-lo,dtype='float32',always_2d=True)
                if len(data)!=hi-lo: raise ValueError('truncated WAV')
                mono=np.mean(data,axis=1) if f.channels==2 else data[:,0]
                window[lo-start:hi-start]=mono
            yield window[:,None], {'start':position/sample_rate,'end':(position+window_samples)/sample_rate}

def transcribe_global(wav, model_path, revision, *, audio_mode='whole'):
    import librosa
    import numpy as np
    from basic_pitch.inference import Model, window_audio_file
    from basic_pitch import note_creation
    from basic_pitch.constants import AUDIO_SAMPLE_RATE, AUDIO_N_SAMPLES, FFT_HOP, ANNOTATIONS_FPS
    from hybrid import Event
    if not Path(wav).is_file() or not Path(model_path).is_file() or not revision:
        raise ValueError('local WAV, model and revision required')
    if audio_mode not in ('whole','stream-native'): raise ValueError('unknown audio mode')
    if audio_mode == 'whole':
        audio,_=librosa.load(str(wav),sr=AUDIO_SAMPLE_RATE,mono=True)
        original_length=len(audio)
    else:
        import soundfile as sf
        info=sf.info(str(wav))
        if info.format != 'WAV' or info.samplerate != AUDIO_SAMPLE_RATE or info.channels not in (1,2):
            raise ValueError('native stream requires mono/stereo WAV at model sample rate')
        original_length=info.frames
    if not original_length: raise ValueError('empty audio')
    h=hashlib.sha256()
    with open(model_path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    if h.hexdigest()!=revision: raise ValueError('model SHA-256 mismatch')
    model=Model(model_path)
    overlap_frames=30
    overlap_samples=overlap_frames*FFT_HOP
    hop=AUDIO_N_SAMPLES-overlap_samples
    if audio_mode == 'whole':
        audio=np.concatenate([np.zeros(overlap_samples//2,dtype=np.float32),audio])
        windows_iter=window_audio_file(audio,hop)
    else:
        windows_iter=iter_native_wav(wav,sample_rate=AUDIO_SAMPLE_RATE,window_samples=AUDIO_N_SAMPLES,hop=hop,prefix=overlap_samples//2)
    frame_count=int(np.floor(original_length*(ANNOTATIONS_FPS/AUDIO_SAMPLE_RATE)))
    if frame_count <= 0: raise ValueError('audio too short for activations')
    with tempfile.TemporaryDirectory(prefix='fm1-activations-') as tmp:
        arrays={}; written=0; windows=0
        for window,_ in windows_iter:
            outputs=model.predict(np.expand_dims(window,axis=0))
            if set(outputs)!={'note','onset','contour'}: raise ValueError('unexpected model output')
            chunks={key:np.asarray(value)[0,15:-15,:] for key,value in outputs.items()}
            if len({v.shape[0] for v in chunks.values()})!=1: raise ValueError('activation frame mismatch')
            if not arrays:
                for key,chunk in chunks.items():
                    arrays[key]=np.memmap(Path(tmp)/(key+'.bin'),dtype=chunk.dtype,mode='w+',shape=(frame_count,chunk.shape[1]))
            count=min(next(iter(chunks.values())).shape[0],frame_count-written)
            if count > 0:
                for key,chunk in chunks.items(): arrays[key][written:written+count]=chunk[:count]
                written+=count
            windows+=1
        if written != frame_count: raise ValueError('incomplete activation sequence')
        min_len=int(np.round(127.70/1000*(AUDIO_SAMPLE_RATE/FFT_HOP)))
        _,notes=note_creation.model_output_to_notes(arrays,onset_thresh=.5,frame_thresh=.3,min_note_len=min_len,min_freq=None,max_freq=None,multiple_pitch_bends=False,melodia_trick=True,midi_tempo=120)
        events=[Event(int(p),float(start),float(end),'basic-pitch-python',raw_score=float(amp),model_family='basic-pitch',model_id='basic-pitch',model_revision=revision) for start,end,p,amp,_ in notes]
        # Release mappings before deleting their backing files, including on Windows.
        for array in arrays.values(): array.flush()
        del array
        arrays.clear()
    return events,{'windows':windows,'activation_frames':frame_count,'hop_samples':hop,'model_rate_hz':AUDIO_SAMPLE_RATE,'overlap_samples':overlap_samples,'decoder':'global','preprocessing':'upstream librosa whole WAV' if audio_mode == 'whole' else 'native-rate streaming WAV; no resampling'}
