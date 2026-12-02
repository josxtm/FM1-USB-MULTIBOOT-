import unittest
from scale_drag import comparable_drag, inside, separated


class ScaleDragTest(unittest.TestCase):
    def test_selects_longest_safe_gesture_and_avoids_overlay(self):
        nodes = {'a': (0,0,108,44), 'b': (200,0,308,44)}
        overlay = (0,44,150,300)
        plan = comparable_drag(nodes, dict(reversed(list(nodes.items()))), (0,0,400,300), [overlay])
        self.assertEqual(plan.node, 'b')
        self.assertEqual(plan.delta, (0,100))
        self.assertTrue(separated(plan.swept, overlay, 4))

    def test_dense_graph_reports_no_safe_gesture(self):
        nodes = {str(i): (i*118,0,i*118+108,44) for i in range(10)}
        self.assertIsNone(comparable_drag(nodes, nodes, (0,0,1170,44)))

    def test_different_layout_is_not_comparable(self):
        with self.assertRaises(ValueError):
            comparable_drag({'a':(0,0,108,44)}, {'a':(1,0,109,44)}, (0,0,300,300))

    def test_rejects_empty_and_clipped_or_invalid_bounds(self):
        for nodes in ({}, {'a':(0,0,0,44)}, {'a':(-1,0,108,44)}, {'a':(0,0,400,44)}):
            with self.subTest(nodes=nodes), self.assertRaises(ValueError):
                comparable_drag(nodes, nodes, (0,0,300,300))

    def test_shorter_valid_gesture_when_space_limited(self):
        nodes = {'a':(0,0,108,44)}
        plan = comparable_drag(nodes, nodes, (0,0,108,100))
        self.assertEqual(plan.delta, (0,56))
        self.assertTrue(inside(plan.swept, (0,0,108,100)))

    def test_100_nodes_and_overlays(self):
        nodes = {f'n{i:03}': ((i%10)*150,(i//10)*100,(i%10)*150+108,(i//10)*100+44) for i in range(100)}
        overlay = (0,0,750,500)
        plan = comparable_drag(nodes, nodes, (0,0,1500,1000), [overlay])
        self.assertIsNotNone(plan)
        self.assertTrue(separated(plan.swept, overlay, 4))
        self.assertTrue(all(separated(plan.swept, r, 4) for k,r in nodes.items() if k != plan.node))

    def test_rejects_malformed_config(self):
        nodes = {'a':(0,0,108,44)}
        for kwargs in ({'margin':-1}, {'min_distance':0}, {'min_distance':101}, {'max_distance':10001}, {'overlays':[(0,1,1,1)]}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                comparable_drag(nodes, nodes, (0,0,300,300), **kwargs)


if __name__ == '__main__':
    unittest.main()
