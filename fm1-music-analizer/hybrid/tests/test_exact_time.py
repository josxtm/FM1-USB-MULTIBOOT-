import json
import unittest
from fractions import Fraction
from exact_time import Token, accepted_times, emission, payload


def row(end='20.0', onset='19.9', duration='0.1'):
    return ('[{"onset":'+onset+',"end":'+end+',"duration":'+duration+'}]').encode()


class ExactTimeTests(unittest.TestCase):
    def test_fin(self):
        for end in ('19.999999999999999999', '20.0'):
            self.assertEqual(accepted_times(row(end), 882000, 44100)[0][1], end)
        with self.assertRaisesRegex(ValueError, 'INTERVAL'):
            accepted_times(row('20.000000000000000001'), 882000, 44100)

    def test_nonintegral_support(self):
        accepted_times(row('0.333333333333333333', '0'), 1, 3)
        with self.assertRaisesRegex(ValueError, 'INTERVAL'):
            accepted_times(row('0.333333333333333334', '0'), 1, 3)

    def test_exact_conversion(self):
        source = Token('0.00010000000000000003')
        candidate = emission(source)
        self.assertEqual(candidate, '1.0000000000000003e-4')
        self.assertEqual(Fraction(source), Fraction(candidate))
        self.assertEqual(emission(candidate), candidate)
        self.assertEqual(emission(Token('-0.0')), '-0.0')

    def test_profile(self):
        for value in ('1e-19', '1e-018', '-1', '1234567890', '0.123456789012345678901', '0.'+'1'*64):
            with self.subTest(value=value), self.assertRaises(ValueError):
                emission(Token(value))

    def test_duration(self):
        for value in ('-0.0', '0', '"0.1"', 'NaN'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                accepted_times(row(duration=value), 882000, 44100)
        self.assertIsNone(accepted_times(row(duration='null'), 882000, 44100)[0][2])

    def test_duplicate_and_invalid_shape(self):
        for raw in (b'[{"onset":0,"onset":1,"end":2,"duration":1}]', b'{}', b'[null]', b'[{"onset":0,"end":1}]'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                accepted_times(raw, 882000, 44100)

    def test_stock_bytes_and_quarantine(self):
        result = {'schema':'test','candidates':[{'archive_row':0,'quarantine':False,'onset':19.9,'end':20.0,'duration':0.1,'confidence':None,'role':'texto "end": 20.0 ñ'}, {'archive_row':3,'quarantine':True,'onset':1e-19,'end':0.0,'duration':None}]}
        stock = (json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
        self.assertEqual(payload(result, accepted_times(row(),882000,44100)), stock)
        exact = payload(result,accepted_times(row('19.999999999999999999'),882000,44100))
        self.assertEqual(exact,stock.replace(b'"end": 20.0,',b'"end": 19.999999999999999999,',1))
        self.assertEqual(json.loads(exact),json.loads(stock))

    def test_row_binding(self):
        with self.assertRaises(ValueError):
            payload({'candidates':[]}, accepted_times(row(),882000,44100))
        with self.assertRaises(ValueError):
            payload({'candidates':[{'quarantine':False,'archive_row':1}]}, accepted_times(row(),882000,44100))


if __name__ == '__main__':
    unittest.main()
