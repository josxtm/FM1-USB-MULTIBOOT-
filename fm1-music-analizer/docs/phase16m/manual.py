"""Representación privada. No crea ficheros de dispositivo ni transmite comandos."""
from collections import Counter
import json
from pathlib import Path
import sys

from expand import signatures

def grid(seal, bar0, length):
    n=16*length
    b=seal['bars']
    if length not in (1,2,4) or bar0<0 or bar0+2*length>len(b):
        raise ValueError('Longitud o par no válido')
    if any(i in seal['bad_bars'] for i in range(bar0,bar0+2*length)):
        raise ValueError('Par ambiguo, no transferir')
    a=signatures(b,length,bar0)
    if a!=signatures(b,length,bar0+length) or sum(a.values())<2:
        raise ValueError('No es una repetición exacta de las emisiones')
    # La coincidencia con referencia es externa; no se declara a partir del sello.
    fs=seal['sample_rate']
    bpm=seal['clock']['bpm']
    slots=[{'step_one_based':j+1,'notes':[]} for j in range(n)]
    for j in range(length):
        for slot,p,idx,on in b[bar0+j]:
            step=16*j+slot
            nominal=(16*bar0+step)*60/bpm/4
            slots[step]['notes'].append({'pitch_midi':p,'estimated_attack_sample':round(on*fs),
                 'emission_index_in_valid_input':idx,'grid_minus_estimated_attack_ms':round(1000*(nominal-on),6),
                 'source':None,'command_start':None,'command_end':None,'duration':None,'velocity':None,'preset':None})
    return {'contract':'FM1-PRACTICE-TRANSFER/0','state':'DIAGNOSTIC_MANUAL_ONLY','tempo_bpm':bpm,
            'steps':slots,'meter_hypothesis':[4,4],'sequence_origin_sample':0,'subdivision':'1/16',
            'wave_sha256':seal['target_wave_sha256'],'emissions_sha256':seal['target_emissions_sha256'],
            'clock_wave_sha256':seal['clock_wave_sha256'],'clock_emissions_sha256':seal['clock_emissions_sha256'],
            'sample_rate':fs,'bar_indices_one_based':[bar0+1,bar0+length+1],
            'max_notes_per_step':max(len(s['notes']) for s in slots),'confidence':None,'selection':'BLOCKED_FOR_SELECTION'}

if __name__=='__main__':
    source,start,length=sys.argv[1:]
    print(json.dumps(grid(json.loads(Path(source).read_bytes()),int(start),int(length)),indent=2,sort_keys=True,allow_nan=False))
