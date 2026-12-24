"""QA-only jsonschema dependency; runtime envelope remains standard library."""
import copy,json,os,pathlib,subprocess,sys,unittest
from jsonschema import Draft202012Validator
P=pathlib.Path(__file__).resolve().parent
S=Draft202012Validator(json.loads((P/"envelope.schema.json").read_text()))
ROOT=pathlib.Path(os.environ["NEXUS_ENVELOPE_INPUTS"]).resolve()
class SchemaTests(unittest.TestCase):
    def get(self,name):
        return json.loads(subprocess.check_output([sys.executable,*["-O"]*bool(sys.flags.optimize),"-B",str(P/"envelope.py"),"--workspace",str(ROOT),name],timeout=10))
    def test_schema_valid(self):Draft202012Validator.check_schema(S.schema)
    def test_outputs_validate(self):
        for name in ("core","history","guide","timing","catalog"):S.validate(self.get(name+".json"))
    def test_admission_not_granted(self):
        data=self.get("core.json");data["production_admission"]="GRANTED";self.assertFalse(S.is_valid(data))
    def test_no_payload(self):
        data=self.get("core.json");data["payload"]={"secret":"placeholder"};self.assertFalse(S.is_valid(data))
    def test_mismatched_adapter(self):
        data=self.get("catalog.json");data["adapter_id"]="guide";self.assertFalse(S.is_valid(data))
    def test_unknown_status(self):
        data=self.get("timing.json");data["reported_disposition"]="ACTIVE";self.assertFalse(S.is_valid(data))
if __name__=="__main__":unittest.main()
