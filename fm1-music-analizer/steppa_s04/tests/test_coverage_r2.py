"""Complete-note coverage must never be upgraded from none to partial."""
import unittest
from matching import score_view


def note(identity, pitch, start, end):
    return dict(note_id=identity, role='lead', pitch=pitch, start_us=start, end_us=end)


def prediction(identity, pitch, start, end, role=None):
    return dict(prediction_id=identity, role=role, pitch=pitch, start_us=start, end_us=end)


class CoverageR2Tests(unittest.TestCase):
    def setUp(self):
        self.notes = [note('r1', 60, 0, 200000), note('r2', 62, 300000, None)]
        self.predictions = [prediction('p1', 60, 0, 200000), prediction('p2', 62, 300000, None)]

    def score(self, coverage, view='complete', role='aggregate', predictions=None):
        return score_view('case', 'policy', self.notes,
                          self.predictions if predictions is None else predictions,
                          role=role, coverage=coverage, view=view,
                          device_role_labels=(role != 'aggregate'), abstained=2)

    def assert_unscored(self, result):
        metrics = result['metrics']
        self.assertEqual(metrics['coverage'], 'none')
        for field in ('tp', 'fp', 'fn', 'ambiguous', 'precision', 'recall', 'f1'):
            self.assertIsNone(metrics[field], field)
        self.assertEqual(metrics['abstained'], 2)
        for field in ('pairs', 'ambiguous_reference_ids', 'ambiguous_prediction_ids'):
            self.assertEqual(result[field], [], field)

    def test_unknown_reference_and_prediction_ends_preserve_none(self):
        self.assert_unscored(self.score('none'))

    def test_none_is_preserved_for_per_role_and_empty_predictions(self):
        self.assert_unscored(self.score('none', role='lead', predictions=[]))

    def test_exhaustive_can_be_downgraded_to_partial(self):
        result = self.score('exhaustive')['metrics']
        self.assertEqual((result['coverage'], result['tp'], result['fn'], result['recall']),
                         ('partial', 1, 0, 1.0))
        for field in ('fp', 'precision', 'f1'):
            self.assertIsNone(result[field])

    def test_partial_remains_partial(self):
        predictions = [prediction('p1', 60, 0, 200000, 'lead')]
        metrics = self.score('partial', role='lead', predictions=predictions)['metrics']
        self.assertEqual((metrics['coverage'], metrics['tp'], metrics['fn']), ('partial', 1, 0))
        self.assertIsNone(metrics['f1'])

    def test_attack_still_counts_unpaired_notes(self):
        metrics = self.score('exhaustive', view='attack')['metrics']
        self.assertEqual((metrics['coverage'], metrics['tp'], metrics['fp'], metrics['fn']),
                         ('exhaustive', 2, 0, 0))
        self.assertEqual(metrics['f1'], 1.0)

    def test_complete_empty_predictions_count_misses_when_reference_known(self):
        self.notes = self.notes[:1]
        metrics = self.score('exhaustive', predictions=[])['metrics']
        self.assertEqual((metrics['coverage'], metrics['tp'], metrics['fp'], metrics['fn']),
                         ('exhaustive', 0, 0, 1))
        self.assertEqual((metrics['recall'], metrics['f1']), (0.0, 0.0))
        self.assertIsNone(metrics['precision'])


if __name__ == '__main__':
    unittest.main()
