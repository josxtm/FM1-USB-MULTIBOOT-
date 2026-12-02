import unittest
from frame_stats import summarize_frames


def profile(rows, header='Flags,IntendedVsync,FrameCompleted,'):
    return '\n'.join(['---PROFILEDATA---', header, *rows, '---PROFILEDATA---'])


class FrameStatsTest(unittest.TestCase):
    def test_percentiles_and_budget(self):
        result = summarize_frames(profile(['0,100000000,110000000,', '0,200000000,220000000,',
                                           '0,300000000,340000000,']))
        self.assertEqual(result['samples'], 3)
        self.assertEqual(result['p50_ms'], 20)
        self.assertEqual(result['p95_ms'], 40)
        self.assertEqual(result['over_60hz_budget'], 2)

    def test_invalid_flagged_and_duplicate_samples(self):
        result = summarize_frames(profile(['0,100,1000100,', '0,100,1000100,', '1,200,2000100,',
                                           '0,300,200,', '0,400,9223372036854775807,', 'bad,1,2,']))
        self.assertEqual(result['samples'], 1)
        self.assertEqual(result['flagged_excluded'], 1)
        self.assertEqual(result['invalid_excluded'], 3)
        self.assertEqual(result['duplicates_excluded'], 1)

    def test_reordered_columns_and_multiple_windows(self):
        result = summarize_frames(profile(['0,1000100,100,'], 'Flags,FrameCompleted,IntendedVsync,') + '\n' +
                                  profile(['0,200,2000200,']))
        self.assertEqual(result['samples'], 2)

    def test_missing_data_or_schema_fails(self):
        for raw in ('no data', profile(['0,100,200,'], 'Flags,Other,FrameCompleted,'),
                    profile(['1,100,200,']), '---PROFILEDATA---\nFlags,IntendedVsync,FrameCompleted\n0,100,200'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                summarize_frames(raw)
