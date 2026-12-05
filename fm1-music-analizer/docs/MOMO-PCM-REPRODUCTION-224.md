# MOMO-PCM-REPRODUCTION-224: admisión del banco histórico por PCM

**PASS técnico: 10/10 PCM históricos coinciden desde los recursos oficiales.** Reproducción independiente del [corte 94](MOMO-DOUBLE-BASS-KICK-94.md), no nueva reserva musical ni certificación de un motor. Se repitieron 6 pares de vías en procesos separados y dos directorios HOME limpios. Las seis parejas son idénticas en muestras; el timestamp PEAK de los stems no es un cambio musical.

Se recuperó la receta exacta: **clip en tick 0, desplazamiento de 96 ticks aplicado individualmente a sus notas**. Con clip trasladado al tick 96, la primera reconstrucción produjo 76.800 tramas menos por ventana y los 10 hashes no coincidieron. Esa variante no se admite y no se rellena artificialmente con ceros. El detalle del control negativo y los diez SHA de WAV/PCM está en [evidencia y manifiestos 224](MOMO-PCM-REPRODUCTION-EVIDENCE-224.json), SHA-256 `45cc276a271d38cb8a2e1895fc307cd8a616ebcc4d850b69924eb52bdebaefbe`. Los WAV completos de los dos controles A+K verifican además los hashes históricos del fallo WAV→CSV. No se repitió ese fallo ni se cuentan regresiones nuevas.

## Construcción verificable

