"""One-process, one-mode benchmark for locally supplied WAV and ONNX model."""
import argparse,hashlib,json,resource,time
from activation_inference import transcribe_global

def digest(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav');p.add_argument('--model',required=True);p.add_argument('--sha256',required=True);p.add_argument('--mode',choices=('whole','stream-native'),required=True);a=p.parse_args()
 start=time.perf_counter();cpu=time.process_time(); events,log=transcribe_global(a.wav,a.model,a.sha256,audio_mode=a.mode)
 rows=[(e.pitch,e.onset,e.end,e.raw_score) for e in events]
 print(json.dumps({'wav_sha256':digest(a.wav),'mode':a.mode,'events':len(rows),'event_fields_sha256':hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest(),'elapsed_s':time.perf_counter()-start,'cpu_s':time.process_time()-cpu,'peak_rss_kib_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'temp_activation_bytes':log['activation_frames']*440*4,'details':log},indent=2))
if __name__=='__main__':main()
