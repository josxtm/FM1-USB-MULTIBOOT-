# Reproducción del prototipo 16F

Este código de laboratorio solo genera propuestas. No es un corrector validado y no modifica ningún motor. Ejecutar `python qa.py` para los ocho controles unitarios. Para repetir la inferencia:

```sh
python run.py bancos.json emisiones.local.json
```

`bancos.json` es un mapa `nombre → {"wav": "ruta-a-mi-archivo.wav", "sha": "sha256-del-wav"}`. Solo acepta audio disponible explícitamente; ninguna etiqueta ni MIDI se lee en la inferencia. Mantén `emisiones.local.json` en privado: contiene notas individuales. No se incluyen audios, modelos ni referencias. La suma de resultados nunca se usa como salida automática.

Entorno fijado en la ejecución: Python 3.12.16, NumPy 2.2.6, Basic Pitch 0.4.0, librosa 0.10.2.post1, ONNX Runtime 1.20.1 CPU, SciPy (ver evidencia). Modelo ONNX SHA-256 `2c3c1d144bfa61ad236e92e169c13535c880469a12a047d4e73451f2c059a0ec`. [Basic Pitch](https://github.com/spotify/basic-pitch) Apache-2.0; usar los términos de la distribución de origen y no redistribuir pesos aquí. Ruta ONNX parcial, sin TensorFlow en la prueba; esto no acredita una instalación completa ni ARM64. Los parámetros de ventana/decodificador son stock; la lectura es WAV con downmix y remuestreo polifásico fijados.

En la verificación del ejecutor publicado coincidieron todas las emisiones de baseline, propuestas, abstenciones y hashes del PCM de las cinco vistas ejecutables por entrada de las tres entradas. No se exige igualdad de tiempos/RSS. El prototipo no contiene un valor de confianza y la selección se mantiene bloqueada.
