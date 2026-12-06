# 17F · Reataques electrónicos, corte 312-DOTJAV

Implementación diagnóstica separada de FM1 MUSIC ANALIZER. No instala un
motor, no integra notas y no requiere pesos nuevos. Consulte el
[protocolo sellado](PROTOCOL-17F.md), el [resultado](RESULT-312-DOTJAV.md)
y el [agregado](METRICS-312-DOTJAV.json).

1. Con las dependencias de la [fase 17E](../phase17e-dotjav/README.md)
   disponibles, ejecutar `python -m unittest discover -s . -v` desde
   este directorio. La detección requiere NumPy, SciPy y SoundFile;
   `evaluate17f.py` requiere también mido. Los tests no usan
   grabaciones privadas.
2. En un entorno autorizado, reunir las capturas GROUPED de 309 y 306,
   sus WAV exactos y el control nativo Tectonic de 310. Si falta su
   captura, `python capture_tectonic.py WAV_NATIVO STOCK_NATIVO.json`
   genera una con Dettato 2.0.1 y Torch CPU 2.7.1, pesos locales ya
   verificados y `HF_HUB_OFFLINE=1`. No usar otro WAV como histórico.
3. Ejecutar una vez el detector y sellar **fuera del repositorio**:

```sh
python phase17f.py --case acid ACID.wav ACID-GROUPED.json \
  --case first-mix FIRST.wav FIRST-GROUPED.json \
  --case first-grave FIRST-BASS.wav FIRST-BASS-GROUPED.json \
  --case first-melodico FIRST-LEAD.wav FIRST-LEAD-GROUPED.json \
  --case tectonic-native TECTONIC-NATIVO.wav TECTONIC-NATIVO-GROUPED.json \
  --output CAPTURA-PRIVADA.json
sha256sum CAPTURA-PRIVADA.json
```

Para registrar RSS, envolver el comando de detección con `/usr/bin/time -v
-o COSTE.txt` o registrar `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss`
en KiB bajo Linux, con formato `Maximum resident set size (kbytes): N`.

4. Después del sello, desde un proceso diferente, habilitar referencias
   para la evaluación agregada:

```sh
python evaluate17f.py CAPTURA-PRIVADA.json SHA_CAPTURA phase17f.py \
  ACID-REFERENCIA.json FIRST-REFERENCIA.mid COSTE.txt AGREGADO.json
```

Los WAV, MIDI, capturas, resultados por nota y
pesos no forman parte del artefacto. `confidence:null` y
`BLOCKED_FOR_SELECTION`. No ejecutar en el maestro de práctica.
