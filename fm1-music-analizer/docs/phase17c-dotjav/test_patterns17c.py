import os
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from patterns17c import manual, evaluate, ratios, upstream, write


class PatternTests(unittest.TestCase):
    def test_denominators(self):
        self.assertEqual(ratios(4,1,4)['precision'],.8)
        self.assertEqual(ratios(4,1,4)['recall'],.5)
        self.assertIsNone(ratios(0,0,3)['precision'])

    def test_abstain_has_no_practice_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'not-created.html'
            self.assertEqual(manual([],p,141)['eligible_distinct_grids'],0)
            self.assertFalse(p.exists())

    def test_exact_period_not_counted_twice(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'private.html'
            base=[(0,36),(5,38)]
            double=base+[(16+i,p) for i,p in base]
            result=manual([('grave',2,0,double,'det'),('grave',1,4,base,'bp')],p,141)
            self.assertEqual(result['eligible_distinct_grids'],1)
            self.assertEqual(p.read_text().count('<section>'),1)

    def test_simultaneous_notes_not_silently_removed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'not-created.html'
            result=manual([('grave',1,0,[(1,35),(1,38)],'det')],p,141)
            self.assertEqual(result['eligible_distinct_grids'],0)
            self.assertFalse(p.exists())

    def test_tampered_seal_never_opens_reference(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); missing=p/'ref.json'
            write(p/'integrity.json',{})
            with patch('patterns17c.upstream',return_value=(SimpleNamespace(BANDS={"grave":None,"melodico":None}),None)),patch('patterns17c.digest') as verify:
                with self.assertRaisesRegex(ValueError,'not opened'):
                    evaluate(p,p,missing,p/'no.html')
                verify.assert_not_called()

    def test_repeated_omission_is_not_exact(self):
        e,_=upstream(os.environ.get('FM1_DOCS',Path(__file__).resolve().parents[1]))
        r,rb,_=e.project([(36,0,.1),(38,.25,.35),(40,.5,.6),(36,2,2.1),(38,2.25,2.35),(40,2.5,2.6)],(28,47),120,4,0)
        obs,ob,_=e.project([(36,0,.1),(38,.25,.35),(36,2,2.1),(38,2.25,2.35)],(28,47),120,4,0)
        self.assertEqual(e.inspect(obs,ob)[0]['shape'],'REPEATED')
        self.assertNotEqual(e.signatures(r,1,0),e.signatures(obs,1,0))


if __name__=='__main__':
    unittest.main()
