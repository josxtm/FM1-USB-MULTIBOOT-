"""Scientific CSV projections of immutable commands and independent acoustic labels."""

import csv
from fractions import Fraction
from io import StringIO

CSV_FIELDS = {
    'events': 'case_id,event_id,track_index,event_index,abs_tick,time_us,status_hex,kind,channel,data_hex,route_id,class',
    'notes': 'case_id,note_id,on_event_id,off_event_id,route_id,role,pitch,velocity,release_velocity,start_tick,end_tick,start_us,end_us,pair_status',
    'acoustic': 'case_id,acoustic_id,parent_note_id,render_id,route_id,label,onset_frame,end_frame,evidence_id,certainty',
    'mask': 'case_id,profile_id,note_ordinal,on_event_id,off_event_id,reason,evidence_id',
    'metrics': 'case_id,policy_id,view,role,coverage,tp,fp,fn,ambiguous,abstained,precision,recall,f1',
}
ROLES = {'bass_1', 'bass_2', 'chords', 'lead', 'drums', 'fx', 'automation', 'transport', 'unresolved'}
TONAL = {'bass_1', 'bass_2', 'chords', 'lead'}


def csv_bytes(kind, rows):
    stream = StringIO(newline='')
    writer = csv.DictWriter(stream, CSV_FIELDS[kind].split(','))
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8')


def half_up(value):
    return int(value + Fraction(1, 2)) if value >= 0 else -int(-value + Fraction(1, 2))


def command_kind(message):
    kind = message['type']
    return 'note_on0' if kind == 'note_on' and not message['velocity'] else kind


def project_events(case_id, midi, routes):
    by_channel = {}
    for route in sorted(routes, key=lambda row: row['route_id']):
        by_channel.setdefault((route['track_index'], route['channel']), route)
    output = []
    notes_by_key = {}
    for track in midi['tracks']:
        for event in track['events']:
            msg = event['message']
            channel = msg.get('channel')
            if channel is not None:
                channel += 1
            route = by_channel.get((track['track'], channel))
            kind = command_kind(msg)
            note = kind in ('note_on', 'note_on0', 'note_off')
            role = route['role'] if route else None
            if note and role in TONAL | {'drums'}:
                category = 'musical'
            elif channel is not None:
                category = 'unknown' if role == 'unresolved' else 'control'
            else:
                category = 'system'
            row = {'case_id': case_id, 'event_id': event['event_id'], 'track_index': track['track'],
                   'event_index': event['ordinal'], 'abs_tick': event['tick'],
                   'time_us': half_up(Fraction(*event['time_us_fraction'])),
                   'status_hex': event['status_hex'], 'data_hex': event['data_hex'], 'kind': kind,
                   'channel': channel, 'route_id': route['route_id'] if route else None, 'class': category}
            output.append(row)
            if note:
                notes_by_key.setdefault((channel, msg['note']), []).append((row, msg, role))
    return output, notes_by_key


def pair_group(entries):
    """Return provable pairs. Overlapping same-channel states retain only attacks."""
    entries = sorted(entries, key=lambda packet: (packet[0]['abs_tick'],
                                                   packet[0]['track_index'],
                                                   packet[0]['event_index']))
    unresolved = []
    active_count = 0
    conflict = False
    notes = []
    tick_tracks = {}
    for row, _, _ in entries:
        tick_tracks.setdefault(row['abs_tick'], set()).add(row['track_index'])
    for row, message, role in entries:
        if len(tick_tracks[row['abs_tick']]) > 1:
            conflict = True
        if row['kind'] == 'note_on':
            note = {'case_id': row['case_id'], 'note_id': 'n:' + row['event_id'],
                    'on_event_id': row['event_id'], 'off_event_id': None, 'route_id': row['route_id'],
                    'role': role, 'pitch': message['note'], 'velocity': message['velocity'],
                    'release_velocity': None, 'start_tick': row['abs_tick'], 'end_tick': None,
                    'start_us': row['time_us'], 'end_us': None, 'pair_status': 'missing_off'}
            notes.append(note)
            unresolved.append((note, row['track_index']))
            active_count += 1
            conflict |= active_count > 1
        elif active_count:
            active_count -= 1
            if not conflict and unresolved[0][1] == row['track_index']:
                unresolved[0][0].update(off_event_id=row['event_id'], release_velocity=message['velocity'],
                                        end_tick=row['abs_tick'], end_us=row['time_us'],
                                        pair_status='paired')
            else:
                conflict = True
        if conflict:
            for note, _ in unresolved:
                note['pair_status'] = 'overlap_ambiguous'
        if not active_count:
            conflict = False
            unresolved.clear()
    return notes


def command_tables(case_id, midi, routes):
    events, groups = project_events(case_id, midi, routes)
    notes = [note for group in groups.values() for note in pair_group(group)]
    order = {event['event_id']: i for i, event in enumerate(events)}
    notes.sort(key=lambda note: order[note['on_event_id']])
    return events, notes
