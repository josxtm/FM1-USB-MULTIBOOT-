import json, unittest
from integrate_unico import integrate, enc, dec, BUNDLE, PAGE, anchor
from package_radar import snapshot_rows
class PipelineTests(unittest.TestCase):
    def fixture(self):
        manual='FM1-PRACTICE-TUTORIALES-test.html'
        old='<article class="fw" data-fw="0"><div class="card"><h2>Example</h2><p>Keep old text.</p></div></article>'
        b={'pages':{manual:enc(old),'keep.html':enc('immutable')},'files':{'a':{'b64':'YQ=='}},'shared':{'key':'value'}}
        t='<script id="bundle" type="application/json">'+json.dumps(b)+'</script><script>const names={\''+manual+'\':\'Manual\'};</script>'
        d={'schema':1,'tutorials':[{'firmware':'Example','goal':'First loop','steps':['Play a note.'],'src':'https://example.com/manual','typ':'Manual','ver':'1','warning':'Trial only'}]}
        return t,d,b,manual
    def test_integrate_and_reapply(self):
        t,d,b,m=self.fixture();patched,r=integrate(t,d,'1.0-KB');new=json.loads(BUNDLE.search(patched).group(2));self.assertEqual(r['links'],1);self.assertEqual(new['pages']['keep.html'],b['pages']['keep.html']);self.assertEqual(new['files'],b['files']);self.assertEqual(new['shared'],b['shared']);self.assertIn('Keep old text.',dec(new['pages'][m]));self.assertIn(PAGE+'#'+anchor('Example'),dec(new['pages'][m]));self.assertIn('First loop',dec(new['pages'][PAGE]));again,r2=integrate(patched,d,'1.0-KB');self.assertEqual(patched,again);self.assertEqual(r2['links'],1)
    def test_reject_unknown_bundle(self):
        with self.assertRaises(ValueError):integrate('<html></html>',self.fixture()[1],'1')
    def test_historical_ratings_dated(self):
        row={'key':'hub:a','name':'A','rating':None};old={'key':'hub:a','name':'A','rating':4.7,'votes':12};a={'schema':1,'updated':'2026-11-29','hub_rows':[row],'external_rows':[]};h={'updated':'2026-11-27','hub_rows':[old],'external_rows':[]};r=snapshot_rows(a,h)[0];self.assertEqual(r['ratingDate'],'2026-11-27');self.assertTrue(r['ratingHistorical']);self.assertEqual(r['votes'],12);self.assertIsNone(row['rating'])
    def test_duplicate_keys_rejected(self):
        r={'key':'hub:a','name':'A','rating':None};a={'schema':1,'updated':'2026-11-29','hub_rows':[r,r],'external_rows':[]};h={'updated':'2026-11-27','hub_rows':[],'external_rows':[]}
        with self.assertRaises(ValueError):snapshot_rows(a,h)
if __name__=='__main__':unittest.main()
