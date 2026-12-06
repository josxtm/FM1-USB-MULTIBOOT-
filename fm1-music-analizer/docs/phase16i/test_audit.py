import copy
import unittest

from audit import LINK, classify, ledger, match, summarize


def control():
    return {
        'repair_to_raw_identity': LINK, 'group_to_repair_identity': LINK, 'audio_duration': 1.0,
        'raw': [{'raw_id': 3, 'pitch': 60, 'onset_original': .1, 'end_original': .4},
                {'raw_id': 9, 'pitch': 60, 'onset_original': .6, 'end_original': .8}],
        'tokens': [{'raw_id': 9, 'token_index': 1, 'decision': 'discarded', 'discard_reason': 'score_below_threshold'},
                   {'raw_id': 3, 'token_index': 0, 'decision': 'kept', 'discard_reason': None}],
        'repair': [{'raw_id': 3, 'repair_index': 0, 'candidate_id': None, 'token_index': 0, 'pitch': 60,
                    'inserted': False,'onset_original': .1, 'end_original': .5}],
        'grouped': [{'raw_id': 3, 'repair_index': 0, 'candidate_id': None, 'pitch': 60, 'onset': .1, 'end': .5}],
        'windows': [], 'stock_tracks': [{'is_drum': False, 'notes': [[.1, .5, 60]]}, {'is_drum': True, 'notes': [[.1, .2, 36]]}],
    }


class AuditTests(unittest.TestCase):
    def test_exact_lookup_and_unchanged(self):
        t=control()
        original=copy.deepcopy(t)
        v=ledger(t)
        self.assertEqual(t,original)
        self.assertEqual([x['raw_id'] for x in v],[3,9])
        self.assertEqual([x['decision'] for x in v],['ABSTAIN','ABSTAIN'])
        self.assertIsNone(v[1]['repair'])

    def test_fail_without_verified_link(self):
        t=control()
        t['group_to_repair_identity']='unresolved'
        with self.assertRaises(ValueError): ledger(t)

    def test_fail_on_bad_token(self):
        t=control()
        t['repair'][0]['token_index']=7
        with self.assertRaises(ValueError): ledger(t)

    def test_fail_if_edit_reaches_stock(self):
        t=control()
        t['grouped'][0]['end']=.4
        with self.assertRaises(ValueError): ledger(t)

    def test_fail_on_duplicate_index(self):
        t=control()
        t['repair']*=2
        with self.assertRaises(ValueError): ledger(t)

    def test_maximum_and_ambiguous(self):
        self.assertEqual(match([[0,1],[0]]),2)
        self.assertEqual(match([[0],[0]]),1)
        self.assertEqual([match([[0],[0]],j) for j in (0,1)],[1,1])

    def test_operations_separate(self):
        o=summarize(control(),[(60,.1,.4),(60,.6,.8)],False)
        self.assertEqual(o['attack']['raw_to_repair']['lost'],{'score_below_threshold':1})
        self.assertEqual(o['complete']['raw_to_repair']['lost'],{'end':1,'score_below_threshold':1})
        self.assertEqual(o['applied'],0)
        self.assertEqual(o['kit_rows'],1)

    def test_support_not_an_attack_shift(self):
        v={'raw':(60,.7,1.02),'repair':(60,.7,.98)}
        self.assertEqual(classify('raw','repair',v,(60,.7,.98),False,False,True,1.0),'audio_support')

    def test_insertion_without_link_is_rejected(self):
        t=control()
        t['repair'].append(dict(t['repair'][0],raw_id=None,token_index=None,inserted=True,candidate_id='0/0/1',repair_index=1))
        with self.assertRaisesRegex(ValueError,'Inserción'): ledger(t)


if __name__=='__main__':
    unittest.main()
