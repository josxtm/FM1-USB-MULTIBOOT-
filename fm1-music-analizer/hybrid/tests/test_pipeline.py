import sys, tempfile, unittest, wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pipeline import check_wav, digest

class PipelineInputTests(unittest.TestCase):
    def test_float_wav_preserves_samples_and_physical_duration(self):
        import numpy as np, soundfile as sf
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'float.wav';a=np.zeros((149754,2),dtype=np.float32);a[1]=[1.2,-1.1]
            sf.write(str(p),a,44100,format='WAV',subtype='FLOAT')
            before=digest(p);info=check_wav(p)
            self.assertEqual(info,{'channels':2,'sample_rate':44100,'frames':149754})
            self.assertEqual(digest(p),before);np.testing.assert_array_equal(sf.read(str(p),dtype='float32')[0],a)
            p.write_bytes(p.read_bytes()[:-10])
            with self.assertRaises(ValueError):check_wav(p)
            a[1,0]=np.nan;sf.write(str(p),a,44100,format='WAV',subtype='FLOAT')
            with self.assertRaises(ValueError):check_wav(p)
    def test_valid_and_invalid_wav(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'audio.wav'
            with wave.open(str(p),'wb') as w:
                w.setparams((1,2,22050,100,'NONE','not compressed')); w.writeframes(bytes(200))
            self.assertEqual(check_wav(p)['frames'],100)
            self.assertEqual(len(digest(p)),64)
            p.write_bytes(b'not a wave')
            with self.assertRaises((wave.Error,EOFError,ValueError)): check_wav(p)
    def test_truncated_wav(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'audio.wav'
            with wave.open(str(p),'wb') as w:
                w.setparams((1,2,22050,100,'NONE','not compressed')); w.writeframes(bytes(200))
            p.write_bytes(p.read_bytes()[:-10])
            with self.assertRaises(ValueError): check_wav(p)

class CombineTests(unittest.TestCase):
    def test_guarded_archive_retains_baseline_provenance(self):
        import json,zipfile
        from combine import combine
        with tempfile.TemporaryDirectory() as d:
            a,b,out=(Path(d)/x for x in ('a.zip','b.zip','out.zip'))
            for path,engine in ((a,'a'),(b,'b')):
                with zipfile.ZipFile(path,'w') as z:
                    z.writestr('report.json',json.dumps({'wav_sha256':'same','engine':engine,'model_sha256':'model','rejected_temporal_events':0,'audio_support_gate':'RAW-END-OUTSIDE-AUDIO-72/v1'}))
                    for n in ('events.json','events.csv','events.mid','rejected-events.json'):z.writestr(n,'[]')
            combine(a,b,out)
            with zipfile.ZipFile(out) as z:
                report=json.loads(z.read('report.json'));self.assertEqual(report['engine'],'hybrid-reference-preserved');self.assertEqual(report['audio_support_gate'],'RAW-END-OUTSIDE-AUDIO-72/v1')
    def test_refuses_legacy_archives_without_audio_support_gate(self):
        import json, zipfile
        from combine import combine
        with tempfile.TemporaryDirectory() as d:
            a,b,out=(Path(d)/x for x in ('a.zip','b.zip','out.zip'))
            for path,engine in ((a,'a'),(b,'b')):
                with zipfile.ZipFile(path,'w') as z:
                    z.writestr('report.json',json.dumps({'wav_sha256':'same','engine':engine}))
                    for n in ('events.json','events.csv','events.mid','rejected-events.json'):z.writestr(n,'[]')
            with self.assertRaisesRegex(ValueError,'audio-support gate'):combine(a,b,out)
            self.assertFalse(out.exists())
    def test_refuses_different_inputs_and_existing_output(self):
        import json, zipfile
        from combine import combine
        with tempfile.TemporaryDirectory() as d:
            a,b,out=(Path(d)/x for x in ('a.zip','b.zip','out.zip'))
            for path,sha,engine in [(a,'one','a'),(b,'two','b')]:
                with zipfile.ZipFile(path,'w') as z:
                    z.writestr('report.json',json.dumps({'wav_sha256':sha,'engine':engine}))
                    for n in ('events.json','events.csv','events.mid','rejected-events.json'): z.writestr(n,'[]')
            with self.assertRaises(ValueError): combine(a,b,out)
            self.assertFalse(out.exists())
            out.write_bytes(b'original')
            with self.assertRaises(FileExistsError): combine(a,b,out)
            self.assertEqual(out.read_bytes(),b'original')
