"""Local execution boundaries. Model packages and weights are supplied separately."""
from pathlib import Path
from hybrid import Event

class AdapterBlocked(RuntimeError):
    pass

class BasicPitchONNX:
    """Basic Pitch Python 0.4.x API; caller supplies a local ONNX model."""
    def __init__(self, model_path, revision):
        self.model_path = Path(model_path)
        self.revision = revision
        self._model = None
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
        if self._model is None:
            self._model = Model(str(self.model_path))
        _, _, notes = predict(str(wav), model_or_model_path=self._model)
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
