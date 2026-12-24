import copy
import hashlib
import json
import pathlib
import sys
import unittest
import proposal_validation as v

ROOT = pathlib.Path(__file__).resolve().parent
P = (ROOT / 'profile-proposal.json').read_bytes()
REFERENCE = pathlib.Path(sys.argv.pop(1) if len(sys.argv)>1 and not sys.argv[1].startswith('-') else '../reference/lab_contract.py')
F = v.load_pinned_planner(REFERENCE)


def sample():
    p=F['example']('native-pcm24-felucca-184')
    p.update(profile=v.NAME,engine_sha256=v.expected()['engine_sha256'])
    return p


class R5(unittest.TestCase):
    def test_exact_manifest(self):
        self.assertEqual(v.parse_proposal(P),v.expected())
    def test_shape_lcd_only(self):
        out=v.check_shape(P,sample(),F)
        self.assertEqual(out['status'],'PROPOSAL_SHAPE_VALID_DISABLED')
        self.assertIs(out['execution_allowed'],False)
        self.assertEqual(out['admission'],'NOT_GRANTED')
        self.assertNotIn('request',out)
        self.assertNotIn('adapter',out)
    def test_shape_lcd_panel(self):
        p=sample();p['capabilities']=['lcd.ppm','panel.input']
        self.assertEqual(v.check_shape(P,p,F)['functional_evidence'],'NOT_EXECUTED')
    def test_full_fixture_grammar_only(self):
        p=F['full_example']('native-pcm24-felucca-184');p.update(profile=v.NAME,engine_sha256=v.expected()['engine_sha256'])
        self.assertIs(v.check_shape(P,p,F)['execution_allowed'],False)
    def test_reference_denies_candidate(self):
        with self.assertRaisesRegex(ValueError,'unknown profile'):
            F['plan'](sample())
    def test_existing_registry_and_plans_unchanged(self):
        before=v.canonical(F['PROFILES']); names=tuple(F['PROFILES']); self.assertEqual(len(names),9)
        plans={n:v.canonical(F['plan'](F['example'](n))) for n in names}
        v.check_shape(P,sample(),F)
        self.assertEqual(before,v.canonical(F['PROFILES']))
        self.assertEqual(names,tuple(F['PROFILES']))
        self.assertEqual(plans,{n:v.canonical(F['plan'](F['example'](n))) for n in names})
    def test_no_active_legacy_substitution(self):
        for name in ('native-felucca-184','native-pcm24-felucca-184'):
            p=F['example'](name);p['engine_sha256']=v.expected()['engine_sha256']
            with self.assertRaisesRegex(ValueError,'engine_sha256'):F['plan'](p)
    def test_wrong_profile_never_fallback(self):
        p=F['example']('native-felucca-184')
        with self.assertRaisesRegex(ValueError,'no fallback'):v.check_shape(P,p,F)
    def test_manifest_duplicate(self):
        raw=P.replace(b'"enabled": false',b'"enabled": true, "enabled": false',1)
        with self.assertRaisesRegex(ValueError,'duplicate'):v.parse_proposal(raw)
    def test_manifest_size(self):
        with self.assertRaises(ValueError):v.parse_proposal(b' '*16385)
    def test_manifest_non_json(self):
        with self.assertRaises(ValueError):v.parse_proposal(b'{bad')
    def test_manifest_bool_not_int(self):
        p=v.expected();p['enabled']=0
        with self.assertRaises(ValueError):v.parse_proposal(v.canonical(p))


def altered_manifest(field,value):
    def case(self):
        p=v.expected();p[field]=value
        with self.assertRaises(ValueError):v.parse_proposal(v.canonical(p))
    return case

for name,key,value in [
    ('enable','enabled',True),('execute','execution_allowed',True),('admission','admission','GRANTED'),
    ('state','state','ACTIVE'),('functional','functional_evidence','PASS'),('engine','engine_sha256','0'*64),
    ('subject','subject_sha256','0'*64),('batch','engine_role','fm1-emu-061-r2'),
    ('adapter','adapter_state','INTEGRATED'),('capabilities','capabilities_proposed',['lcd.ppm','usb.audio.in.s24le']),
    ('gates','required_gates',['H04']),('limits','limits_reference','NONE'),('prohibited','prohibited',[]),
    ('source','source',{}),('extra','command','unapproved'),('profile','profile','native-felucca-184')]:
    setattr(R5,'test_manifest_reject_'+name,altered_manifest(key,value))


def altered_request(field,value):
    def case(self):
        p=sample();p[field]=value
        with self.assertRaises(ValueError):v.check_shape(P,p,F)
    return case

for name,key,value in [
    ('wrong_engine','engine_sha256','0'*64),('batch_engine','engine_sha256',v.expected()['batch_identity_not_admitted']['sha256']),
    ('stock_engine','engine_sha256',F['NATIVE']),('wrong_subject','subject_sha256',F['V15']),
    ('wrong_subject_kind','subject_kind','APP_WASM'),('wrong_mode','mode','HOST_WASM'),
    ('too_long','duration_ms',10001),('too_short','duration_ms',99),('bool_duration','duration_ms',True),
    ('extra','command','unapproved'),('capability_s24','capabilities',['usb.audio.in.s24le']),
    ('capability_ota','capabilities',['usb.reactive.ota']),('capability_duplicate','capabilities',['lcd.ppm','lcd.ppm']),
    ('events_over_quota','events',[{}]*65),('raw_event','events',[{'type':'sysex','data':[240,247],'at_ms':100}]),
    ('usb_without_event','capabilities',['usb.midi.host_to_device']),('empty_caps','capabilities',[])]:
    setattr(R5,'test_request_reject_'+name,altered_request(key,value))

if __name__=='__main__':unittest.main(verbosity=2)
