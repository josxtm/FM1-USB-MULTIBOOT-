import unittest
from copy import deepcopy
from paired_feedback import compare_pair, compare_counterbalanced


def trials():
    closed={'feedback':'closed','source_commit':'a'*40,'run_id':'123','build':'release-qa',
            'viewport':(0,0,800,400),'node':'a','delta':(0,100),'duration_ms':850,
            'path_verified':True,'before':{'a':(0,0,108,44),'b':(400,0,508,44)},
            'after':{'a':(0,90,108,134),'b':(400,0,508,44)},
            'stats':{'samples':20,'over_60hz_budget':10,'p50_ms':20,'p95_ms':40,'p99_ms':50}}
    opened=deepcopy(closed);opened['feedback']='open';opened['stats'].update(p50_ms=25,p95_ms=45,p99_ms=55,over_60hz_budget=15)
    return closed,opened


class PairedFeedbackTest(unittest.TestCase):
    def test_comparable_pair_reports_deltas_not_fps(self):
        a,b=trials();result=compare_pair(a,b)
        self.assertEqual(result['delta_p50_ms'],5)
        self.assertEqual(result['delta_over_budget_pp'],25)
        self.assertEqual(result['physical_fps'],'not_measured')

    def test_same_run_and_build_required(self):
        for key in ('source_commit','run_id','build','node','duration_ms','delta','viewport'):
            a,b=trials();b[key]=None
            with self.subTest(key=key),self.assertRaises(ValueError): compare_pair(a,b)

    def test_panel_state_and_path_required(self):
        a,b=trials();b['feedback']='closed'
        with self.assertRaises(ValueError): compare_pair(a,b)
        a,b=trials();b['path_verified']=False
        with self.assertRaises(ValueError): compare_pair(a,b)

    def test_shifted_initial_layout_rejected(self):
        a,b=trials();b['before']['a']=(0,5,108,49)
        with self.assertRaises(ValueError): compare_pair(a,b)

    def test_different_drag_result_rejected(self):
        a,b=trials();b['after']['a']=(0,75,108,119)
        with self.assertRaises(ValueError): compare_pair(a,b)

    def test_unchanged_or_wrong_direction_rejected(self):
        for after in ((0,0,108,44),(0,-90,108,-46)):
            a,b=trials();b['after']['a']=after
            with self.assertRaises(ValueError): compare_pair(a,b)

    def test_other_node_moved_or_missing_rejected(self):
        a,b=trials();b['after']['b']=(410,0,518,44)
        with self.assertRaises(ValueError): compare_pair(a,b)
        a,b=trials();del b['after']['b']
        with self.assertRaises(ValueError): compare_pair(a,b)

    def test_insufficient_or_malformed_timing_rejected(self):
        for update in ({'samples':1},{'over_60hz_budget':21},{'p50_ms':float('nan')},{'p95_ms':1}):
            a,b=trials();b['stats'].update(update)
            with self.subTest(update=update),self.assertRaises(ValueError): compare_pair(a,b)

    def test_tolerates_three_pixel_rounding_only(self):
        a,b=trials();b['before']['a']=(0,3,108,47);b['after']['a']=(0,93,108,137)
        self.assertEqual(compare_pair(a,b)['status'],'comparable')

    def test_invalid_policy_rejected(self):
        a,b=trials()
        for kwargs in ({'tolerance':-1},{'min_samples':0},{'min_samples':True}):
            with self.assertRaises(ValueError): compare_pair(a,b,**kwargs)


class CounterbalancedFeedbackTest(unittest.TestCase):
    def sequence(self):
        a,b=trials()
        c,d=deepcopy(b),deepcopy(a)
        c['stats'].update(p50_ms=30)
        return [a,b,c,d]

    def test_two_orders_and_descriptive_range(self):
        result=compare_counterbalanced(self.sequence())
        self.assertEqual(result['metrics']['delta_p50_ms'],{'median':7.5,'min':5,'max':10})
        self.assertEqual(result['total_samples'],80)
        self.assertEqual([p['order'] for p in result['pairs']],['AB','BA'])
        self.assertEqual(result['causal_effect'],'not_established')

    def test_rejects_missing_or_unbalanced_trials(self):
        seq=self.sequence()
        for other in (seq[:3],seq+[seq[0]],[seq[0],seq[1],seq[3],seq[2]]):
            with self.assertRaises(ValueError): compare_counterbalanced(other)

    def test_rejects_second_pair_provenance_change(self):
        seq=self.sequence()
        for t in seq[2:]: t['run_id']='456'
        with self.assertRaises(ValueError): compare_counterbalanced(seq)

    def test_rejects_pairwise_valid_but_drifting_layout(self):
        seq=self.sequence()
        for t in seq[2:]:
            t['before']['a']=(0,5,108,49)
            t['after']['a']=(0,95,108,139)
        with self.assertRaises(ValueError): compare_counterbalanced(seq)

    def test_rejects_invalid_second_pair_samples(self):
        seq=self.sequence()
        seq[2]['stats']['samples']=1
        with self.assertRaises(ValueError): compare_counterbalanced(seq)
