import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from stability import selected_stereo_max

class StabilityContractTests(unittest.TestCase):
    def test_threshold_and_abstention(self):
        self.assertIsNone(selected_stereo_max([.049999,.05],[.3,.8]))
        self.assertEqual(selected_stereo_max([.049999,.05,.050001],[.9,.8,-.4]),.4)
        self.assertEqual(selected_stereo_max([.06,.07],[-.2,.3]),.3)
    def test_rejects_bad_data(self):
        with self.assertRaises(ValueError): selected_stereo_max([.2],[])
        with self.assertRaises(ValueError): selected_stereo_max([float('nan')],[0])
