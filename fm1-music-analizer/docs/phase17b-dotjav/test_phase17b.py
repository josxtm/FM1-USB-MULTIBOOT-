import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from phase17b import evaluate, scores, write


class ScoringTests(unittest.TestCase):
    def test_exact_pitch_required(self):
        self.assertEqual(scores([(60, 0, 1)], [(61, 0, 1)], True)[0], set())

    def test_no_extra_credit_for_repeated_emission(self):
        self.assertEqual(scores([(60, 0, 1)], [(60, 0, 1)] * 2, True), ({0}, 1))

    def test_onset_and_duration_are_distinct(self):
        r, p = [(60, 0, .1)], [(60, .01, .17)]
        self.assertEqual(scores(r, p, False)[0], {0})
        self.assertEqual(scores(r, p, True)[0], set())

    def test_augmenting_path_assigns_one_to_one(self):
        r = [(60, .04, 1), (60, .08, 1)]
        p = [(60, .06, 1), (60, 0, 1)]
        self.assertEqual(scores(r, p, True)[0], {0, 1})

    def test_same_total_can_hide_lost_identity(self):
        r = [(60, 0, 1), (61, 0, 1)]
        a = scores(r, [(60, 0, 1)], True)[0]
        b = scores(r, [(61, 0, 1)], True)[0]
        self.assertEqual(len(a), len(b))
        self.assertEqual((len(b-a), len(a-b)), (1, 1))

    def test_rejects_bad_seal_without_opening_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write(root/'seals.json', {'mix.json': 'incorrect'})
            with patch('phase17b.read_reference') as ref:
                with self.assertRaisesRegex(ValueError, 'sealed'):
                    evaluate(root, root/'absent.mid')
                ref.assert_not_called()


if __name__ == '__main__':
    unittest.main()
