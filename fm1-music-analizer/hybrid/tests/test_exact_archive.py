"""Full synthetic WAV/ZIP regression; no model weights or inference needed."""
import csv
import io
import json
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

from evaluate_neon import CSV_COLUMNS
from export_candidates import export
from hybrid import Event
from midi_export import export_midi
from pipeline import check_wav, digest, filter_audio_support


ENGINES = {
    'basic-pitch': ('basic-pitch-python', 'basic-pitch', '2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec'),
    'dettato': ('dettato', 'dettato-pipeline', '0aaffa4a736ec77bd4085903f7fa08aad3db5b5109b84266623bcee888fd9e52'),
}


def make_archive(root, family, end='20.0', bad_csv=False):
    wav = root/'source.wav'
    with wave.open(str(wav),'wb') as w:
        w.setparams((1,2,44100,0,'NONE','not compressed'))
        w.writeframes(b'\0\0'*882000)
    metadata = check_wav(wav)
    engine, model_id, model_hash = ENGINES[family]
    options = dict(model_family=family, model_id=model_id, model_revision=model_hash)
    event = Event(60,19.9,20.0,engine,**options)
    invalid = Event(62,19.9,20.25,engine,**options)
    accepted, quarantine = filter_audio_support([event,invalid],metadata['frames'],metadata['sample_rate'])
    assert len(accepted)==len(quarantine)==1
    rows = [e.export() for e in accepted]
    events = json.dumps(rows,allow_nan=False)
    assert events.count('"end": 20.0')==1
    events = events.replace('"end": 20.0','"end": '+end,1)
    csvbuf = io.StringIO(newline='')
    writer = csv.DictWriter(csvbuf,fieldnames=CSV_COLUMNS,extrasaction='ignore')
    writer.writeheader();writer.writerows(rows)
    midi, provenance = export_midi(accepted,20.0)
    report = {'engine':family,'model_sha256':model_hash,'wav_sha256':digest(wav),'wav':metadata,
              'audio_support_gate':'RAW-END-OUTSIDE-AUDIO-72/v1','events':len(rows),
              'rejected_temporal_events':len(quarantine),
              'midi_exported':sum(r['midi_status']=='exported' for r in provenance),
              'midi_abstained':sum(r['midi_status']=='abstained' for r in provenance)}
    archive = root/'source.zip'
    with zipfile.ZipFile(archive,'w') as z:
        z.writestr('events.json',events)
        z.writestr('events.csv','bad header\n' if bad_csv else csvbuf.getvalue())
        z.writestr('events.mid',midi)
        for name,value in [('report.json',report),('rejected-events.json',quarantine),
                           ('midi-provenance.json',provenance),('consensus.json',{})]:
            z.writestr(name,json.dumps(value,allow_nan=False))
    return wav,archive


class ExactArchiveTests(unittest.TestCase):
    def test_fin_both_engines_and_quarantine(self):
        for family in ENGINES:
            for end in ('19.999999999999999999','20.0','20.000000000000000001'):
                with self.subTest(family=family,end=end), tempfile.TemporaryDirectory() as d:
                    root=Path(d);wav,archive=make_archive(root,family,end)
                    before=(digest(wav),digest(archive))
                    stock=root/'stock.json';exact=root/'exact.json'
                    export(wav,archive,stock)
                    self.assertEqual(json.loads(stock.read_bytes())['candidates'][0]['end'],20.0)
                    if end=='20.000000000000000001':
                        with self.assertRaisesRegex(ValueError,'INTERVAL'):
                            export(wav,archive,exact,exact_time=True)
                        self.assertFalse(exact.exists())
                    else:
                        export(wav,archive,exact,exact_time=True)
                        expected=stock.read_bytes().replace(b'"end": 20.0,',('"end": '+end+',').encode(),1)
                        self.assertEqual(exact.read_bytes(),expected)
                        self.assertTrue(json.loads(exact.read_bytes())['candidates'][1]['quarantine'])
                    self.assertEqual((digest(wav),digest(archive)),before)
                    self.assertFalse(list(root.glob('.fm1-candidates-*')))

    def test_legacy_csv_validation_not_bypassed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);wav,archive=make_archive(root,'basic-pitch',bad_csv=True)
            with self.assertRaisesRegex(ValueError,'CSV schema mismatch'):
                export(wav,archive,root/'out.json',exact_time=True)
            self.assertFalse((root/'out.json').exists())
