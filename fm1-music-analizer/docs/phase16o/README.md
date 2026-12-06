# Corte 306 · Reproducción privada

No descargar, subir ni cotejar contra referencias desde el proceso de inferencia. Los insumos de las tres realizaciones son los del corte 292: reproducir el render nativo de LoopCraft fijado en `fee5a3c42c7bf7a46cdf9516befbe07ae5b1ac20`, con `cargo build --locked -p loopcraft-cli` y la receta de [292](../LOOPCRAFT-FIRST-LIGHT-292-293.md). En un directorio privado, usar `mix.wav` para la mezcla, `grave.wav` para la salida de inserto `04 Bass.wav` y `melodico.wav` para `06 Lead.wav`. Estéreo PCM16 firmado, 44.100 Hz, 1.344.000 tramas, hashes WAV y PCM en `capture.py`. No usar otros renders ni fuentes estimadas.

Reutilizar [phase16m](../phase16m/) y [phase16k](../phase16k/) sin cambios. Python 3.12.16; Dettato 2.0.1 desde el archivo de revisión del manifiesto, Torch y Torchaudio 2.7.1+cpu, NumPy 2.2.6, SciPy 1.17.0, Mido 1.3.3, SoundFile 0.13.1, SoXR 0.5.0.post1, safetensors 0.6.2 y huggingface_hub 0.34.4. Basic Pitch 0.4.0, ORT 1.20.1 CPU, librosa 0.10.2.post1, audioread 3.1.0, y peso ONNX fijado por 305. Usar los cuatro pesos Dettato depositados localmente bajo `DETTATO_WEIGHTS`, con sus revisiones y hashes en el manifiesto. Preparación de dependencias con red; no se necesita red durante inferencia y los controladores rechazan conexiones en esa etapa. Ajustes de hilos en los controladores; `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 TORCH_FORCE_WEIGHTS_ONLY_LOAD=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1` en la ejecución.

Desde la carpeta `docs`, para un directorio privado, vacío de resultados:

```bash
B=/ruta/a/directorio/privado
set -e
for arm in mix grave melodico; do
  PYTHONPATH=phase16o:${PYTHONPATH:-} python -c \
    'import sys; from capture import verify; verify(*sys.argv[1:])' "$B/$arm.wav" "$arm"
  python phase16o/timed.py "$B/bp-$arm.time" python phase16m/bp_pcm16.py \
    "$B/$arm.wav" > "$B/bp-$arm.json"
  python phase16o/timed.py "$B/det-$arm.time" python phase16o/capture.py \
    "$B/$arm.wav" "$arm" > "$B/det-$arm.json"
done
python phase16o/compare.py seal "$B"
sha256sum "$B"/seal-*.json > "$B/seals.sha256"
# Solo ahora, con ambas inferencias y ocho sellos archivados:
python phase16o/compare.py evaluate "$B" "$B/song.mid" > "$B/aggregate.json"
python -m unittest discover -s phase16o -v
```

Para regenerar la entrega, partir del HTML de 305 que ya se entregó en privado, no de una rejilla recreada de memoria:

```bash
python phase16o/manual_html.py \
  /ruta/privada/FM1-16M-Tectonic-16-pasos-PRIVADO.html \
  /ruta/privada/FM1-16O-Tectonic-16-pasos-PRIVADO.html
sha256sum /ruta/privada/FM1-16O-Tectonic-16-pasos-PRIVADO.html
# 8a925385e5b78d7dec3845067c96885f8014b945ccdb994c40c1809a855a3e54
```

El HTML se abre como archivo local en el navegador; no se importa al firmware. Conserva todos los valores privados del JSON original; solo cambia su presentación. No enviar los sellos, las capturas, el MIDI ni los datos del patrón a GitHub.
