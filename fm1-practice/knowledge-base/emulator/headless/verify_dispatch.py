"""Reproduce the five native profiles and EMU-CJ-002 controls in fresh directories."""
import argparse
import json
from pathlib import Path

from lab_contract import (DUPLEX, FELUCCA, MIDI, NATIVE, PANEL, PCM24, PROFILES,
                          S16, S24, TETHER, V15, example, full_example)
from lab_dispatch import OK, digest, dispatch, verify_receipt
from verify_pcm24 import assess_signal

BASELINES = {
    'official16': 'db4abb81b2129ffef36b0391e3aa0a48132d3f411d25d1ccfd9b181db3eafa8d',
    'candidate24': 'cd33b4ff4e585a172bd74d4793e24fcd22423a200d64c6b23cc7f44e8f073627',
    'quiet24': 'fe571523f2e013ed3e49d56c4d16b03fd586e89acfe6391fc87ebe672cd86482',
}


def scenarios():
    notes = [dict(at_ms=t, type=kind, channel=1, note=60, velocity=v, **extra)
             for t, kind, v, extra in [(1000, 'note_on', 100, {}), (1600, 'note_off', 0, {}),
                                      (2000, 'note_on', 100, {'transport': 'usb'}),
                                      (2400, 'note_off', 0, {'transport': 'usb'})]]
    for label, name, cap in [('official16', 'native-felucca-184', S16),
                             ('candidate16', 'native-pcm24-felucca-184', S16),
                             ('candidate24', 'native-pcm24-v15', S24)]:
        yield label, dict(example(name), capabilities=[cap, MIDI], events=notes)
    yield 'quiet24', example('native-pcm24-v15')
    # Tether hosts the page's screen after HELLO. Test local LCD in standalone mode.
    for label, caps in [('tether-standalone', ['lcd.ppm', S16, PANEL]),
                        ('tether-standalone-no-panel', ['lcd.ppm', S16])]:
        yield label, dict(example('native-tether-12'), capabilities=caps)
    for name, profile in PROFILES.items():
        if profile['mode'] != 'FULL_SYSTEM':
            continue
        caps = profile['capabilities']
        yield name, full_example(name)
        if profile['engine_sha256'] == NATIVE:
            baseline = [c for c in caps if c not in (PANEL, DUPLEX)]
            yield name + '-no-panel', dict(example(name), capabilities=baseline, events=notes[2:])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(root):
    receipts, hashes = {}, {}
    for label, request in scenarios():
        receipts[label] = verify_receipt(root/label, request)
        hashes[label] = digest(root/label/'receipt.json')

    def raw(label, path='trace/usb.pcm'):
        return (root/label/'run'/path).read_bytes()

    for label, expected in BASELINES.items():
        cap = S16 if label == 'official16' else S24
        require(receipts[label]['capabilities'][cap]['artifact']['sha256'] == expected, label)
    for a, b in [('official16', 'candidate16'), ('native-felucca-184', 'native-pcm24-felucca-184')]:
        require(raw(a, 'usb.raw') == raw(b, 'usb.raw') == raw(b), 'PCM16 parity')
    for suffix in ('v15', 'felucca-184'):
        for path in (['work/lcd.ppm', 'frames/audio.raw'] if suffix == 'v15' else ['work/lcd.ppm']):
            require(raw('native-'+suffix, path) == raw('native-pcm24-'+suffix, path), path)
    changed = {}
    for name in ('native-v15', 'native-felucca-184', 'tether-standalone'):
        changed[name] = raw(name, 'work/lcd.ppm') != raw(name+'-no-panel', 'work/lcd.ppm')
        require(changed[name], 'no LCD response: '+name)
    linked_changed = raw('native-tether-12', 'work/lcd.ppm') != raw('native-tether-12-no-panel', 'work/lcd.ppm')
    signal = assess_signal(receipts['candidate24']['capabilities'][S24], raw('candidate24'),
                           receipts['quiet24']['capabilities'][S24], raw('quiet24'))
    return dict(status='PASS', tether_linked_lcd_changed=linked_changed, receipt_sha256=hashes, lcd_changed=changed, pcm16_parity=True,
                reference_hashes=BASELINES, v15_signal=signal)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    for key in ('official', 'candidate', 'felucca', 'v15', 'tether'):
        parser.add_argument('--'+key, type=Path)
    parser.add_argument('--trusted-lab', action='store_true')
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    root = args.root
    if not args.verify_only:
        inputs = {NATIVE: args.official, PCM24: args.candidate, V15: args.v15,
                  TETHER: args.tether, FELUCCA: args.felucca}
        if not args.trusted_lab or not all(inputs.values()):
            parser.error('trusted lab and all five inputs required')
        require(all(digest(path) == sha for sha, path in inputs.items()), 'wrong input')
        root.mkdir(mode=0o700, parents=True, exist_ok=False)
        for label, request in scenarios():
            result = dispatch(request, root/label, inputs[request['engine_sha256']],
                              inputs[request['subject_sha256']], trusted_lab=True)
            print(label, result['status'], flush=True)
            require(result['status'] == OK, label)
        require(all(digest(path) == sha for sha, path in inputs.items()), 'input changed')
    report = verify(root)
    if args.verify_only:
        require(json.loads((root/'report.json').read_text()) == report, 'report mismatch')
    else:
        (root/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
