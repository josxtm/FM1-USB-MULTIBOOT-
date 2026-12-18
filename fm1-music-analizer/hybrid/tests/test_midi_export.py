import io,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid import Event
try: import pretty_midi
except ImportError: pretty_midi=None
from midi_export import export_midi

@unittest.skipIf(pretty_midi is None,'pretty_midi required for MIDI reimport')
class MidiExportTests(unittest.TestCase):
    def test_overlapping_same_channel_abstains_and_other_notes_survive(self):
        import mido
        for intervals in [((.2,.5),(.4,.7)),((.2,.8),(.3,.5)),((.2,.5),(.3,.5))]:
            events=[Event(68,*intervals[0],'test',track_id='same'),Event(68,*intervals[1],'test',track_id='same'),Event(69,.1,.3,'test',track_id='same')]
            data,meta=export_midi(events,1.)
            self.assertEqual([x['midi_status'] for x in meta],['abstained','abstained','exported'])
            self.assertTrue(all('overlapping' in x['midi_abstention_reason'] for x in meta[:2]))
            notes=[n for t in pretty_midi.PrettyMIDI(io.BytesIO(data)).instruments for n in t.notes]
            self.assertEqual([n.pitch for n in notes],[69])
            messages=[m for t in mido.MidiFile(file=io.BytesIO(data)).tracks for m in t if m.type=='note_on' and m.velocity]
            self.assertEqual([m.note for m in messages],[69])
    def test_genuine_tracks_and_contiguous_notes_remain_playable(self):
        import mido
        events=[Event(68,.2,.5,'test',track_id='one',gm_program=1,program_source='known'),Event(68,.4,.7,'test',track_id='two',gm_program=2,program_source='known'),Event(70,.2,.4,'test',track_id='one'),Event(70,.4,.6,'test',track_id='one')]
        data,meta=export_midi(events,1.);self.assertTrue(all(x['midi_status']=='exported' for x in meta));self.assertNotEqual(meta[0]['midi_channel'],meta[1]['midi_channel'])
        midi=pretty_midi.PrettyMIDI(io.BytesIO(data));self.assertEqual(sum(len(t.notes) for t in midi.instruments),4)
        channels={m.channel for t in mido.MidiFile(file=io.BytesIO(data)).tracks for m in t if m.type=='note_on' and m.note==68 and m.velocity};self.assertEqual(len(channels),2)
    def test_overlapping_drums_on_shared_channel_abstain(self):
        events=[Event(36,.2,.5,'test',track_id='one',role='percussion'),Event(36,.4,.7,'test',track_id='two',role='percussion')]
        _,meta=export_midi(events,1.);self.assertEqual([x['midi_status'] for x in meta],['abstained','abstained']);self.assertEqual([x['midi_channel'] for x in meta],[9,9])
    def test_cross_track_touching_same_channel_cannot_guarantee_message_order(self):
        import mido
        events=[Event(36,.4,.6,'test',track_id='later',role='percussion'),Event(36,.2,.4,'test',track_id='earlier',role='percussion'),Event(60,.2,.4,'test')]
        data,meta=export_midi(events,1.);self.assertEqual([x['midi_status'] for x in meta],['abstained','abstained','exported'])
        active=[m for t in mido.MidiFile(file=io.BytesIO(data)).tracks for m in t if m.type=='note_on' and m.velocity];self.assertEqual([m.note for m in active],[60])
    def test_roundtrip_1400_sample_boundary_cases(self):
        for rate in (16000,22050,44100,48000,96000):
            for extra in (1,5,11,19,25,32,55):
                frames=rate+extra;duration=frames/rate
                for tail in (0,1,7,30):
                    for width in (1,2,4,8,16,32,64,96,128,256):
                        end=(frames-tail)/rate;start=end-width/rate
                        if start<0 or end<=start:continue
                        data,meta=export_midi([Event(60,.2,.44,'test',note_off=.41),Event(73,start,end,'test')],duration)
                        notes=[n for t in pretty_midi.PrettyMIDI(io.BytesIO(data)).instruments for n in t.notes]
                        self.assertTrue(any(n.pitch==60 for n in notes))
                        n=[n for n in notes if n.pitch==73]
                        self.assertEqual(len(n),int(meta[1]['midi_status']=='exported'))
                        if n:self.assertTrue(0<=n[0].start<n[0].end<=duration)
    def test_short_notes_abstain_without_discarding_healthy_notes(self):
        import mido
        for duration,short in [(5.5,(1,1+1/16000)),(5.5,(5.5-1/16000,5.5)),(16020/16000,(16019/16000,16020/16000))]:
            events=[Event(60,.1,.2,'test'),Event(61,*short,'test')]
            data,meta=export_midi(events,duration)
            decoded=pretty_midi.PrettyMIDI(io.BytesIO(data));notes=[n for t in decoded.instruments for n in t.notes]
            self.assertEqual([n.pitch for n in notes],[60]);self.assertEqual(meta[1]['midi_status'],'abstained');self.assertIn('resolution',meta[1]['midi_abstention_reason'])
            midi=mido.MidiFile(file=io.BytesIO(data));ons=[];offs=[]
            for track in midi.tracks:
                tick=0
                for msg in track:
                    tick+=msg.time
                    if msg.type=='note_on' and msg.velocity:ons.append((msg.note,tick))
                    if msg.type=='note_off' or (msg.type=='note_on' and msg.velocity==0):offs.append((msg.note,tick))
            self.assertEqual([n for n,_ in ons],[60]);self.assertEqual([n for n,_ in offs],[60]);self.assertLess(ons[0][1],offs[0][1]);self.assertLessEqual(offs[0][1],int(duration*440))
        long=Event(60,.7,16020/16000,'test');data,meta=export_midi([long],16020/16000)
        self.assertEqual(meta[0]['midi_status'],'exported');self.assertLessEqual(pretty_midi.PrettyMIDI(io.BytesIO(data)).instruments[0].notes[0].end,16020/16000)
    def test_multitrack_program_velocity_off_and_provenance(self):
        events=[Event(60,0,1,'test',gm_program=81,program_source='source_known',velocity=76,velocity_source='source_known',track_id='lead',note_off=.8,audible_end=1.2),Event(36,.1,.3,'test',role='percussion',track_id='drums'),Event(65,.3,.7,'test',track_id='unknown')]
        data,meta=export_midi(events); midi=pretty_midi.PrettyMIDI(io.BytesIO(data))
        lead=next(t for t in midi.instruments if t.program==81 and not t.is_drum)
        self.assertEqual(lead.notes[0].velocity,76); self.assertAlmostEqual(lead.notes[0].end,.8,places=3)
        self.assertEqual(sum(t.is_drum for t in midi.instruments),1)
        self.assertEqual(meta[0]['program_source'],'source_known'); self.assertEqual(meta[0]['end_source'],'note_off')
        self.assertEqual(meta[1]['velocity_source'],'playback_default_100'); self.assertEqual(meta[2]['program_source'],'playback_default_0')
        self.assertEqual(meta[0]['audible_end'],1.2)
