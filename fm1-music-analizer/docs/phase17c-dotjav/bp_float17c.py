"""Captura stock Basic Pitch de 305, solo adaptador de entrada FLOAT 17C."""
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys

import numpy as np
import onnxruntime as ort
from scipy.signal import resample_poly
from scipy.io import wavfile
import basic_pitch
from basic_pitch.constants import AUDIO_N_SAMPLES, FFT_HOP
from basic_pitch.inference import window_audio_file, unwrap_output
from basic_pitch.note_creation import model_output_to_notes

def capture(path):
    model=Path(basic_pitch.__file__).parent/'saved_models/icassp_2022/nmp.onnx'
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if sha(model)!='2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec':
        raise ValueError('Peso BP no congelado')
    if version('basic-pitch')!='0.4.0' or ort.__version__!='1.20.1':
        raise ValueError('Versiones BP/ORT distintas')
    if sha(path)!='654072d29d8ddb13bae9d8d3cdef43ca1e7e25b1ff5a9273b72bfe8a513db94c':
        raise ValueError('WAV distinto del banco congelado de 17C')
    sr,src=wavfile.read(path)
    if sr!=44100 or src.dtype!=np.dtype('<f4') or src.shape!=(600511,2) or not np.isfinite(src).all():
        raise ValueError('Se requiere realización congelada F32 de 17C')
    mono=src.mean(axis=1)
    audio=resample_poly(mono,1,2).astype(np.float32)
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=2
    opts.inter_op_num_threads=1
    s=ort.InferenceSession(str(model),sess_options=opts,providers=['CPUExecutionProvider'])
    overlap=30
    keys=('note','onset','contour')
    names=tuple('StatefulPartitionedCall:'+str(i) for i in (1,2,0))
    matrices={k:[] for k in keys}
    for w,_ in window_audio_file(np.pad(audio,(overlap*FFT_HOP//2,0)),AUDIO_N_SAMPLES-overlap*FFT_HOP):
        for k,r in zip(keys,s.run(names,{'serving_default_input_2:0':np.asarray(w,dtype=np.float32)[None]}),strict=True):
            if not np.isfinite(r).all():
                raise ValueError('No finito en ONNX')
            matrices[k].append(r)
    outputs={k:unwrap_output(np.concatenate(v),len(audio),overlap) for k,v in matrices.items()}
    _,events=model_output_to_notes(outputs,onset_thresh=.5,frame_thresh=.3,min_note_len=11,include_pitch_bends=False)
    return {'wav_sha256':sha(path),'analysis_pcm_sha256':hashlib.sha256(audio.astype('<f4').tobytes()).hexdigest(),
            'model_sha256':sha(model),'notes':[{'pitch':int(p),'onset':float(a),'end':float(b)} for a,b,p,*_ in events]}

if __name__=='__main__':
    def reject_network(event,args):
        if event=='socket.connect':
            raise RuntimeError('No se permiten conexiones')
    sys.addaudithook(reject_network)
    print(json.dumps(capture(sys.argv[1]),sort_keys=True,allow_nan=False))
