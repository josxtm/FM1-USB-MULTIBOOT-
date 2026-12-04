import io,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hybrid import Event
try: import pretty_midi
except ImportError: pretty_midi=None
from midi_export import export_midi

@unittest.skipIf(pretty_midi is None,'pretty_midi required for MIDI reimport')
class MidiExportTests(unittest.TestCase):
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
