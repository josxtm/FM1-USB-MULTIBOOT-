"""MIDI is a playback approximation; JSON sidecar retains evidence and provenance."""
import io

def export_midi(events, audio_duration=None):
    import pretty_midi
    midi=pretty_midi.PrettyMIDI()
    tracks={}; provenance=[]
    for index,e in enumerate(events):
        end=e.note_off if e.note_off is not None and e.note_off > e.onset else e.end
        if audio_duration is not None:
            if e.onset < 0 or e.onset >= audio_duration or end <= e.onset or end > audio_duration:
                raise ValueError('MIDI event outside audio support')
            tick=int(midi.time_to_tick(end))
            if midi.tick_to_time(tick)>audio_duration:
                end=midi.tick_to_time(tick-1)
                if end<=e.onset: raise ValueError('MIDI resolution cannot represent event within audio support')
        drum=e.role == 'percussion'
        program=e.gm_program if e.gm_program is not None else 0
        key=(e.engine,e.track_id,drum,program,e.instrument)
        if key not in tracks:
            tracks[key]=pretty_midi.Instrument(program=program,is_drum=drum,name=e.instrument or 'unknown instrument')
        velocity=e.velocity if e.velocity not in (None,0) else 100
        tracks[key].notes.append(pretty_midi.Note(velocity=velocity,pitch=e.pitch,start=e.onset,end=end))
        provenance.append({'event_index':index,'engine':e.engine,'model_revision':e.model_revision,'track_id':e.track_id,'gm_program':e.gm_program,'program_source':e.program_source if e.gm_program is not None else 'playback_default_0','velocity':e.velocity,'velocity_source':(e.velocity_source or 'source_unspecified') if e.velocity not in (None,0) else 'playback_default_100','end_source':'note_off' if e.note_off is not None and e.note_off > e.onset else 'detected_end_playback_fallback','audible_end':e.audible_end})
    midi.instruments.extend(tracks.values())
    buf=io.BytesIO(); midi.write(buf)
    return buf.getvalue(), provenance
