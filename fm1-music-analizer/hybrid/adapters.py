"""Local execution boundaries. Model packages and weights are supplied separately."""
from pathlib import Path
import hashlib,inspect,importlib.metadata
from hybrid import Event

class AdapterBlocked(RuntimeError):
    pass

class BasicPitchONNX:
    """Basic Pitch Python 0.4.x API; caller supplies a local ONNX model."""
    def __init__(self, model_path, revision):
        self.model_path = Path(model_path)
        self.revision = revision
        self._model = None
        self._loaded_model_sha256 = None
        self.preprocessing = None
        if not revision or not self.model_path.is_file() or self.model_path.suffix.lower() != '.onnx':
            raise AdapterBlocked('local ONNX model and revision required')
    def transcribe(self, wav):
        return [Event(**row) for row in self.transcribe_raw(wav)]
    def transcribe_raw(self, wav):
        if not Path(wav).is_file(): raise AdapterBlocked('WAV unavailable')
        try:
            from basic_pitch.inference import Model, predict
        except ImportError as exc:
            raise AdapterBlocked('install Basic Pitch and ONNX runtime separately') from exc
        def model_digest():
            h=hashlib.sha256()
            with self.model_path.open('rb') as f:
                for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
            return h.hexdigest()
        model_sha=model_digest()
        if self._model is None:
            self._model = Model(str(self.model_path));self._loaded_model_sha256=model_sha
        elif self._loaded_model_sha256!=model_sha:raise ValueError('loaded model file changed')
        # Capture the actual model input returned by the stock loader, without
        # changing samples. This per-process diagnostic hook is not thread-safe.
        import numpy as np
        import soundfile as sf
        import basic_pitch.inference as inference
        from basic_pitch import note_creation
        original=inference.librosa; captured=[]
        class LoaderProxy:
            def __getattr__(self,name):return getattr(original,name)
            def load(self,*args,**kwargs):
                result=original.load(*args,**kwargs);audio,rate=result
                raw=np.asarray(audio,dtype='<f4')
                if raw.ndim!=1 or int(rate)!=22050 or kwargs.get('mono',True) is not True:raise ValueError('unexpected Basic Pitch input audio')
                method=kwargs.get('res_type',inspect.signature(original.load).parameters['res_type'].default)
                captured.append({'model_pcm_sha256':hashlib.sha256(raw.tobytes()).hexdigest(),'model_pcm_samples':len(raw),'target_rate':int(rate),'resampler':str(method)})
                return result
        try:
            inference.librosa=LoaderProxy()
            _, _, notes = predict(str(wav), model_or_model_path=self._model)
        finally:
            inference.librosa=original
        if len(captured)!=1:raise ValueError('Basic Pitch input capture count mismatch')
        info=sf.info(str(wav));version=lambda name:importlib.metadata.version(name)
        if model_digest()!=model_sha:raise ValueError('model file changed during inference')
        self.preprocessing={**captured[0],'source_rate':info.samplerate,'source_channels':info.channels,'source_frames':info.frames,
          'decoder':'basic-pitch Python '+version('basic-pitch'),'decoder_source_sha256':hashlib.sha256(inspect.getsource(note_creation.output_to_notes_polyphonic).encode()).hexdigest(),
          'loader':'librosa.load','librosa_version':version('librosa'),'loader_source_sha256':hashlib.sha256(inspect.getsource(inference.get_audio_input).encode()).hexdigest(),
          'soxr_version':version('soxr'),'soundfile_version':version('soundfile'),'onnxruntime_version':version('onnxruntime'),
          'mono':'librosa arithmetic channel mean','dtype':'float32 little-endian','model_sha256':model_sha,'model_revision':self.revision}
        self.preprocessing['configured_resampler']=self.preprocessing['resampler']
        self.preprocessing['resampling_applied']=info.samplerate!=self.preprocessing['target_rate']
        if not self.preprocessing['resampling_applied']:self.preprocessing['resampler']='none (input already at target rate)'
        return [dict(pitch=int(p),onset=float(start),end=float(end),engine='basic-pitch-python',raw_score=float(amplitude),model_family='basic-pitch',model_id='basic-pitch',model_revision=self.revision) for start,end,p,amplitude,_ in notes]

class Dettato:
    """Caller provides an already initialized local dettato.Dettato instance."""
    def __init__(self, model, revision):
        if model is None or not revision: raise AdapterBlocked('locally initialized Dettato and revision required')
        self.model, self.revision = model, revision
    def transcribe(self, wav):
        return [Event(**row) for row in self.transcribe_raw(wav)]
    def transcribe_raw(self, wav):
        if not Path(wav).is_file(): raise AdapterBlocked('WAV unavailable')
        result = self.model.transcribe(str(wav))
        events = []
        for idx,track in enumerate(result.tracks):
            for start,end,pitch,velocity in track.notes:
                events.append(dict(pitch=int(pitch),onset=float(start),end=float(end),engine='dettato',velocity=int(velocity),velocity_source='engine_estimated',gm_program=int(track.program) if not track.is_drum else None,program_source='engine_predicted' if not track.is_drum else None,instrument=str(track.name),role='percussion' if track.is_drum else None,track_id=str(idx),model_family='dettato',model_id='dettato-pipeline',model_revision=self.revision))
        return events

class UnavailableAdapter:
    """Explicit blocked contract until backend-specific implementation is verified."""
    def __init__(self, name): self.name = name
    def transcribe(self, wav):
        raise AdapterBlocked(f'{self.name}: backend, local dependencies and contract not verified')

# Separators produce audio stems, not note events. No adapter pretends otherwise.
BLOCKED = {name: UnavailableAdapter(name) for name in ('FM1 private','Basic Pitch TS/WASM','YourMT3+','MR-MT3','Demucs','ZFTurbo')}
