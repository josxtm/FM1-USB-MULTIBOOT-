# Separación armónica competitiva · Corte 307

Implementación diagnóstica de [protocolo congelado](PROTOCOL.md). Usar el entorno y pesos fijados en [306](../phase16o/README.md) y [su evidencia](../FIRST-LIGHT-DETTATO-PATTERN-EVIDENCE-306.json); el código del separador solo requiere NumPy/SciPy. Dettato 2.0.1 Apache-2.0 y sus cuatro tarjetas de pesos declaran Apache-2.0. LoopCraft y la demo fijada están disponibles bajo MIT o Apache-2.0 en su fuente; no se redistribuyen aquí. Trabajar desde la carpeta documental del módulo y usar un directorio relativo privado, excluido del control de versiones.

```bash
set -e
P=trabajo_privado
mkdir "$P" "$P/calc"
# Primer paso: render de mezcla PCM16 de 292. No generar stems/MIDI en esta etapa.
loopcraft-cli render --demo first-light --mode song --rate 44100 --bits 16 --tail cut -o "$P/mix.wav"
python phase16o/timed.py "$P/calc/mix.time" python phase17a/runner.py "$P/mix.wav" > "$P/calc/mix.json"
python phase16o/timed.py "$P/calc/sep.time" python phase17a/separator.py "$P/mix.wav" "$P/calc/mix.json" "$P/calc/waves" > "$P/calc/separation.json"
for arm in grave melodico; do
  if [ -f "$P/calc/waves/$arm.wav" ]; then
    python phase16o/timed.py "$P/calc/$arm.time" python phase17a/runner.py "$P/calc/waves/$arm.wav" "$P/calc/separation.json" > "$P/calc/$arm.json"
  fi
done
sha256sum "$P"/calc/*.json "$P"/calc/waves/*.wav > "$P/calc/seals.txt"
# Después de sellar, generar de la misma revisión las referencias privadas de 292/306.
mkdir "$P/truth"
loopcraft-cli render --demo first-light --mode song --rate 44100 --bits 16 --tail cut --stems "$P/truth/stems"
loopcraft-cli run --demo first-light -c "file.exportMidi {\"path\":\"$P/truth/song.mid\",\"what\":\"song\",\"expand\":false}"
python phase17a/evaluate.py "$P/mix.wav" "$P/calc" "$P/truth" FIRST-LIGHT-DETTATO-PATTERN-EVIDENCE-306.json
python -m unittest discover -s phase17a -v
```

El ejecutor registra la huella de las emisiones aplanadas en el formato de 306. El evaluador exige esa paridad exacta antes de usar referencias. Guarda las notas, estimaciones, residual y sellos en privado. Solo publica resultados agregados y huellas. Una salida de este banco no certifica el MSI físico ni sustituye una reserva independiente. Rollback: no ejecutar el separador y conservar las salidas stock, que no se modifican.
