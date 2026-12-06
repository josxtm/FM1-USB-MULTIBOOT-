# Reproducir la comparación de 16H

No es un corrector validado. No se incluyen audios, MIDI, pesos ni notas individuales. Los dos scripts reciben datos locales; el de inferencia no lee ninguna referencia.

1. Preparar un entorno CPU con Python 3.12.16 y el wheel oficial [Transkun 2.0.1](https://pypi.org/project/transkun/2.0.1/), SHA-256 `7d7f5bf88b0d21f7da0415b089cff3bcbcbdda04e1a3c9719964947942c859fe`. Usar las dependencias de inferencia de [301](../TRANSKUN-ADMISSION-EVIDENCE-301.json) (incluye Torch/Torchaudio CPU 2.7.1, SciPy, NumPy, SoXR, pretty-midi, moduleconf, mir_eval y torch-optimizer, más sus dependencias). Ver licencia MIT distribuida con el wheel; no se redistribuyen pesos.
2. Ejecutar `python qa.py` para los doce controles de validez y emparejamiento.
3. Ejecutar `python transkun_run.py entrada.wav sha256 salida.local.json` sobre el WAV estéreo FLOAT con identidad conocida. La salida contiene las notas individuales: no compartirla en la rama documental.
4. Solo después de sellar las salidas, preparar `puntuacion.local.json`: claves `refs` (lista de `[pitch, inicio, fin]` en segundos), `engines` (mapa de listas de tripletas para `Transkun`, `Dettato RAW`, `Dettato GROUPED` y `Basic Pitch`), `duration` (segundos de WAV) y `tectonic_guard` (booleano). Mantener eventos de control/kit separados. Ejecutar `python evaluate.py puntuacion.local.json`.

Ver [comparación final](../PHASE16H-FINAL-301-302.md). La comprobación de red bloquea conexiones de socket y procesos hijos iniciados en Python; no certifica aislamiento de llamadas nativas ni instalación offline. Rollback: no usar el resultado, ninguna opción se activa en el producto.
