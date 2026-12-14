"""Synthetic defensive verifier tests; real receipts are checked by wasm_verify_matrix.py."""
import copy
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from lab_contract import KIT_SHA256, example, plan
from lab_wasm_verify import MAX_JSON, PCM, sha, verify_wasm_receipt


class VerifyWasmTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)/'run'
        self.out=self.root/'artifacts'
        self.out.mkdir(parents=True)
        self.receipt=self.root/'receipt.json'
        self.req=dict(example('workbench-v14'),duration_ms=100,
                      capabilities=['lcd.rgb565.native',PCM,'boot.observed','flash.roundtrip','panel.input','midi.virtual.input'],
                      events=[dict(type='button',index=2,down=True,at_ms=10),
                              dict(type='note_on',channel=1,note=60,velocity=90,at_ms=20)])
        self.m=self.fixture(self.req)
        self.write()

    def cap(self,key):
        return self.m['capabilities'][key]

    def fixture(self, r):
        def art(name,data):
            (self.out/name).write_bytes(data)
            return {'path':'artifacts/'+name,'bytes':len(data),'sha256':sha(data)}
        host=r['mode']=='HOST_WASM'
        frames=4480 if host else 4473  # Pocket allows a final partial PCM quantum.
        lcd={'status':'CAPTURE_VERIFIED','width':240,'height':240,'format':'RGB565LE','nonuniform':True,'revision':8,
             'artifact':art('lcd.rgb565le',b'\x11\x92\x00\x00' + b'\x00'*115196)}
        p=plan(r)
        a={'lcd.rgb565.native':lcd,'lcd.frame':copy.deepcopy(lcd),PCM:{'status':'CAPTURE_VERIFIED','rate_hz':44100,'channels':2,
             'frames':frames,'peak':0.5,'tap':'digital render, not USB or analog output',
             'artifact':art('tap.stereo.f32le',struct.pack('<ff',0.0,-0.5)*frames)},
           'boot.observed':{'status':'OBSERVED','frames':frames,'lcd_revision':8},
           'flash.roundtrip':{'status':'RESTORE_VERIFIED','bytes':536576 if host else 1048576,
                              'before_sha256':'0'*64,'after_sha256':'1'*64,'changed':True,
                              'before_revision':1,'after_revision':2,
                              'limitation':'fresh instance restores exact bytes; no claim of semantic project compatibility'}}
        for cap,line,route in (
          ('panel.input',dict(index=0,type='button',requested_ms=10,applied_ms=11,has_following_quantum=True),'virtual panel'),
          ('midi.virtual.input',dict(index=1,type='note_on',requested_ms=20,applied_ms=21,has_following_quantum=True),
           'Workbench APP/HAL MIDI' if host else 'virtual DIN UART')):
            a[cap]=dict(status='DISPATCHED',events=[line],route=route,limitation='dispatch is not a response oracle')
        m={k:p[k] for k in ('schema','profile','mode','request_sha256')}
        m.update({k:r[k] for k in ('engine_sha256','subject_sha256')})
        m.update(status='CAPTURE_VERIFIED',isolation='NOT_CERTIFIED',
                 limitation='Digital capture only; no physical or cross-tenant claim',
                 virtual_ms=frames*1000/44100 if host else 101,memory_bytes=4194304,
                 capabilities={k:a[k] for k in r['capabilities']},
                 timing='44.1 kHz render clock / 128-frame quantum' if host else
                 'Pocket emulator clock / render quantum; UART queues bytes at nominal serial rate')
        if host:m['kit_sha256']=KIT_SHA256
        return m

    def write(self):
        self.receipt.write_text(json.dumps(self.m))

    def reject(self, error='.', *, pinned=None):
        with self.assertRaisesRegex((ValueError,OSError),error):
            verify_wasm_receipt(self.root,self.req,expected_receipt_sha256=pinned)

    def test_valid_readonly_pinned_and_unanchored(self):
        before={p.name:(p.stat().st_mtime_ns,p.read_bytes()) for p in (self.receipt,*self.out.iterdir())}
        with patch('subprocess.Popen',side_effect=AssertionError('unexpected process launch')):
            verified=verify_wasm_receipt(self.root,self.req,expected_receipt_sha256=sha(self.receipt.read_bytes()))
        self.assertEqual(verified['status'],'RECEIPT_VERIFIED')
        self.assertEqual(verified['provenance'],'PIN_MATCHED_NOT_SIGNED')
        self.assertEqual(verified['artifact_count'],2)
        self.assertEqual(verified['recorded_only']['flash.roundtrip'],'RECORDED_ONLY_NO_SNAPSHOT')
        self.assertEqual(verify_wasm_receipt(self.root,self.req)['provenance'],'UNANCHORED_LOCAL_INTEGRITY')
        self.assertEqual(before,{p.name:(p.stat().st_mtime_ns,p.read_bytes()) for p in (self.receipt,*self.out.iterdir())})

    def test_pocket_partial_quantum_and_lcd_alias(self):
        pocket=example('pocket-v15')
        self.req=dict(pocket,duration_ms=100,capabilities=[*self.req['capabilities'],'lcd.frame'],events=self.req['events'])
        self.m=self.fixture(self.req)
        self.write()
        r=verify_wasm_receipt(self.root,self.req)
        self.assertEqual(r['mode'],'FULL_SYSTEM_WASM')
        self.assertEqual(r['artifact_count'],2)
        self.assertEqual(r['artifacts'][PCM]['frames'],4473)
        self.cap('lcd.frame')['revision']+=1
        self.write()
        self.reject('aliases')

    def test_request_or_engine_identity(self):
        old=copy.deepcopy(self.m)
        for k,bad in [('request_sha256','c'*64),('kit_sha256','d'*64),('engine_sha256','a'*64),
                      ('subject_sha256','b'*64),('profile','sloop-wasm'),('mode','FULL_SYSTEM_WASM')]:
            with self.subTest(field=k):
                self.m=dict(old,**{k:bad})
                self.write()
                self.reject('identity')
        self.m=old
        self.write()
        self.req['events'][0]['at_ms']=9
        self.reject('request identity')

    def test_anchor_rejects_rewritten_receipt(self):
        pin=sha(self.receipt.read_bytes())
        self.receipt.write_text(self.receipt.read_text()+'\n')
        self.reject('pin mismatch',pinned=pin)
        self.reject('invalid expected receipt pin',pinned='wrong')

    def test_anchor_distinguishes_self_consistent_rewrite(self):
        pin=sha(self.receipt.read_bytes())
        path=self.out/'tap.stereo.f32le'
        data=struct.pack('<ff',0.25,-0.5)*self.cap(PCM)['frames']
        path.write_bytes(data)
        self.cap(PCM)['artifact']['sha256']=sha(data)
        self.write()
        self.assertEqual(verify_wasm_receipt(self.root,self.req)['provenance'],'UNANCHORED_LOCAL_INTEGRITY')
        self.reject('pin mismatch',pinned=pin)

    def test_changed_artifact_digest(self):
        path=self.out/'lcd.rgb565le'
        data=path.read_bytes()
        path.write_bytes(b'\x99'+data[1:])
        self.reject('hash mismatch')

    def test_pcm_nan_with_updated_hash_rejected(self):
        path=self.out/'tap.stereo.f32le'
        data=struct.pack('<f',float('nan'))+path.read_bytes()[4:]
        path.write_bytes(data)
        self.cap(PCM)['artifact']['sha256']=sha(data)
        self.write()
        self.reject('nonfinite sample')

    def test_wrong_pcm_peak_and_label(self):
        self.cap(PCM)['peak']=0.4
        self.write()
        self.reject('peak mismatch')
        self.cap(PCM)['tap']='USB Audio'
        self.write()
        self.reject('digital tap')

    def test_artifact_file_and_receipt_quota(self):
        a=self.cap(PCM)['artifact']
        a['bytes']=4*1024*1024
        self.write()
        self.reject('artifact quota')
        self.receipt.write_bytes(b' '* (MAX_JSON+1))
        self.reject('size quota')

    def test_wrong_lcd_and_boot(self):
        self.cap('lcd.rgb565.native')['nonuniform']=False
        self.write()
        self.reject('uniformity')
        self.cap('lcd.rgb565.native')['nonuniform']=True
        self.cap('boot.observed')['frames']+=128
        self.write()
        self.reject('boot frames')

    def test_wrong_event_receipt_and_physical_route(self):
        self.cap('midi.virtual.input')['events'][0]['applied_ms']=1
        self.write()
        self.reject('event timing')
        self.cap('midi.virtual.input')['events'][0]['applied_ms']=21
        self.cap('midi.virtual.input')['route']='USB'
        self.write()
        self.reject('status, mode or route')

    def test_wrong_flash_change_and_isolation(self):
        self.cap('flash.roundtrip')['changed']=False
        self.write()
        self.reject('flash summary')
        self.m['isolation']='MULTIUSER_CERTIFIED'
        self.write()
        self.reject('eligible digital capture')

    def test_external_path_symlink_unexpected_files_and_fifo(self):
        p=self.out/'lcd.rgb565le'
        self.cap('lcd.rgb565.native')['artifact']['path']='artifacts/../elsewhere'
        self.write()
        self.reject('artifact path')
        self.cap('lcd.rgb565.native')['artifact']['path']='artifacts/lcd.rgb565le'
        self.write()
        peer=self.root.parent/'peer'
        peer.write_bytes(p.read_bytes())
        p.unlink()
        p.symlink_to(peer)
        self.reject()
        p.unlink()
        os.mkfifo(p)
        self.reject('file type')
        p.unlink()
        p.write_bytes(peer.read_bytes())
        (self.out/'extra.txt').write_text('unexpected')
        self.reject('unexpected artifact')

    def test_duplicate_keys_and_invalid_state(self):
        self.receipt.write_text('{"status":"CAPTURE_VERIFIED","status":"ERROR"}')
        self.reject('duplicate JSON key')
        self.m['status']='ERROR'
        self.write()
        self.reject('eligible digital capture')

    def test_huge_integer_and_nonfinite_json(self):
        self.m['virtual_ms']=10**309
        self.write()
        self.reject('runtime quota')
        self.m['virtual_ms']=float('nan')
        self.write()
        self.reject('nonfinite JSON')


if __name__ == '__main__':
    unittest.main()
