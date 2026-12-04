"""MIDI is a playback approximation; JSON sidecar retains evidence and provenance."""
import io
import math

def export_midi(events, audio_duration=None):
    import pretty_midi
    midi=pretty_midi.PrettyMIDI()
    if audio_duration is not None and (not math.isfinite(audio_duration) or audio_duration<=0):
        raise ValueError('invalid audio duration')
    last_tick=None
    if audio_duration is not None:
        last_tick=int(midi.time_to_tick(audio_duration))
        if midi.tick_to_time(last_tick)>audio_duration:last_tick-=1
    tracks={}; provenance=[]
    for index,e in enumerate(events):
        end=e.note_off if e.note_off is not None and e.note_off > e.onset else e.end
        start_tick=int(midi.time_to_tick(e.onset));end_tick=int(midi.time_to_tick(end))
        reason=None
        if audio_duration is not None:
            if e.onset < 0 or e.onset >= audio_duration or end <= e.onset or end > audio_duration:
                reason='event outside audio support'
            elif end_tick>last_tick:
                end_tick=last_tick
        if reason is None and (start_tick<0 or end_tick<=start_tick):
            reason='interval not representable at MIDI tick resolution'
        item={'event_index':index,'engine':e.engine,'model_revision':e.model_revision,'track_id':e.track_id,'gm_program':e.gm_program,'program_source':e.program_source if e.gm_program is not None else 'playback_default_0','velocity':e.velocity,'velocity_source':(e.velocity_source or 'source_unspecified') if e.velocity not in (None,0) else 'playback_default_100','end_source':'note_off' if e.note_off is not None and e.note_off > e.onset else 'detected_end_playback_fallback','audible_end':e.audible_end,'start_tick':start_tick,'end_tick':end_tick,'midi_status':'abstained' if reason else 'exported','midi_abstention_reason':reason}
        provenance.append(item)
        if reason:continue
        drum=e.role == 'percussion'
        program=e.gm_program if e.gm_program is not None else 0
        key=(e.engine,e.track_id,drum,program,e.instrument)
        if key not in tracks:
            tracks[key]=pretty_midi.Instrument(program=program,is_drum=drum,name=e.instrument or 'unknown instrument')
        velocity=e.velocity if e.velocity not in (None,0) else 100
        tracks[key].notes.append(pretty_midi.Note(velocity=velocity,pitch=e.pitch,start=midi.tick_to_time(start_tick),end=midi.tick_to_time(end_tick)))
    midi.instruments.extend(tracks.values())
    buf=io.BytesIO(); midi.write(buf)
    return buf.getvalue(), provenance