- Usar únicamente [LMMS 1.2.2](https://github.com/LMMS/lmms/releases/tag/v1.2.2) Linux x86_64, AppImage SHA-256 `6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76`, revisión `94363be152f526edba4e884264d891f1361cf54b`. El demo [Momo64, esp](https://lmms.io/lsp/index.php?action=show&file=1534) es Artistic 2.0 según el [inventario de demos oficial](https://github.com/LMMS/lmms/blob/94363be152f526edba4e884264d891f1361cf54b/data/projects/demos/LICENSES.TXT). Comprobar el MMPZ y el bombo oficial por SHA; se genera audio localmente, sin redistribuir proyectos, sonidos ni muestras.
- Preparar dos ventanas del arreglo con A/B/K separados, solo una pista audible y master unitario, 138 BPM y pitch maestro cero, sin copiar automatización. Conservar presets, volumen y gates. K resuelve el sample oficial. Renderizar con `QT_QPA_PLATFORM=offscreen SDL_AUDIODRIVER=dummy` y `AppRun render <brazo>.mmp -a -s 44100 -x 1 -o <brazo>-<pasada>.wav`, con un HOME explícito nuevo por pase. El symlink AppRun no se sustituye por su ruta real en la invocación.
- Los brazos válidos se suman, en el orden de su nombre A/B/K, en float64 para escribir una sola vez en float32 estéreo, 44.100 Hz. No remuestreo ni ajuste de nivel, 460.032 y 306.688 tramas según ventana. Los nuevos JSON canónicos documentan clave XML, nota enviada según despacho Zyn, clave nominal +12 y tiempos de comando en ticks. No son una copia del MIDI de 94 ni una afirmación de altura acústica única, rol o final audible. Se generan localmente sin publicar listas de notas.
- Se ejecutó `verify_realization` de Codex `fd27757` contra las 10 realizaciones: 10 PASS; el WAV de otro brazo se rechazó. El manifest declara `modified` porque la composición se aisló y mezcló de forma causal. El verificador devuelve `verified_pcm_relation:unverified` sin segundo manifiesto; la igualdad con los PCM históricos se comprobó directamente por SHA separado. No autoriza traspasar la métrica histórica a otro PCM.

### Controladores de referencia (QA propio, CC0 1.0)

Guardar el primer bloque como `v2/prep224.py`, ejecutarlo con la ruta absoluta de `squashfs-root` y generar los archivos `<brazo>-<pasada>.wav` dentro de `v2/`. SHA-256 del bloque (un LF final) `6ecdedd7236274e6112d8eb6074981d967baccddb5a99e7e876b24e857897ccd`. Para repetir también el control negativo: guardar una copia en el directorio padre, cambiar `pos='0',len=hi-lo+96` del patrón a `pos='96',len=hi-lo`, y la posición local de nota a `a-lo` (sin cambiar marcas de referencia); renderizar allí las seis vías del mismo modo.

```python
import copy,hashlib,json,sys,zlib
from pathlib import Path
import xml.etree.ElementTree as ET
P=Path(__file__).parent.resolve()
dist=Path(sys.argv[1]).absolute()
data=dist/'usr/share/lmms'
src=data/'projects/demos/Momo64-esp.mmpz'
sam=data/'samples/drums/kick_hiphop01.ogg'
sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(src)=='e6e2fc135fa7640668810ecb2f4a5d328f6b9956cd37f5a5bd50bf5a1ba1ea83'
assert sha(sam)=='f26cdc6eb1286693235698eddfca75f6c5cc1d83bbf3d35fc0a779d0887bf12f'
B=zlib.decompress(src.read_bytes()[4:]);m=ET.fromstring(B)
notes_out={}
for j,(lo,hi) in enumerate(((9984,10752),(3840,4224))):
 for name,ix in (('A',0),('B',1),('K',11)):
    r=copy.deepcopy(m)
    head=r.find('head');head.set('bpm','138');head.set('masterpitch','0')
    song=r.find('song'); tc=song.find('trackcontainer');tr=list(tc.findall('track'))[ix]
    it=tr.find('instrumenttrack');assert it.get('basenote')=='57'
    it.set('fxch','0')
    for el in list(tc):
        if el is not tr:tc.remove(el)
    for el in list(song):
        if el is not tc:song.remove(el)
    fx=ET.SubElement(song,'fxmixer');ET.SubElement(fx,'fxchannel',{'num':'0','name':'Master','volume':'1','muted':'0'})
    if name=='K':
        f,=[i for i in it.iter() if i.get('src','').endswith('kick_hiphop01.ogg')]
        f.set('src',str(sam))
    patt=ET.Element('pattern',{'type':'1','pos':'0','len':str(hi-lo+96),'name':'frozen','muted':'0','steps':'16'})
    refs=[]
    for p in tr.findall('pattern'):
        tr.remove(p)
        if p.get('muted')=='1':continue
        pos=int(p.get('pos','0'))
        for n in p.findall('note'):
            a=pos+int(n.get('pos'));ln=int(n.get('len'))
            if not (lo<=a<hi and ln>0 and int(n.get('vol','0'))>0):continue
            assert a+ln<=hi
            w=copy.deepcopy(n);w.set('pos',str(a-lo+96));patt.append(w)
            refs.append({'key':int(n.get('key')),'relative_start_ticks':a-lo+96,'duration_ticks':ln})
    tr.append(patt)
    label=f'{j}-{name}'; out=P/(label+'.mmp')
    ET.ElementTree(r).write(out,encoding='UTF-8',xml_declaration=True)
    notes_out[label]={'rows':refs,'project_sha256':sha(out)}
    print(label,len(refs))
(P/'ref224.private.json').write_text(json.dumps(notes_out,sort_keys=True,indent=2)+'\n')
```

Guardar el segundo bloque como `freeze224.py` en el directorio padre de `v2/`. Ejecutar con NumPy 2.3.5 y SciPy 1.17.0; para el negativo solo se lee la primera pasada. SHA-256 del bloque (un LF final) `449a2fd7f71f205e7b09890ea8174651e7546bcda8c7ccc954e0c4ada0b64ffa`. No modificar el proyecto original. Rollback: retirar únicamente renders y copias derivadas.

```python
from scipy.io.wavfile import read,write
from pathlib import Path
import numpy as np,hashlib,json
P=Path(__file__).parent.resolve()
S=P/'v2'
out=P/'frozen';out.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
filehash=lambda p:sha(Path(p).read_bytes())
dump=lambda d:(json.dumps(d,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
p='e6e2fc135fa7640668810ecb2f4a5d328f6b9956cd37f5a5bd50bf5a1ba1ea83'
k='f26cdc6eb1286693235698eddfca75f6c5cc1d83bbf3d35fc0a779d0887bf12f'
expected=[
 dict(A='76ac08015d4cae88cf6d15266ffad2ffe785523624938e886cc8bd602b4bc07c',AB='f55e6394d26901d25649f0e7e74231b8ceb59fba5fb9af4b7494eac06a58099a',ABK='98e96fe5477ec9c4a1aa108bf1f7cd659a0c8cbfb4834eb1fcb9fe9000c054e3',AK='ff89ed6f692677451b3f0cb8361d464a12783297a847df3ee9cc4c77449b19a0',B='c8beb8a29cc97e13acb07fd15b640e82952db755d858681adcbdf380a7a31950'),
 dict(A='bcacf6accd24ac55ea4e0149e81f9e77c99ff7f95d5370947821b53df3c39c66',AB='929073212d0d8d42a7f52bd63bfbae2a057782198b27b46f965ad3bc5713b565',ABK='529861fec695e15d724866e6078cb6e121b491c9c9ee263c83f91d702fe95b70',AK='67c5a4c57a5c03ff7cf801e02c754516707f0ff38df3db56efa00c400c01a2fb',B='692c88efa2077ba875b223721bdfe5ecb0b8eb0b5ee37f9beddf9cb3f31160df')]
n=[460032,306688]
refs=json.loads((S/'ref224.private.json').read_text())
th=(S/'prep224.py')
items=[];controls={}
for j in range(2):
    stems={}
    for role in 'ABK':
        tag=f'{j}-{role}'
        fs,x=read(S/f'{tag}-1.wav');ft,y=read(S/f'{tag}-2.wav');fz,z=read(P/f'{tag}-1.wav')
        assert fs==ft==fz==44100 and x.dtype==y.dtype==np.dtype('<f4')
        assert x.shape==(n[j],2) and np.array_equal(x,y) and np.isfinite(x).all()
        assert len(z)==n[j]-76800
        stems[role]=x.astype('f8')
        controls[tag]={'prep_v1_frames':len(z),'final_frames':len(x),'equal_repeated_PCMS':True,'v1_is_exact_prefix_of_final':bool(np.array_equal(z,x[:len(z)])),
          'pcm_sha256':sha(x.tobytes()),'wav_sha256':[filehash(S/f'{tag}-{r}.wav') for r in (1,2)],'project_sha256':refs[tag]['project_sha256']}
    for mix,v in expected[j].items():
        name=f'{j}-{mix}'
        z=sum(stems[c] for c in mix).astype('<f4')
        s=sha(z.tobytes())
        assert s==v,(j,mix,s,v)
        w=out/(name+'.wav');write(w,44100,z)
        rows=[]
        for c in mix:
            if c=='K':continue
            for i,a in enumerate(refs[f'{j}-{c}']['rows']):
                row={**a,'id':f'{j}-{c}-{i:03d}','command_midi':a['key'],'command_nominal_key_plus12':a['key']+12,
                     'role':c}
                rows.append(row)
        rows.sort(key=lambda r:(r['relative_start_ticks'],r['command_midi'],r['id']))
        rj={'schema':'FM1-MOMO-COMMAND-1','bpm':138,'ppqn':48,'offset_ticks':96,'source_id':name,'scope':'selected authored LMMS notes, dispatch under pinned Zyn; does not identify physical F0 or acoustic endpoints; K excluded from tonal references','records':rows}
        b=out/(name+'.json');b.write_bytes(dump(rj))
        m=dict(composition_id='MOMO64-ESP-'+name,revision='94363be152f526edba4e884264d891f1361cf54b',project_sha256=p,reference_sha256=filehash(b),
               wav_sha256=filehash(w),pcm_sha256=s,format=dict(container='WAV',subtype='FLOAT',frames=n[j],sample_rate=44100,channels=2),kind='modified',
               reference_count=len(rows),license='Momo64 ESP project: Artistic 2.0 per official LMMS demo inventory; sample and AppImage maintain upstream rights; no redistribution.',
               render={'renderer':'LMMS 1.2.2 official AppImage Linux x86_64',
                       'dependencies':['AppImage SHA 6cdc45a0699b8cd85295c49bcac03fcce6f3d8ffd7da23d646d0cb4258869b76','Kick sample SHA '+k,'SciPy 1.17.0, WAV stereo float32'],
                       'warnings':['Controlled authored demo render, not original full mix. New canonical reference serialization; historical MIDI/files are not rewritten.', 'Canonical reference refers to Zyn dispatch support, not acoustic onset/end; K is not a tonal reference.'],
                       'recipe':'MOMO-PCM-REPRODUCTION-224.md; clip at position zero, add pre-roll to local note times, render fixed paths, sum stems in float64 and cast once to float32.'})
        (out/(name+'-manifest.json')).write_bytes(dump(m))
        items.append({'realization':m,'manifest_sha256':sha(dump(m))})
e={'id':'MOMO-PCM-REPRODUCTION-224','scope':'same historical candidate PCM in 10 controlled renders, rerendered from original upstream assets; canonicalized reference fields newly serialized separately; no inference/scoring','source_mmpz_sha256':p,'sample_sha256':k,'prep_sha256':filehash(th),'freeze_sha256':filehash(__file__),'pairs':controls,'vectors':items,'selection':'BLOCKED_FOR_SELECTION','confidence':None,'status':'PASS_EXACT_PCM'}
(P/'evidence224.json').write_bytes(dump(e))
print([(m['realization']['composition_id'],m['realization']['wav_sha256']) for m in items])
```

Solo QA transferible; `confidence:null/BLOCKED_FOR_SELECTION`. No se cambian rama de Codex, maestro ni hardware.
