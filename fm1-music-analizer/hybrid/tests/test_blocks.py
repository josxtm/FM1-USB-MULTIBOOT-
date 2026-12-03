import sys,tempfile,unittest,wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from blocks import transcribe_blocks
from hybrid import Event
class BlockTests(unittest.TestCase):
    def test_onset_ownership_and_reattacks(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'audio.wav'
            with wave.open(str(p),'wb') as w: w.setparams((1,2,100,0,'NONE','not compressed')); w.writeframes(bytes(800))
            count=[0]
            def engine(_):
                i=count[0]; count[0]+=1
                return [[Event(60,1.9,2.4,'fake'),Event(60,2.05,2.4,'fake')],[Event(60,.9,1.4,'fake'),Event(60,1.05,1.4,'fake')]][i]
            events,log=transcribe_blocks(p,engine,core_seconds=2,overlap_seconds=1)
            self.assertEqual(len(events),2); self.assertAlmostEqual(events[0].onset,1.9); self.assertAlmostEqual(events[1].onset,2.05)
            self.assertEqual(len(log),2)
    def test_failure_does_not_return_partial(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.wav'
            with wave.open(str(p),'wb') as w: w.setparams((1,2,100,0,'NONE','not compressed')); w.writeframes(bytes(800))
            def fail(_): raise RuntimeError('failure')
            with self.assertRaises(RuntimeError): transcribe_blocks(p,fail,core_seconds=2,overlap_seconds=1)
