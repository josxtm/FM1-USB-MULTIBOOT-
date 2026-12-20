import unittest
from dataclasses import replace
from model import fixture, initial, recover, restore, update

class Model(unittest.TestCase):
    def setUp(self):
        self.s = initial('OLD-MODEL')
        self.a = fixture('OLD-MODEL', 2, 'candidate')

    def baseline(self, s):
        self.assertEqual(s.active, self.s.active)
        self.assertEqual(s.slots[s.active], self.s.slots[self.s.active])
        self.assertIsNone(s.receipt)
        self.assertEqual(s.phase, 'stable')

    def test_01_commit_both_profiles(self):
        for profile in ('OLD-MODEL','NEW-MODEL'):
            s=initial(profile); a=fixture(profile, 2, 'candidate')
            c=update(s,a)
            self.assertEqual(c.active,1)
            self.assertEqual(c.slots[0],s.slots[0])
            self.assertEqual(c.receipt,(2,a.digest))
            self.assertEqual(recover(c),c)

    def test_02_wrong_layout_both_directions(self):
        for src,dst in [('NEW-MODEL','OLD-MODEL'),('OLD-MODEL','NEW-MODEL')]:
            s=initial(src)
            with self.assertRaisesRegex(ValueError,'incompatible'):
                update(s, fixture(dst, 2, 'candidate'))
            self.assertEqual(s,initial(src))

    def test_03_wrong_product(self):
        with self.assertRaises(ValueError):
            update(self.s, replace(self.a,target='OTHER'))

    def test_04_bad_digest(self):
        with self.assertRaises(ValueError):
            update(self.s,replace(self.a,payload=b'bad'))

    def test_05_invalid_lengths(self):
        for data in (b'',b'X'*129):
            from hashlib import sha256
            with self.assertRaises(ValueError):
                update(self.s,replace(self.a,payload=data,digest=sha256(data).hexdigest()))

    def test_06_cut_before_staging(self):
        self.baseline(update(self.s,self.a,'before_stage'))

    def test_07_cut_mid_staging(self):
        self.baseline(update(self.s,self.a,'partial'))

    def test_08_cut_after_staging(self):
        self.baseline(update(self.s,self.a,'staged'))

    def test_09_cut_during_trial(self):
        self.baseline(update(self.s,self.a,'trial'))

    def test_10_cut_immediately_before_commit(self):
        self.baseline(update(self.s,self.a,'before_commit'))

    def test_11_cut_after_commit_lost_ack(self):
        self.assertEqual(update(self.s,self.a,'after_commit'),update(self.s,self.a))

    def test_12_failed_trial_rolls_back(self):
        self.baseline(update(self.s,self.a,trial_ok=False))

    def test_13_staged_corruption_prevents_activation(self):
        self.baseline(update(self.s,self.a,corrupt_staged=True))

    def test_14_old_or_replayed_version(self):
        c=update(self.s,self.a)
        for version in (1,2):
            with self.assertRaisesRegex(ValueError,'stale'):
                update(c,fixture('OLD-MODEL',version,'later'))

    def test_15_corruption_after_commit_returns_to_previous(self):
        c=update(self.s,self.a)
        self.baseline(recover(replace(c,slots=(c.slots[0],None))))

    def test_16_manual_recovery_if_both_unusable(self):
        bad=recover(replace(update(self.s,self.a),slots=(None,None)))
        self.assertEqual(bad.phase,'manual_recovery')
        self.assertIsNone(bad.receipt)
        with self.assertRaises(ValueError):
            restore(bad,fixture('NEW-MODEL',1,'backup'))
        good=restore(bad,self.s.slots[0])
        self.assertEqual(good.slots[good.active],self.s.slots[0])
        self.assertEqual(recover(good),good)
        self.assertIsNone(good.receipt)

    def test_17_invalid_active_during_trial_never_boots_candidate(self):
        pre=replace(self.s,slots=(None,self.a),phase='trial')
        self.assertEqual(recover(pre).phase,'manual_recovery')

    def test_18_later_interruption_keeps_last_stable_bytes(self):
        c=update(self.s,self.a)
        cut=update(c,fixture('OLD-MODEL',3,'later'),'partial')
        self.assertEqual(cut.active,c.active)
        self.assertEqual(cut.slots[cut.active],self.a)
        self.assertEqual(cut.receipt,c.receipt)

    def test_19_failed_trial_candidate_not_used_as_recovery(self):
        rolled=update(self.s,self.a,trial_ok=False)
        self.assertIsNone(rolled.slots[1])
        bad=recover(replace(rolled,slots=(None,rolled.slots[1])))
        self.assertEqual(bad.phase,'manual_recovery')
        self.assertIsNone(bad.receipt)
