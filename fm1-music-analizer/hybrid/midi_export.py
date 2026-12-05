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
    tracks={}; provenance=[];candidates=[]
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
            if len(tracks)>=15:
                item['midi_status']='abstained';item['midi_abstention_reason']='more than 15 playback groups; channel reuse ambiguous';continue
            tracks[key]=pretty_midi.Instrument(program=program,is_drum=drum,name=e.instrument or 'unknown instrument')
        group_index=list(tracks).index(key)
        channels=[n for n in range(16) if n!=9];channel=9 if drum else channels[group_index]
        item['midi_channel']=channel;item['midi_group_index']=group_index
        candidates.append((e,item,key,start_tick,end_tick,channel))
    ambiguous=set();by_channel_pitch={}
    for i,(e,_,_,start_tick,end_tick,channel) in enumerate(candidates):
        by_channel_pitch.setdefault((channel,e.pitch),[]).append((start_tick,end_tick,i))
    for entries in by_channel_pitch.values():
        component=[];latest=-1
        for start_tick,end_tick,i in sorted(entries):
            if component and start_tick>=latest:
                if len(component)>1:ambiguous.update(component)
                component=[];latest=-1
            component.append(i);latest=max(latest,end_tick)
        if len(component)>1:ambiguous.update(component)
        # MIDI tracks do not define a global ordering at a shared tick. Across
        # different tracks on the same channel, an on can precede the other off.
        starts={};ends={}
        for start_tick,end_tick,i in entries:
            starts.setdefault(start_tick,[]).append(i);ends.setdefault(end_tick,[]).append(i)
        for tick in starts.keys() & ends.keys():
            for i in starts[tick]:
                for j in ends[tick]:
                    if candidates[i][2]!=candidates[j][2]:ambiguous.update((i,j))
    for i,(e,item,key,start_tick,end_tick,_) in enumerate(candidates):
        if i in ambiguous:
            item['midi_status']='abstained';item['midi_abstention_reason']='overlapping or cross-track touching same-pitch notes on the same MIDI channel';continue
        velocity=e.velocity if e.velocity not in (None,0) else 100
        tracks[key].notes.append(pretty_midi.Note(velocity=velocity,pitch=e.pitch,start=midi.tick_to_time(start_tick),end=midi.tick_to_time(end_tick)))
    midi.instruments.extend(tracks.values())
    buf=io.BytesIO(); midi.write(buf)
    return buf.getvalue(), provenance
