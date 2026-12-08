"""Independent brute-force oracle for small synthetic note assignments."""
from fractions import Fraction
from itertools import product
import random
import unittest
from matching import match


def oracle(refs, preds, tolerance, full):
    # Enumerate assignments directly; no graph, flow or weighted scalar cost.
    candidates = []
    for assignment in product(range(-1, len(preds)), repeat=len(refs)):
        indices = [i for i in assignment if i != -1]
        if len(set(indices)) != len(indices):
            continue
        pairs, attacks, ends = [], 0, 0
        for i, j in enumerate(assignment):
            if j == -1:
                continue
            rid, rs, re = refs[i]
            pid, ps, pe = preds[j]
            a = abs(rs - ps)
            if a > tolerance:
                break
            e = None
            if full:
                if re is None or pe is None:
                    break
                e = abs(re - pe)
                if e > max(50000, Fraction(re-rs, 5)):
                    break
            pairs.append((rid, pid, a, e))
            attacks += a
            ends += e or 0
        else:
            candidates.append(((-len(pairs), attacks, ends), tuple(sorted(pairs))))
    best = min(cost for cost, _ in candidates)
    optimal = [pairs for cost, pairs in candidates if cost == best]
    chosen = min(optimal)
    ambiguous_refs, ambiguous_preds = [], []
    for rid, *_ in refs:
        partners = {next((p[1] for p in rows if p[0] == rid), None) for rows in optimal}
        if len(partners) > 1:
            ambiguous_refs.append(rid)
    for pid, *_ in preds:
        partners = {next((p[0] for p in rows if p[1] == pid), None) for rows in optimal}
        if len(partners) > 1:
            ambiguous_preds.append(pid)
    return dict(tp=len(chosen), fp=len(preds)-len(chosen), fn=len(refs)-len(chosen),
                pairs=[dict(reference_id=r,prediction_id=p,attack_error_us=a,end_error_us=e)
                       for r,p,a,e in chosen],
                ambiguous_reference_ids=sorted(ambiguous_refs),
                ambiguous_prediction_ids=sorted(ambiguous_preds))


def cases():
    # Exhaustive small grids: sizes 0-2, two onsets, known/unknown ends.
    shapes = [(0, None), (0, 200000), (50000, 250000), (50001, 450004)]
    for nr, np in product(range(3), repeat=2):
        for r in product(shapes, repeat=nr):
            for p in product(shapes, repeat=np):
                refs = [(f'r{i}', *row) for i, row in enumerate(r)]
                preds = [(f'p{i}', *row) for i, row in enumerate(p)]
                for tolerance, full in [(50000, False), (20000, False), (50000, True)]:
                    yield refs, preds, tolerance, full
    # Deterministic varied 0-4 note fixtures, including end tolerance boundaries.
    rng = random.Random(20261208)
    for _ in range(160):
        def notes(prefix):
            out = []
            for i in range(rng.randrange(5)):
                start = rng.choice([0, 19999, 20000, 20001, 49999, 50000, 50001, 100000])
                duration = rng.choice([None, 0, 49999, 50000, 50001, 200000, 400003])
                out.append((f'{prefix}{i}', start, None if duration is None else start+duration))
            return out
        yield notes('r'), notes('p'), rng.choice([0, 20000, 50000]), rng.choice([True, False])


class MatchOracleR2Tests(unittest.TestCase):
    def test_exact_oracle_and_input_order(self):
        count = 0
        for refs, preds, tolerance, full in cases():
            expected = oracle(refs, preds, tolerance, full)
            with self.subTest(case=count):
                self.assertEqual(match(refs,preds,tolerance=tolerance,full=full),expected)
                self.assertEqual(match(refs[::-1],preds[::-1],tolerance=tolerance,full=full),expected)
            count += 1
        self.assertEqual(count, 1483)


if __name__ == '__main__':
    unittest.main()
