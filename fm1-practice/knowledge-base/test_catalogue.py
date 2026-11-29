import unittest
from refresh_catalogue import hub_rows,collection_rows
class CatalogueTest(unittest.TestCase):
    def test_hub(self):
        d={"firmwares":[{"name":"Example","id":"ex","product":"FM-1","repo":"owner/example","version":"1.2","published":"2026-11-28","rating":{"average":4.8,"count":15},"installs":99,"picture":"img/test.webp"},{"name":"Wrong device","id":"smk","product":"SMK-37"}]}
        r=hub_rows(d,{"hub_rows":[]})
        self.assertEqual(len(r),1);self.assertEqual(r[0]["rating"],4.8);self.assertEqual(r[0]["installs"],99);self.assertEqual(r[0]["date"],"2026-11-28")
        self.assertNotIn("downloads",r[0])
    def test_collection(self):
        d={"firmwares":[{"repo":"x/fm1-new","upstream_releases":[{"name":"new.fwsc","tag":"v1","published":"2026-11-28"}]},{"repo":"x/fm1-flasher","upstream_releases":[{"name":"x.fwsc"}]}]}
        self.assertEqual(len(collection_rows(d,[],{})),1)
    def test_no_fabricated_metrics(self):
        r=hub_rows({"firmwares":[{"id":"a","name":"A"}]},{"hub_rows":[]})[0]
        self.assertIsNone(r["rating"]);self.assertIsNone(r["votes"]);self.assertIsNone(r["installs"])
if __name__=="__main__":unittest.main()
