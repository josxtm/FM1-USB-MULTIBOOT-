import unittest
from emulator_qa import safe_url,select,plan_fingerprint,resume_plan
class SelectionTests(unittest.TestCase):
    def test_urls(self):
        self.assertTrue(safe_url("https://example.org/emu/"))
        for bad in ("http://example.org","https://127.0.0.1","https://localhost","https://a:b@example.org","",None):
            self.assertFalse(safe_url(bad))
    def test_priority(self):
        snap={"hub_rows":[{"key":"b","name":"B","play":"https://example.org/b"},{"key":"a","name":"AMB-1","play":"https://example.org/a"},{"key":"n","name":"No link","play":""}],"external_rows":[]}
        rows,ordered,chosen,by_name=select(snap,{"tutorials":[]},0,1)
        self.assertEqual(len(rows),3);self.assertEqual(len(ordered),2);self.assertEqual(chosen[0]["key"],"a")
class ResumeTests(unittest.TestCase):
    def setUp(self):
        self.row={"key":"a","name":"AMB-1","version":"1","play":"https://example.org/a"}
        self.other={"key":"b","name":"B","version":"2","play":"https://example.org/b"}
        self.plan=plan_fingerprint(b"catalogue",b"index",25,b"engine")
        self.result={"id":"a","firmware":"AMB-1","catalogue_version":"1",
                     "url":self.row["play"],"physical":"NOT_EXECUTED","exercise":"NOT_EXECUTED",
                     "observed_at_utc":"2026-11-30T00:00:00Z","status":"PAGE_LOADED_ONLY",
                     "startup":"NOT_EXECUTED","errors":[]}
    def resume(self,result=None,plan=None,retest=False):
        previous={"plan":plan or self.plan,"results":[result or self.result]}
        return resume_plan([self.row,self.other],[self.row,self.other],previous,self.plan,retest)
    def test_only_new_observation_needed(self):
        prior,pending=self.resume()
        self.assertEqual(list(prior),["a"])
        self.assertEqual(pending,[self.other])
    def test_retest_and_errors(self):
        self.assertEqual(len(self.resume(retest=True)[1]),2)
        for changes in ({"status":"HTTP_ERROR"},{"errors":["error"]},{"startup":"ADAPTER_MISMATCH"}):
            self.assertEqual(len(self.resume(dict(self.result,**changes))[1]),2)
    def test_input_or_engine_change_rejected(self):
        for plan in (plan_fingerprint(b"other",b"index",25,b"engine"),
                     plan_fingerprint(b"catalogue",b"other",25,b"engine"),
                     plan_fingerprint(b"catalogue",b"index",25,b"other"),
                     plan_fingerprint(b"catalogue",b"index",30,b"engine")):
            with self.assertRaises(ValueError): self.resume(plan=plan)
    def test_wrong_version_url_or_hardware_claim_rejected(self):
        for changes in ({"catalogue_version":"2"},{"url":"https://example.org/wrong"},
                        {"physical":"PASSED"},{"exercise":"PASSED"},{"observed_at_utc":None}):
            with self.assertRaises(ValueError): self.resume(dict(self.result,**changes))
    def test_duplicate_and_legacy_results_rejected(self):
        for previous in ({"plan":self.plan,"results":[self.result,self.result]},
                         {"catalogue_date":"2026-11-30","results":[self.result]}):
            with self.assertRaises(ValueError):
                resume_plan([self.row],[self.row],previous,self.plan)
    def test_no_resume_fresh_plan(self):
        self.assertEqual(resume_plan([self.row],[self.row],None,self.plan),({},[self.row]))

if __name__=="__main__": unittest.main()
