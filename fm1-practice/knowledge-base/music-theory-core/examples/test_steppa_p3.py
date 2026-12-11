import copy
import unittest
from steppa_p3 import check, example


class P3Tests(unittest.TestCase):
    def run_check(self, events, root=0):
        return check(events, 'scale-006', root)

    def test_all_roots_and_preservation(self):
        for root in range(12):
            events = example(root)
            before = copy.deepcopy(events)
            result = self.run_check(events, root)
            self.assertTrue(result['exercise_checks_passed'])
            self.assertEqual(events, before)
            self.assertIsNone(result['selected_key'])
            self.assertIsNone(result['confidence'])

    def test_chromatic_note(self):
        events = example(); events[0]['midi'] += 1
        result = self.run_check(events)
        self.assertFalse(result['annotations'][0]['in_scale'])
        self.assertFalse(result['exercise_checks_passed'])

    def test_wrong_attack(self):
        events = example(); events[0]['step'] = 2
        self.assertFalse(self.run_check(events)['attacks_match'])

    def test_missing_and_duplicate(self):
        events = example()
        for candidate in (events[:-1], events+[events[0]]):
            self.assertFalse(self.run_check(candidate)['exercise_checks_passed'])

    def test_overlap(self):
        events = example(); events[4]['duration_ticks'] = 5
        result = self.run_check(events)
        self.assertTrue(any(c['kind']=='OVERLAP' for c in result['conflicts']))
        self.assertFalse(result['exercise_checks_passed'])

    def test_touching(self):
        events = example(); events[4]['duration_ticks'] = 4
        self.assertTrue(any(c['kind']=='NO_GAP' for c in self.run_check(events)['conflicts']))

    def test_loop_boundary(self):
        events = example(); events[-1]['duration_ticks'] = 4
        self.assertTrue(any(c['wrap'] and c['kind']=='NO_GAP' for c in self.run_check(events)['conflicts']))
        events[-1]['duration_ticks'] = 5
        with self.assertRaises(ValueError): self.run_check(events)

    def test_invalid_inputs(self):
        for k, v in [('midi', True), ('track', 'unknown'), ('track', []), ('step', 0), ('duration_ticks', 0)]:
            events = example(); events[0][k] = v
            with self.assertRaises(ValueError): self.run_check(events)
        with self.assertRaises(ValueError): check(example(), 'unknown', 0)
        with self.assertRaises(ValueError): self.run_check(example(), True)

    def test_bounded_input(self):
        with self.assertRaises(ValueError): self.run_check(example()*5)
        with self.assertRaises(ValueError): self.run_check(iter(example()))

    def test_order_independent(self):
        self.assertTrue(self.run_check(list(reversed(example())))['exercise_checks_passed'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
