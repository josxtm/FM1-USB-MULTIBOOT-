import sys,unittest,tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare_neon_replay import DOC,extract_driver
class NeonReplayTests(unittest.TestCase):
 def test_locked_driver_blocks_and_tamper(self):
  text=DOC.read_text(encoding='utf-8');blocks=extract_driver(text)
  self.assertEqual(set(blocks),{'Cargo.toml','Cargo.lock','src/main.rs'})
  with self.assertRaises(ValueError):extract_driver(text.replace('name = "fm1-neon-reference"','name = "altered"',1))
 def test_evaluator_rejects_unverified_project_and_audio(self):
  import numpy as np,soundfile as sf
  from evaluate_neon import references,evaluate
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'project.vibez';p.write_text('{}')
   with self.assertRaisesRegex(ValueError,'demo SHA mismatch'):references(p)
   wav=Path(d)/'altered.wav';sf.write(wav,np.zeros((8,2),dtype=np.float32),48000,subtype='FLOAT')
   with patch('evaluate_neon.references',return_value=[]):
    with self.assertRaisesRegex(ValueError,'PCM mismatch'):evaluate(p,wav,Path(d)/'missing.zip')
