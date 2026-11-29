import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("fm1_coverage", Path(__file__).with_name("coverage.py"))
coverage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(coverage)

class CoverageV070(unittest.TestCase):
    def test_outcomes_and_versions(self):
        rows = [{"key":str(i),"name":name,"version":"1.0","src":"hub"} for i,name in enumerate(["A","B","C","D","E"])]
        snapshot = {"hub_rows":rows,"external_rows":[],"updated":"2026-11-29"}
        index = {"tutorials":[{"firmware":"A","ver":"v1.0","src":"https://example.org/a","typ":"manual"}],"catalogue":[],"extra_leads":[]}
        investigations = {str(i):{"status":status,"date":"2026-11-29","reason":"test","searches":[{"url":"https://example.org","result":"test"}]} for i,status in enumerate(["DOCUMENTACION INSUFICIENTE","MANUAL NO LOCALIZADO","BLOQUEADO"],1)}
        d = coverage.build(snapshot,index,investigations)
        self.assertEqual(d["total"],5)
        self.assertEqual(len(d["estados"]),5)
        self.assertEqual(next(x for x in d["filas"] if x["id"]=="0")["coincidencia_version"],"EXACTA TEXTUAL")
        with self.assertRaises(ValueError):
            coverage.build(snapshot,index,{"1":{"status":"BLOQUEADO"}})
