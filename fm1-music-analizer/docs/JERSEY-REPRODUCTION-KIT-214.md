# JERSEY-REPRODUCTION-KIT-214 · transferir la prueba natural 179–181

Auditoría 024 · 05/12/2026. **PASS de reproducción PCM** de los seis brazos **P** para solo/mezcla. Nueva ejecución desde el MMPZ público; **6/6** proyectos derivados, PCM completos y recortes coinciden con 179. Los seis WAV completos difieren solo en dos bytes, offsets 106 y 107, en `PEAK` (metadatos). No sustituir un WAV histórico para hacer coincidir su SHA. No es una reserva independiente, una nueva inferencia ni una mejora musical. No se distribuye proyecto, PCM ni referencia privada.

1. Obtener [LSP 23789 de rikimaru_tokyo_japan_hardcore (CC0)](https://lmms.io/lsp/23789), descarga `https://lmms.io/lsp/23789/download`, verificar SHA en controlador. Obtener [LMMS 1.3.0-alpha.2](https://github.com/LMMS/lmms/releases/tag/v1.3.0-alpha.2), revisión `4e677cb6c6ab7ac8bec221097053753c1eb273e3`, AppImage SHA-256 `7580e832b9a10041ef632ebf2d70d588f41c31be8c6c80d1f9a96d1c0871298b`. Extraer con `--appimage-extract`. El argumento debe ser el archivo `squashfs-root/AppRun`; no resolverlo al ejecutable de otro directorio. Python 3.12.16 / NumPy 2.3.5 / SciPy 1.17.0; Linux x86_64.
2. Guardar el bloque como `jersey214.py`. Ejecutar `python jersey214.py 23789.mmpz squashfs-root/AppRun NUEVO_DIR > hashes.json`. Mantiene efectos P, aplica la longitud de patrón documentada en 171, A conserva la nota, O la omite y H reduce su gate. El script no escribe fuera del directorio nuevo. Revisar logs para plugins efectivamente necesarios. Comparar `pcm_full_sha` y `pcm_crop_sha`, nunca solo la cabecera. Los brazos O/H son controles contrafactuales, no la entrada de corrección.
3. En reposo, cotejar el observador Dettato v2.0.1 fijado y los pesos autorizados con el informe [179–181](JERSEY-RAW-END-179-181.md). El token RAW 70 (p32, ventana 1) tiene final original 11,748937949935462 s dentro del recorte; REPAIR lo acorta a 11,358721265114076 s. La inserción de misma altura procede del slot 0 del token (ID de candidato `1/70/0`, no `raw_id` directo). La restauración sola crea solape. El vector 202 es QA geométrico y su testigo sintético no sustituye evidencia independiente. No repetir inferencia ni certificar paridad nueva con este kit únicamente.

[Resultados de esta reproducción](JERSEY-REPRODUCTION-EVIDENCE-214.json) SHA-256 `8595d36580f44c24df899dea3717519956359b1b25960653c39ec7918dcd378d`. Script SHA `a164a2cc687e953ef2cccb511f4b0a7e7e0d4017c90178f97046d96629b5e7dc` (un LF final). Derechos del proyecto y renderer permanecen en sus respectivas licencias; controlador de diagnóstico propio. Rollback: eliminar las salidas locales nuevas, nunca editar el WAV histórico.

```python
import copy, hashlib, json, os, subprocess, sys, tempfile, zlib
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from scipy.io.wavfile import read
H=lambda b:hashlib.sha256(b).hexdigest()
source,app,out=map(Path,sys.argv[1:]);source,app,out=source.absolute(),app.absolute(),out.absolute()
blob=source.read_bytes()
assert H(blob)=='1ee7f2e9ca0186dc8c01e9571872ce0eb6cb6edb6137bfd73a8f5ab719187acf'
assert app.name=='AppRun' and app.is_file()
out.mkdir()
x=ET.fromstring(zlib.decompress(blob[4:]));o=x.findall('./song/trackcontainer/track')
assert o[5].get('name')=='basses_drop' and o[5].find('bbtco').get('pos')=='6144'
bb=o[0].find('bbtrack/trackcontainer'); inn=bb.findall('track')
assert [inn[k].get('name') for k in (10,11)]==['sub_bass','Kicklong']
for a in o:
 a.set('solo','0');a.set('muted','0' if a is o[5] else '1')
for a in o[5].findall('bbtco')[1:]:o[5].remove(a)
for i,a in enumerate(inn):
 if i not in (10,11):bb.remove(a)
rows={}
for bus in 'SM':
 for ab in 'AOH':
  u=copy.deepcopy(x); tracks=u.findall('./song/trackcontainer/track/bbtrack/trackcontainer/track')
  for i,q in enumerate(tracks):
   q.set('solo','0');q.set('muted','0' if bus=='M' or i==0 else '1')
   pat=q.find("pattern[@pos='768']")
   assert pat.get('len') is None and pat.get('steps')=='16'
   assert max(int(n.get('pos'))+int(n.get('len')) for n in pat.findall('note'))==3072
   pat.set('len','3072')
  p=tracks[0].find("pattern[@pos='768']");n,=p.findall("note[@key='56'][@pos='1344'][@len='96']")
  if ab=='O':p.remove(n)
  if ab=='H':n.set('len','48')
  k='XP'+bus+ab; proj=out/(k+'.mmp'); wav=out/(k+'.wav')
  ET.ElementTree(u).write(proj,encoding='UTF-8',xml_declaration=True)
  with tempfile.TemporaryDirectory(dir=out) as home, (out/(k+'.log')).open('wb') as log:
   env={**os.environ,'HOME':home,'QT_QPA_PLATFORM':'offscreen','SDL_AUDIODRIVER':'dummy'}
   subprocess.run([str(app),'render',str(proj),'-a','-s','44100','-f','wav','-o',str(wav)],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
  fs,a=read(wav);assert fs==44100 and a.dtype==np.dtype('<f4') and a.ndim==2 and a.shape[1]==2 and len(a)>=60*fs
  c=a[round(47.5*fs):60*fs].copy();assert np.isfinite(c).all()
  rows[k]={'project_sha':H(proj.read_bytes()),'wav_sha_observed':H(wav.read_bytes()),'pcm_full_sha':H(a.tobytes()),'pcm_crop_sha':H(c.tobytes()),'crop_frames':len(c)}
print(json.dumps(rows,indent=2,sort_keys=True))
```
