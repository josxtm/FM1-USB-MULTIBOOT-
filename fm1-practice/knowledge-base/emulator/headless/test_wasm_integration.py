"""Opt-in executable acceptance using exact, separately acquired DJ001 assets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
import unittest

from lab_contract import PROFILES, example, plan
from lab_dispatch import dispatch
from lab_wasm import kit_entry, read_local

PROFILES_WASM = ('workbench-v14','sloop-wasm','felucca-wasm','pocket-v15')
LCD, PCM = 'lcd.rgb565.native', 'audio.tap.f32le'


def event(ms, kind, **values):
    return dict(at_ms=ms, type=kind, **values)


def scenario(profile, events=(), duration=3300):
    req=example(profile)
    if profile not in PROFILES_WASM:
        raise ValueError('not a WASM acceptance profile')
    return dict(req,duration_ms=duration,capabilities=list(PROFILES[profile]['capabilities']),events=list(events))


def need(condition, message):
    if not condition:
        raise RuntimeError(message)


def acceptance(paths, root):
    root.mkdir(mode=0o700,parents=True,exist_ok=False)
    kit, fw = paths['kit'], paths['v15']
    def run(profile, tag, events=(), duration=3300):
        d=root/(profile+'-'+tag)
        pocket=profile=='pocket-v15'
        res=dispatch(scenario(profile,events,duration),d,paths[profile],fw if pocket else None,
                     kit=None if pocket else kit,trusted_lab=True)
        need(res['status']=='CAPTURE_VERIFIED',(profile,tag,res.get('reason'),res.get('error_hint')))
        need(res['capabilities']['boot.observed']['status']=='OBSERVED','boot not observed')
        need(res['capabilities']['flash.roundtrip']['status']=='RESTORE_VERIFIED','flash not restored')
        need(res['capabilities'][LCD]['nonuniform'] and res['capabilities'][LCD]['artifact']['bytes']==115200, 'LCD')
        need(not (d/'inputs').exists(),'temporary inputs were retained')
        return res
    def caps(res,k):return res['capabilities'][k]
    def artifact(res,k):return caps(res,k)['artifact']['sha256']
    button=[event(2350,'button',index=2,down=True),event(2440,'button',index=2,down=False)]
    enc=[*button,event(2500,'encoder',index=0,delta=1)]
    note=[event(2350,'note_on',channel=1,note=60,velocity=100)]
    off=[*note,event(2700,'note_off',channel=1,note=60,velocity=0)]
    keys=[event(2350,'key',index=7,down=True),event(2630,'key',index=7,down=False)]
    save=[event(2100,'button',index=8,down=True),event(2160,'button',index=8,down=False),
          event(2310,'button',index=9,down=True),event(2370,'button',index=9,down=False),
          event(2550,'button',index=9,down=True),event(2630,'button',index=9,down=False)]
    sloop_save=[event(950,'button',index=9,down=True),event(1070,'button',index=9,down=False),
                event(1700,'button',index=9,down=True),event(1820,'button',index=9,down=False)]
    felucca_save=[event(950,'button',index=9,down=True),event(1070,'button',index=9,down=False),
                  event(1350,'encoder',index=5,delta=1),
                  event(1650,'button',index=1,down=True),event(1770,'button',index=1,down=False),
                  event(2200,'button',index=1,down=True),event(2320,'button',index=1,down=False)]
    def test(profile):
        idle=run(profile,'idle')
        # Four workers of the same backend are launched as a wave. Only the driven
        # run receives input. Also compares peer hashes to a separately run baseline.
        with ThreadPoolExecutor(max_workers=4) as ex:
            futures=[ex.submit(run,profile,'peer-'+str(i),off if i==2 else ()) for i in range(4)]
            wave=[f.result() for f in futures]
        siblings=[x for i,x in enumerate(wave) if i!=2]; played=wave[2]
        for x in siblings:
            need(all(artifact(x,k)==artifact(idle,k) for k in (LCD,PCM)),(profile,'peer contamination'))
            need(caps(x,'flash.roundtrip')['after_sha256']==caps(idle,'flash.roundtrip')['after_sha256'], (profile,'flash cross-contamination'))
        need(caps(played,PCM)['peak']>caps(idle,PCM)['peak'],(profile,'MIDI did not raise PCM peak'))
        need(caps(played,'midi.virtual.input')['status']=='DISPATCHED',(profile,'MIDI receipt absent'))
        held=run(profile,'held',note)
        need(artifact(played,PCM)!=artifact(held,PCM),(profile,'no Note Off effect'))
        panel=run(profile,'button',button);wheel=run(profile,'encoder',enc);key=run(profile,'key',keys)
        need(caps(key,PCM)['peak']>caps(idle,PCM)['peak'],(profile,'panel key did not raise PCM peak'))
        for x in (panel,wheel,key):
            need(caps(x,'panel.input')['status']=='DISPATCHED',(profile,'panel receipt absent'))
        button_effect=artifact(panel,LCD)!=artifact(idle,LCD)
        enc_effect=artifact(wheel,LCD)!=artifact(panel,LCD)
        need(button_effect and enc_effect,(profile,'panel effects not observed'))
        group={'workbench-v14':(save,3300),'sloop-wasm':(sloop_save,4400),'felucca-wasm':(felucca_save,4200)}
        if profile in group:
            sequence, length=group[profile]
            saved=run(profile,'save',sequence,length)
            need(caps(saved,'flash.roundtrip')['after_sha256'] != caps(idle,'flash.roundtrip')['after_sha256'],
                 (profile,'save did not differ from idle flash'))
        else:
            saved=idle
        need(caps(saved,'flash.roundtrip')['changed'], (profile,'no changed flash'))
        return {'mode': played['mode'],'request_sha256':played['request_sha256'],
                'virtual_ms':played['virtual_ms'],'lcd_bytes':caps(played,LCD)['artifact']['bytes'],
                'pcm_frames':caps(played,PCM)['frames'],'idle_peak':caps(idle,PCM)['peak'],
                'midi_peak':caps(played,PCM)['peak'],'note_off_differs_from_held':True,'key_peak':caps(key,PCM)['peak'],
                'button_lcd_effect':button_effect,'encoder_lcd_effect':enc_effect,
                'flash_bytes':caps(saved,'flash.roundtrip')['bytes'],'flash_changed':caps(saved,'flash.roundtrip')['changed'],
                'flash_restore':'byte-identical','flash_unchanged_peers':3,'four_process_wave':True,
                'lcd_sha256':artifact(played,LCD),'pcm_sha256':artifact(played,PCM),
                'midi_max_dispatch_delay_ms':max(e['applied_ms']-e['requested_ms'] for e in caps(played,'midi.virtual.input')['events'])}
    result={name:test(name) for name in PROFILES_WASM}
    (root/'acceptance.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


class WasmContract(unittest.TestCase):
    def test_modes_and_input_schema(self):
        for profile in PROFILES_WASM:
            data=scenario(profile,[event(300,'button',index=13,down=True),event(501,'key',index=26,down=False),event(540,'encoder',index=6,delta=-3)])
            self.assertEqual(plan(data)['request']['events'],data['events'])
            with self.assertRaises(ValueError):
                plan(dict(data,mode='FULL_SYSTEM_WASM' if data['mode']=='HOST_WASM' else 'HOST_WASM'))
        with self.assertRaises(ValueError):
            plan(dict(example('native-felucca-184'),events=[event(300,'button',index=13,down=True)]))

    def test_virtual_input_bounds_and_nonphysical(self):
        for e in (event(400,'button',index=14,down=True),event(400,'key',index=0,down=1),
                  event(400,'encoder',index=1,delta=0),event(400,'encoder',index=1,delta=33),
                  event(400,'sysex',msg=[])):
            with self.assertRaises(ValueError):plan(scenario('workbench-v14',[e]))
        for cap in ('usb.audio.in.s16le','usb.sysex.read','usb.midi.bidirectional','bluetooth','wifi'):
            with self.assertRaises(ValueError):plan(dict(scenario('pocket-v15'),capabilities=[cap]))

    def test_exact_kit_and_regular_input_required(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            p=base/'same-size.zip'; p.write_bytes(b'\0'*20146)
            with self.assertRaisesRegex(ValueError,'digest'):
                kit_entry(p)
            link=base/'link';link.symlink_to(p)
            with self.assertRaises(OSError):
                read_local(link,20146)
            with self.assertRaises(ValueError):
                read_local(base,20146)

    def test_absence_consent_hash_and_mode_guards(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'not-created'
            p=Path(d)/'unapproved.wasm';p.write_bytes(b'wrong')
            kit=Path(d)/'unapproved.zip';kit.write_bytes(b'tampered')
            self.assertEqual(dispatch(scenario('sloop-wasm'),root,p,kit=kit)['status'],'NOT_EXECUTED')
            self.assertEqual(dispatch(scenario('sloop-wasm'),root,p,p,kit=kit,trusted_lab=True)['status'],'NOT_EXECUTED')
            self.assertEqual(dispatch(scenario('pocket-v15'),root,p,kit=kit,trusted_lab=True)['status'],'NOT_EXECUTED')
            self.assertFalse(root.exists())
            r=dispatch(scenario('sloop-wasm'),root,p,kit=kit,trusted_lab=True)
            self.assertEqual(r.get('error_hint'),'input digest mismatch')
            self.assertFalse((root/'artifacts').exists())


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,required=True)
    for n in ('kit','v15',*PROFILES_WASM):
        cli.add_argument('--'+n,type=Path,required=True)
    args=vars(cli.parse_args())
    out=args.pop('root')
    print(json.dumps(acceptance({k.replace('_','-'):v for k,v in args.items()},out),indent=2))
