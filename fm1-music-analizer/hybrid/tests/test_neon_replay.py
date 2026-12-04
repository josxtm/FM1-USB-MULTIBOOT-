import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare_neon_replay import DOC,extract_driver
class NeonReplayTests(unittest.TestCase):
 def test_locked_driver_blocks_and_tamper(self):
  text=DOC.read_text(encoding='utf-8');blocks=extract_driver(text)
  self.assertEqual(set(blocks),{'Cargo.toml','Cargo.lock','src/main.rs'})
  with self.assertRaises(ValueError):extract_driver(text.replace('name = "fm1-neon-reference"','name = "altered"',1))
