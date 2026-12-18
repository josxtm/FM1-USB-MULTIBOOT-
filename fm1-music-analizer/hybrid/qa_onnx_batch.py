import json,hashlib,importlib.metadata,argparse
from pathlib import Path
import numpy as np,onnxruntime as ort
from basic_pitch import note_creation
parser=argparse.ArgumentParser(description='Diagnostic zero windows; no model selection or musical correction')
parser.add_argument('model');parser.add_argument('--model-sha',required=True);parser.add_argument('--arrays-dir',required=True)
args=parser.parse_args();path=args.model
if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=args.model_sha:raise ValueError('model SHA mismatch')
output=Path(args.arrays_dir);output.mkdir(exist_ok=False)
options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
sess=ort.InferenceSession(path,sess_options=options,providers=['CPUExecutionProvider']);baseline=None;rows=[]
for n in (1,2,3):
 x=np.zeros((n,43844,1),dtype=np.float32)
 contour,note,onset=sess.run(['StatefulPartitionedCall:0','StatefulPartitionedCall:1','StatefulPartitionedCall:2'],{'serving_default_input_2:0':x})
 for name,array in (('contour',contour),('note',note),('onset',onset)):
  np.save(output/f'batch{n}-{name}.npy',array,allow_pickle=False)
 first={'contour':contour[0,15:100,:].copy(),'note':note[0,15:100,:].copy(),'onset':onset[0,15:100,:].copy()}
 if baseline is None:baseline={k:v.copy() for k,v in first.items()}
 with np.errstate(divide='ignore',invalid='ignore'):
  inferred=note_creation.get_infered_onsets(first['onset'],first['note'])
  _,events=note_creation.model_output_to_notes(first,onset_thresh=.5,frame_thresh=.3,min_note_len=11,min_freq=None,max_freq=None,multiple_pitch_bends=False,melodia_trick=True,midi_tempo=120)
 rows.append({'batch':n,'input_shape':list(x.shape),'input_sha256':hashlib.sha256(x.tobytes()).hexdigest(),'first_window':{k:{'sha256':hashlib.sha256(v.tobytes()).hexdigest(),'nonfinite':int((~np.isfinite(v)).sum()),'max_abs_difference_from_batch_1':float(np.max(np.abs(v-baseline[k])))} for k,v in first.items()},'inferred_nonfinite':int((~np.isfinite(inferred)).sum()),'inferred_sha256':hashlib.sha256(inferred.tobytes()).hexdigest(),'events':len(events)})
print(json.dumps({'ort':ort.__version__,'numpy':np.__version__,'basic_pitch':importlib.metadata.version('basic-pitch'),'provider':sess.get_providers(),'intra':2,'inter':1,'model_sha256':hashlib.sha256(open(path,'rb').read()).hexdigest(),'rows':rows},indent=2,allow_nan=False))
