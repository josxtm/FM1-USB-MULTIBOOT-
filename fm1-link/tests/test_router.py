import unittest
from unittest.mock import Mock
from router import validate_routes, parse_ports, apply

def route(a, b):
    return {"source": a, "destination": b}

class RouterTest(unittest.TestCase):
    def test_fanout(self):
        self.assertEqual(validate_routes([route("20:0","24:0"),route("20:0","28:0")]),
                         [("20:0","24:0"),("20:0","28:0")])
    def test_cycle(self):
        with self.assertRaises(ValueError):
            validate_routes([route("20:0","24:0"),route("24:0","28:0"),route("28:0","20:0")])
    def test_self(self):
        with self.assertRaises(ValueError):
            validate_routes([route("020:0","20:00")])
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate_routes([route("20:0","24:0"),route("20:0","024:0")])
    def test_injection(self):
        with self.assertRaises(ValueError):
            validate_routes([route("20:0;echo","24:0")])
    def test_parse(self):
        self.assertEqual(parse_ports("client 20: 'MiniLab' [type=kernel]\n    0 'MIDI'\n"), {"20:0"})
    def test_missing_port_preflight(self):
        run = Mock(side_effect=["client 20: 'K'\n    0 'MIDI'\n","client 24: 'F'\n    0 'MIDI'\n"])
        with self.assertRaises(ValueError):
            apply([("20:0","24:0"),("20:0","28:0")], run)
        self.assertEqual(run.call_count, 2)
    def test_apply(self):
        run = Mock(side_effect=["client 20: 'K'\n    0 'MIDI'\n","client 24: 'F'\n    0 'MIDI'\n",""])
        apply([("20:0","24:0")],run)
        run.assert_called_with("20:0","24:0")

if __name__ == "__main__":
    unittest.main()
