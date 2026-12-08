"""Closed-form uniform complete matching: exact results and fallback."""
import unittest
from unittest.mock import patch
import matching

class UniformMatchingTests(unittest.TestCase):
    def test_rectangles_and_singletons_without_flow(self):
        for full in (False, True):
            for n,m in ((1,1),(1,4),(4,1),(3,5),(5,3),(24,24)):
                with self.subTest(full=full,n=n,m=m):
                    refs=[(f"r{i:03}",0,100000) for i in range(n)]
                    preds=[(f"p{i:03}",1000,101000) for i in range(m)]
                    with patch.object(matching,"solve",side_effect=AssertionError("unexpected flow")):
                        result=matching.match(refs[::-1],preds[::-1],full=full)
                    k=min(n,m)
                    self.assertEqual((result["tp"],result["fp"],result["fn"]),(k,m-k,n-k))
                    self.assertEqual(result["pairs"],[
                        dict(reference_id=f"r{i:03}",prediction_id=f"p{i:03}",
                             attack_error_us=1000,end_error_us=1000 if full else None)
                        for i in range(k)])
                    ambiguous=n>1 or m>1
                    self.assertEqual(result["ambiguous_reference_ids"],[x[0] for x in refs] if ambiguous else [])
                    self.assertEqual(result["ambiguous_prediction_ids"],[x[0] for x in preds] if ambiguous else [])

    def test_complete_nonuniform_uses_general_solver(self):
        with patch.object(matching,"solve",wraps=matching.solve) as solve:
            result=matching.match([("r0",0,100000),("r1",1000,101000)],
                                  [("p0",0,100000),("p1",1000,101000)],full=True)
        self.assertGreater(solve.call_count,0)
        self.assertEqual(result["tp"],2)
        self.assertEqual([x["attack_error_us"] for x in result["pairs"]],[0,0])
        self.assertEqual(result["ambiguous_reference_ids"],[])

    def test_incomplete_uniform_component_uses_general_solver(self):
        # Equal feasible attack errors in a three-edge chain; missing r0-p1 edge.
        refs=[("r0",0,100000),("r1",20000,120000)]
        preds=[("p0",10000,110000),("p1",30000,130000)]
        with patch.object(matching,"solve",wraps=matching.solve) as solve:
            result=matching.match(refs,preds,tolerance=10000,full=True)
        self.assertGreater(solve.call_count,0)
        self.assertEqual(result["tp"],2)
        self.assertEqual(result["ambiguous_reference_ids"],[])

    def test_mixed_components_and_empty(self):
        result=matching.match([("r0",0,100000),("r1",0,100000),("r2",200000,300000)],
                              [("p0",0,100000),("p1",0,100000),("p2",200000,300000)],full=True)
        self.assertEqual(result["tp"],3)
        self.assertEqual(result["ambiguous_reference_ids"],["r0","r1"])
        self.assertEqual(result["ambiguous_prediction_ids"],["p0","p1"])
        self.assertEqual(matching.match([],[],full=True)["pairs"],[])

if __name__=="__main__":
    unittest.main()
