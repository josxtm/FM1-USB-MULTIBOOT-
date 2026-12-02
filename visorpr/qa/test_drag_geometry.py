import unittest
from drag_geometry import safe_drag_delta


class DragGeometryTest(unittest.TestCase):
    def test_prefers_vertical_gap_over_overlapping_horizontal_nodes(self):
        nodes = {'target': (120, 0, 228, 44), 'left': (0, 0, 108, 44),
                 'right': (240, 0, 348, 44), 'bottom': (0, 400, 108, 444)}
        self.assertEqual(safe_drag_delta(nodes, 'target'), (0, 100))

    def test_reverse_direction_inside_envelope(self):
        nodes = {'target': (120, 100, 228, 144), 'left': (0, 0, 108, 44),
                 'right': (240, 0, 348, 44), 'bottom': (0, 400, 108, 444)}
        self.assertEqual(safe_drag_delta(nodes, 'target', -1), (0, -100))

    def test_falls_back_to_other_direction(self):
        nodes = {'target': (120, 0, 228, 44), 'left': (0, 0, 108, 44),
                 'right': (240, 0, 348, 44), 'bottom': (0, 400, 108, 444)}
        self.assertEqual(safe_drag_delta(nodes, 'target', -1), (0, 100))

    def test_no_safe_space_is_failure(self):
        with self.assertRaises(ValueError):
            safe_drag_delta({'target': (0, 0, 108, 44), 'next': (120, 0, 228, 44)}, 'target')
