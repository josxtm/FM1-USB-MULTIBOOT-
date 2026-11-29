import unittest
from emulator_qa import safe_url,select
class SelectionTests(unittest.TestCase):
    def test_urls(self):
        self.assertTrue(safe_url("https://example.org/emu/"))
        for bad in ("http://example.org","https://127.0.0.1","https://localhost","https://a:b@example.org","",None):
            self.assertFalse(safe_url(bad))
    def test_priority(self):
        snap={"hub_rows":[{"key":"b","name":"B","play":"https://example.org/b"},{"key":"a","name":"AMB-1","play":"https://example.org/a"},{"key":"n","name":"No link","play":""}],"external_rows":[]}
        rows,ordered,chosen,by_name=select(snap,{"tutorials":[]},0,1)
        self.assertEqual(len(rows),3);self.assertEqual(len(ordered),2);self.assertEqual(chosen[0]["key"],"a")
if __name__=="__main__": unittest.main()
